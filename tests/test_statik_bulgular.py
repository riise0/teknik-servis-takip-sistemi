"""TC-16 ... TC-18: statik incelemede bulunan B1, B2 ve B3'ü çalışan uygulamada doğrular."""
from datetime import datetime
from decimal import Decimal


def test_tc16_binlik_noktali_tutar(istemci, db):
    i = istemci
    i.giris("can.ozturk")
    i.s.goto("/talepler/6")
    i.s.fill("[name=inceleme_notu]", "Şarj soketi değişecek")
    i.s.fill("[name=tutar]", "1.500")
    i.s.click("button:has-text('Teklif ver')")
    i.kare()
    tutar = db("SELECT tutar FROM teklifler WHERE talep_id = 6")[0]["tutar"]
    i.not_al(f'"1.500" yazıldı, kaydedilen tutar: {tutar} TL')
    assert tutar == Decimal("1500.00")


def test_tc17_on_bininci_talep(istemci, db):
    db("SELECT setval(pg_get_serial_sequence('servis_talepleri', 'id'), 9999)")
    i = istemci
    i.giris("ayse.yilmaz")
    yil = datetime.now().year
    for sira in (10000, 10001):
        i.s.goto("/talepler/yeni")
        for alan, deger in (("cihaz_turu", "Laptop"), ("marka", "Acer"), ("model", "Aspire 5"),
                            ("aciklama", "Fan sesi yüksek")):
            i.s.fill(f"[name={alan}]", deger)
        with i.s.expect_navigation() as gecis:
            i.s.click("text=Talebi aç")
        i.kare(str(sira))
        baslik = i.s.locator("body").inner_text().split("\n")
        numara = next((s for s in baslik if "SRV-" in s), baslik[0])
        i.not_al(f"{sira}. talep: HTTP {gecis.value.status}, {numara}")
        assert f"SRV-{yil}-{sira}" in numara


def test_tc18_nul_karakteri(istemci, db):
    i = istemci
    i.giris("ayse.yilmaz")
    talep = i.s.request.post("/talepler/yeni", form={
        "cihaz_turu": "Laptop", "marka": "Acer\x00", "model": "Aspire 5", "aciklama": "Fan sesi"})
    giris = i.s.request.post("/giris", form={"eposta": "a\x00", "parola": "x"})
    sayi = db("SELECT count(*) AS n FROM servis_talepleri")[0]["n"]
    i.s.set_content(talep.text())
    i.kare()
    i.not_al(f"Yeni talep: HTTP {talep.status}; giriş: HTTP {giris.status}; talep sayısı: {sayi}")
    assert talep.status == 400 and giris.status == 401
    assert sayi == 9
