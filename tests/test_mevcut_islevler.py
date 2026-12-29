"""TC-01 ... TC-08: vize kapsamındaki işlevler. Modülden önce ve sonra aynen çalıştırılır."""
from datetime import datetime
from decimal import Decimal

TALEP = "SELECT * FROM servis_talepleri WHERE id = %s"
TEKLIF = "SELECT * FROM teklifler WHERE talep_id = %s"


def talep_formu(i, tur, marka, model, seri, aciklama):
    i.s.goto("/talepler/yeni")
    for alan, deger in zip(
        ("cihaz_turu", "marka", "model", "seri_no", "aciklama"),
        (tur, marka, model, seri, aciklama), strict=True,
    ):
        i.s.fill(f"[name={alan}]", deger)
    i.s.click("text=Talebi aç")


def test_tc01_talep_acma(istemci, db):
    i = istemci
    i.giris("ayse.yilmaz")
    talep_formu(i, "Laptop", "Acer", "Aspire 5", "SN-TEST-01", "Fan sesi yüksek")
    baslik = i.s.locator("h1").inner_text()
    i.kare()
    i.not_al(f"Sayfa başlığı: {baslik}; mesaj: {i.mesaj()}")
    assert i.durum() == "Açıldı"
    assert f"SRV-{datetime.now().year}-0010" in baslik
    assert db(TALEP, 10)[0]["durum"] == "Açıldı"


def test_tc02_bos_marka(istemci, db):
    i = istemci
    i.giris("ayse.yilmaz")
    talep_formu(i, "Laptop", "   ", "Aspire 5", "", "Fan sesi yüksek")
    i.kare()
    sayi = db("SELECT count(*) AS n FROM servis_talepleri")[0]["n"]
    i.not_al(f"Mesaj: {i.mesaj()}; talep sayısı: {sayi}")
    assert i.mesaj() == "Marka boş bırakılamaz."
    assert sayi == 9


def test_tc03_teknisyene_atama(istemci, db):
    i = istemci
    i.giris("servisgorevlisi1")
    i.s.goto("/talepler/7")
    i.s.select_option("[name=teknisyen_id]", label="Burak Şahin")
    i.s.click("button:has-text('Teknisyene ata')")
    i.kare()
    t = db(TALEP, 7)[0]
    i.not_al(f"Durum: {i.durum()}; teknisyen_id: {t['teknisyen_id']}; "
             f"atayan_gorevli_id: {t['atayan_gorevli_id']}; atama zamanı: {t['atama_zamani']}")
    assert i.durum() == "Atandı"
    assert (t["teknisyen_id"], t["atayan_gorevli_id"]) == (2, 1)
    assert t["atama_zamani"] is not None


def test_tc04_teklif_tutari_siniri(istemci, db):
    i = istemci
    i.giris("teknisyen1")

    def teklif(tutar):
        i.s.goto("/talepler/6")
        i.s.fill("[name=inceleme_notu]", "Şarj soketi değişecek")
        i.s.fill("[name=tutar]", tutar)
        i.s.click("button:has-text('Teklif ver')")

    teklif("0")
    i.kare("tutar-0")
    i.not_al(f"0 TL: {i.mesaj()}, durum {i.durum()}")
    assert i.mesaj() == "Tutar sıfırdan büyük olmalıdır."
    assert i.durum() == "Atandı" and db(TEKLIF, 6) == []

    teklif("0,01")
    i.kare("tutar-0.01")
    i.not_al(f"0,01 TL: {i.mesaj()}, durum {i.durum()}")
    assert i.durum() == "Teklif Verildi"
    tk = db(TEKLIF, 6)[0]
    assert (tk["tutar"], tk["durum"]) == (Decimal("0.01"), "Müşteri Bekleniyor")


def test_tc05_kabulsuz_onarim(istemci, db):
    i = istemci
    i.giris("teknisyen1")
    i.s.goto("/talepler/4")
    i.s.click("text=Onarımı başlat")
    i.kare()
    i.not_al(f"Mesaj: {i.mesaj()}; durum: {i.durum()}")
    assert i.mesaj() == "Teklif kabul edilmeden onarım başlayamaz."
    assert db(TALEP, 4)[0]["durum"] == "Teklif Verildi"


def test_tc06_teklifi_reddetme(istemci, db):
    i = istemci
    i.giris("mehmet.kaya")
    i.s.goto("/talepler/4")
    i.s.click("text=Teklifi reddet")
    i.kare("ret")
    tk = db(TEKLIF, 4)[0]
    i.not_al(f"Teklif: {tk['durum']}, talep: {i.durum()}, karar zamanı: {tk['karar_zamani']}")
    assert tk["durum"] == "Reddedildi" and tk["karar_zamani"] is not None
    assert i.durum() == "Kapandı (Ret)"

    i.giris("teknisyen1")
    yanit = i.s.request.post("/talepler/4/onarim-baslat")
    i.s.goto(yanit.url)
    i.kare("onarim-istegi")
    i.not_al(f"Onarım isteği: {i.mesaj()}")
    assert i.s.locator(".mesaj.hata").count() == 1
    assert db(TALEP, 4)[0]["durum"] == "Kapandı (Ret)"


def test_tc07_baska_musterinin_teklifi(istemci, db):
    i = istemci
    i.giris("elif.demir")
    i.s.goto("/talepler/4")
    i.kare()
    ilk = i.mesaj()
    yanit = i.s.request.post("/talepler/4/kabul")
    durum = db(TEKLIF, 4)[0]["durum"]
    i.not_al(f"Sayfa: {ilk}; kabul isteği HTTP {yanit.status}; teklif: {durum}")
    assert ilk == "Talep bulunamadı."
    assert durum == "Müşteri Bekleniyor"


def test_tc08_bastan_sona_surec(istemci, db):
    i = istemci

    def adim(kisi, dugme):
        i.giris(kisi)
        i.s.goto("/talepler/10")
        if dugme == "Teknisyene ata":
            i.s.select_option("[name=teknisyen_id]", label="Deniz Aydın")
        elif dugme == "Teklif ver":
            i.s.fill("[name=inceleme_notu]", "Şarj entegresi arızalı")
            i.s.fill("[name=tutar]", "1250,50")
        i.s.click(f"button:has-text('{dugme}')")
        i.not_al(f"{dugme} → {i.durum()}")

    i.giris("elif.demir")
    talep_formu(i, "Telefon", "Nokia", "G42", "", "Şarj olmuyor")
    i.not_al(f"Talep açma → {i.durum()}")
    adim("hakan.celik", "Teknisyene ata")
    adim("deniz.aydin", "Teklif ver")
    adim("elif.demir", "Teklifi kabul et")
    adim("deniz.aydin", "Onarımı başlat")
    adim("deniz.aydin", "Onarımı tamamla")
    adim("hakan.celik", "Cihazı teslim et")
    i.kare()
    t, tk = db(TALEP, 10)[0], db(TEKLIF, 10)[0]
    zamanlar = (t["atama_zamani"], tk["karar_zamani"], t["tamamlanma_zamani"], t["teslim_zamani"])
    i.not_al(f"teklif: {tk['durum']}, {tk['tutar']} TL; atama, karar, tamamlanma, teslim zamanları: "
             + ", ".join(f"{z:%H:%M:%S}" if z else "yok" for z in zamanlar))
    assert t["durum"] == "Teslim Edildi" and tk["durum"] == "Kabul Edildi"
    assert tk["tutar"] == Decimal("1250.50")
    assert all(zamanlar)
