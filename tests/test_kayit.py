"""TC-19 ... TC-24: müşteri kaydı ve oturum (FR-11)."""
from datetime import datetime

MUSTERI_SAYISI = "SELECT count(*) AS n FROM musteriler"


def kayit_formu(i, eposta, parola, tekrar=None, ad="Selin Koç"):
    i.s.goto("/kayit")
    for alan, deger in (("ad_soyad", ad), ("eposta", eposta), ("telefon", "0555 000 00 01"),
                        ("parola", parola), ("parola_tekrar", tekrar or parola)):
        i.s.fill(f"[name={alan}]", deger)
    i.s.click("button:has-text('Kayıt ol')")


def test_tc19_kayit_ve_talep(istemci, db):
    i = istemci
    kayit_formu(i, "selin.koc@example.com", "demo123456")
    i.s.wait_for_url("**/")
    kimlik = i.s.locator(".oturum").inner_text().split("\n")[0]
    i.kare("1-kayit")
    i.s.click("text=Çıkış")
    i.s.fill("[name=eposta]", "selin.koc@example.com")
    i.s.fill("[name=parola]", "demo123456")
    i.s.click("text=Giriş yap")
    i.s.goto("/talepler/yeni")
    for alan, deger in (("cihaz_turu", "Tablet"), ("marka", "Samsung"), ("model", "Tab S9"),
                        ("aciklama", "Şarj olmuyor")):
        i.s.fill(f"[name={alan}]", deger)
    i.s.click("text=Talebi aç")
    i.kare("2-talep")
    baslik = i.s.locator("h1").inner_text()
    ozet = db("SELECT parola_ozeti FROM musteriler WHERE eposta = 'selin.koc@example.com'")[0]["parola_ozeti"]
    i.not_al(f"Kayıttan sonra oturum: {kimlik}; talep: {baslik}; parola kaydı: {ozet[:13]}…")
    assert "Selin Koç" in kimlik and "Müşteri" in kimlik
    assert f"SRV-{datetime.now().year}-0010" in baslik
    assert ozet.startswith("pbkdf2_sha256$") and "demo123456" not in ozet


def test_tc20_kayitli_eposta(istemci, db):
    i = istemci
    for ad, eposta in (("musteri", "AYSE.YILMAZ@example.com"), ("gorevli", "servisgorevlisi1@example.com")):
        kayit_formu(i, eposta, "demo123456")
        i.kare(ad)
        i.not_al(f"{eposta}: {i.mesaj()}")
        assert i.mesaj() == "Bu e-posta adresi zaten kayıtlı."
    sayi = db(MUSTERI_SAYISI)[0]["n"]
    i.not_al(f"müşteri sayısı: {sayi}")
    assert sayi == 3


def test_tc21_parola_siniri(istemci, db):
    i = istemci
    kayit_formu(i, "selin.koc@example.com", "abc1234")
    i.kare("7-karakter")
    i.not_al(f"7 karakter: {i.mesaj()}")
    assert i.mesaj() == "Parola en az 8 karakter olmalıdır."
    kayit_formu(i, "selin.koc@example.com", "abcd1234", "abcd1235")
    i.kare("farkli-tekrar")
    i.not_al(f"farklı tekrar: {i.mesaj()}")
    assert i.mesaj() == "Parolalar aynı değil."
    assert db(MUSTERI_SAYISI)[0]["n"] == 3
    kayit_formu(i, "selin.koc@example.com", "abcd1234")
    i.s.wait_for_url("**/")
    i.kare("8-karakter")
    sayi = db(MUSTERI_SAYISI)[0]["n"]
    i.not_al(f"8 karakter: kayıt oldu, müşteri sayısı: {sayi}")
    assert sayi == 4


def test_tc22_rol_secilemez(istemci, db):
    i = istemci
    kayit = i.s.request.post("/kayit", form={
        "ad_soyad": "Selin Koç", "eposta": "selin.koc@example.com", "telefon": "",
        "parola": "demo123456", "parola_tekrar": "demo123456", "rol": "gorevli"})
    rapor = i.s.goto("/rapor")
    i.kare()
    musteri = db("SELECT count(*) AS n FROM musteriler WHERE eposta = 'selin.koc@example.com'")[0]["n"]
    gorevli = db("SELECT count(*) AS n FROM servis_gorevlileri")[0]["n"]
    i.not_al(f"Kayıt: HTTP {kayit.status}; rapor: HTTP {rapor.status}, {i.mesaj()}; görevli sayısı: {gorevli}")
    assert kayit.status == 200 and rapor.status == 403
    assert musteri == 1 and gorevli == 2


def test_tc23_turkce_harfli_eposta(istemci, db):
    i = istemci
    for ad, eposta in (("75 İ", "İ" * 75 + "@example.com"), ("Ş harfi", "AYŞE.YILMAZ@example.com")):
        y = i.s.request.post("/kayit", form={
            "ad_soyad": "Selin Koç", "eposta": eposta, "parola": "demo123456", "parola_tekrar": "demo123456"})
        i.s.set_content(y.text())
        i.not_al(f"{ad}: HTTP {y.status}, {i.mesaj()}")
        assert y.status == 400 and i.mesaj() == "Geçerli bir e-posta adresi yazın."
    i.kare()
    sayi = db(MUSTERI_SAYISI)[0]["n"]
    i.not_al(f"müşteri sayısı: {sayi}")
    assert sayi == 3


def test_tc24_silinmis_hesap(istemci, db):
    i = istemci
    kayit_formu(i, "selin.koc@example.com", "demo123456")
    i.s.wait_for_url("**/")
    i.s.goto("/talepler/yeni")
    for alan, deger in (("cihaz_turu", "Tablet"), ("marka", "Samsung"), ("model", "Tab S9"),
                        ("aciklama", "Şarj olmuyor")):
        i.s.fill(f"[name={alan}]", deger)
    db("DELETE FROM musteriler WHERE eposta = 'selin.koc@example.com' RETURNING id")
    with i.s.expect_navigation() as gecis:
        i.s.click("text=Talebi aç")
    i.kare()
    sayi = db("SELECT count(*) AS n FROM servis_talepleri")[0]["n"]
    i.not_al(f"HTTP {gecis.value.status}, açılan sayfa: {i.s.url.split('8010')[1]}; talep sayısı: {sayi}")
    assert gecis.value.status == 200 and i.s.url.endswith("/giris")
    assert sayi == 9
