"""TC-25 ve TC-26: ikinci incelemede bulunan B5 ve B11'i çalışan uygulamada doğrular."""
from decimal import Decimal


def test_tc25_baska_cihazin_seri_numarasi(istemci, db):
    i = istemci
    i.giris("ayse.yilmaz")
    for ad, tur, marka, model in (("farkli-cihaz", "Telefon", "Apple", "iPhone 15"),
                                  ("ayni-cihaz", "Laptop", "Lenovo", "ThinkPad E14")):
        i.s.goto("/talepler/yeni")
        for alan, deger in (("cihaz_turu", tur), ("marka", marka), ("model", model),
                            ("seri_no", "SN-1001"), ("aciklama", "Ekran kırık")):
            i.s.fill(f"[name={alan}]", deger)
        i.s.click("text=Talebi aç")
        i.kare(ad)
        sayi = db("SELECT count(*) AS n FROM servis_talepleri")[0]["n"]
        i.not_al(f"{marka} {model}: {i.mesaj()} (talep sayısı: {sayi})")
        if ad == "farkli-cihaz":
            assert i.mesaj() == "Bu seri numarası başka bir cihaza kayıtlı: Lenovo ThinkPad E14."
            assert sayi == 9
    assert sayi == 10


def test_tc26_sifirla_baslayan_tutar(istemci, db):
    i = istemci
    i.giris("teknisyen1")
    i.s.goto("/talepler/6")
    i.s.fill("[name=inceleme_notu]", "Temizlik")
    i.s.fill("[name=tutar]", "0.500")
    i.s.click("button:has-text('Teklif ver')")
    i.kare()
    tutar = db("SELECT tutar FROM teklifler WHERE talep_id = 6")[0]["tutar"]
    i.not_al(f'"0.500" yazıldı, kaydedilen tutar: {tutar} TL')
    assert tutar == Decimal("0.50")
