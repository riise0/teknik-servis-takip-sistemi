"""Test altyapısı: gerçek uygulamayı test veritabanıyla başlatır, Chrome ile kullanır, kanıt toplar.

Kanıt klasörü TUR ortam değişkeniyle seçilir, örneğin:  TUR=1-modul-oncesi python -m pytest
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import psycopg
import pytest
from playwright.sync_api import sync_playwright
from psycopg.rows import dict_row

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from app import ayarlar  # noqa: E402
from kur import kur  # noqa: E402

PORT = 8010
ADRES = f"http://127.0.0.1:{PORT}"
KANIT = KOK / "kanit" / os.environ.get("TUR", "son-calistirma")
SONUCLAR = []
PAROLALAR = {"servisgorevlisi1": "123456789", "teknisyen1": "123456789"}  # örnek veri (seed.sql)


@pytest.fixture(scope="session")
def sunucu():
    assert ayarlar.TEST_DATABASE_URL, ".env içinde TEST_DATABASE_URL yok"
    ortam = {**os.environ, "DATABASE_URL": ayarlar.TEST_DATABASE_URL}
    KANIT.mkdir(parents=True, exist_ok=True)
    with open(KANIT / "sunucu.log", "w", encoding="utf-8") as log:
        p = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PORT)],
            cwd=KOK, env=ortam, stdout=log, stderr=log,
        )
        for _ in range(50):
            try:
                urllib.request.urlopen(ADRES + "/giris", timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        yield ADRES
        p.terminate()
        p.wait()


@pytest.fixture(scope="session")
def tarayici():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        yield b
        b.close()


@pytest.fixture
def db():
    """Her testten önce veritabanını başlangıç durumuna getirir; doğrulama için sorgu aracı verir."""
    kur(ayarlar.TEST_DATABASE_URL)

    def sorgu(metin, *deger):
        with psycopg.connect(ayarlar.TEST_DATABASE_URL, row_factory=dict_row) as conn:
            return conn.execute(metin, deger).fetchall()

    return sorgu


class Istemci:
    """Bir test boyunca kullanılan tarayıcı sayfası."""

    def __init__(self, tarayici, test_id):
        self.baglam = tarayici.new_context(base_url=ADRES, viewport={"width": 1100, "height": 700})
        self.s = self.baglam.new_page()
        self.test_id = test_id
        self.gercek = []
        self.kareler = []

    def giris(self, ad):
        self.baglam.clear_cookies()
        self.s.goto("/giris")
        self.s.fill("[name=eposta]", f"{ad}@example.com")
        self.s.fill("[name=parola]", PAROLALAR.get(ad, "demo1234"))
        self.s.click("text=Giriş yap")
        self.s.wait_for_url(ADRES + "/")

    def mesaj(self):
        return self.s.locator(".mesaj").inner_text()

    def durum(self):
        return self.s.locator("#talep-durumu").inner_text()

    def not_al(self, metin):
        """Gözlenen (gerçek) sonucu kaydeder."""
        self.gercek.append(" ".join(metin.split()))

    def kare(self, ad=""):
        dosya = f"{self.test_id}{'-' + ad if ad else ''}.png"
        self.s.screenshot(path=KANIT / dosya, full_page=True)
        self.kareler.append(dosya)


@pytest.fixture
def istemci(request, sunucu, tarayici, db):
    test_id = re.search(r"tc(\d+)", request.node.name).group(1)
    i = Istemci(tarayici, f"TC-{test_id}")
    request.node.istemci = i
    yield i
    i.baglam.close()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    rapor = yield
    i = getattr(item, "istemci", None)
    if call.when == "call" and i:
        if rapor.failed:
            i.kare("HATA")
            i.not_al(f"{call.excinfo.typename}: {str(call.excinfo.value).splitlines()[0]}")
        SONUCLAR.append({
            "test_id": i.test_id,
            "sonuc": "PASS" if rapor.passed else "FAIL",
            "gercek_sonuc": "; ".join(i.gercek),
            "kanit": i.kareler,
            "sure_sn": round(call.duration, 2),
            "zaman": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        })
    return rapor


def pytest_sessionfinish():
    if SONUCLAR:
        (KANIT / "sonuclar.json").write_text(
            json.dumps(SONUCLAR, ensure_ascii=False, indent=2), encoding="utf-8")
