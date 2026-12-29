"""Statik bulgular B4, B6 ve B10 için kısa kontroller. Çalıştırma: python -m tests.ek_kontroller"""
import threading
from datetime import datetime

import psycopg
from psycopg.rows import dict_row

from app import ayarlar, main, servisler
from kur import kur


def b4_ayni_anda_iki_talep():
    """İki bağlantı aynı yeni seri numarasıyla aynı anda talep açar."""
    url = ayarlar.TEST_DATABASE_URL
    kur(url)
    musteri, form = {"id": 1}, ("Laptop", "Dell", "XPS 13", "SN-YENI", "Açılmıyor")
    sonuc = []

    def ikinci():
        try:
            with psycopg.connect(url, row_factory=dict_row) as c2:
                servisler.talep_ac(c2, musteri, *form)
            sonuc.append("talep açıldı")
        except servisler.ServisHatasi as e:
            sonuc.append(f"hata mesajı: {e}")

    with psycopg.connect(url, row_factory=dict_row) as c1:
        servisler.talep_ac(c1, musteri, *form)
        t = threading.Thread(target=ikinci)
        t.start()
        t.join(1)
    t.join()
    return f"birinci talep açıldı; ikinci istek → {sonuc[0]}"


def main_():
    print(f"Ek kontroller – {datetime.now():%d.%m.%Y %H:%M}")
    print("B4  aynı anda iki talep:", b4_ayni_anda_iki_talep())
    acik = [y.path for y in main.app.routes if "openapi" in y.path or "docs" in y.path]
    print("B6  oturumsuz açılan API belgesi adresleri:", acik or "yok")
    bozuk = "abcdefg\ud801"
    try:
        servisler.musteri_kaydet(None, "Selin Koç", "selin.koc@example.com", "", bozuk, bozuk)
    except servisler.ServisHatasi as e:
        print("B10 bozuk karakterli parola → hata mesajı:", e)


if __name__ == "__main__":
    main_()
