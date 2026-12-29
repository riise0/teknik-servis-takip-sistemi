"""TC-09 ... TC-15: filtreli raporlama modülü (FR-09, FR-10)."""
from datetime import date

import psycopg

from app import ayarlar


def filtrele(i, baslangic, bitis, durum=""):
    i.s.goto("/rapor")
    i.s.fill("[name=baslangic]", baslangic)
    i.s.fill("[name=bitis]", bitis)
    i.s.select_option("[name=durum]", durum)
    i.s.click("text=Filtrele")


def sonuc(i):
    """Ekrandaki kayıt sayısını ve listelenen talep numaralarını (sıralı) döndürür."""
    sayi = int(i.s.locator("#kayit-sayisi").inner_text())
    return sayi, sorted(i.s.locator("tbody tr td:first-child").all_inner_texts())


def test_tc09_iki_olcut_birlikte(istemci):
    i = istemci
    i.giris("zeynep.arslan")
    filtrele(i, "2026-12-02", "2026-12-03", "Teklif Verildi")
    i.kare()
    sayi, liste = sonuc(i)
    i.not_al(f"Kayıt sayısı: {sayi}; liste: {', '.join(liste)}")
    assert (sayi, liste) == (2, ["SRV-2026-0004", "SRV-2026-0005"])


def test_tc10_gun_sinirlari(istemci):
    with psycopg.connect(ayarlar.TEST_DATABASE_URL) as conn:
        degistir = "UPDATE servis_talepleri SET acilma_zamani = %s WHERE id = %s"
        conn.execute(degistir, ("2026-12-04 23:59:59", 7))
        conn.execute(degistir, ("2026-12-05 00:00:00", 8))
    i = istemci
    i.giris("zeynep.arslan")
    filtrele(i, "2026-12-04", "2026-12-04")
    i.kare()
    sayi, liste = sonuc(i)
    i.not_al(f"Kayıt sayısı: {sayi}; liste: {', '.join(liste)}")
    assert (sayi, liste) == (3, ["SRV-2026-0006", "SRV-2026-0007", "SRV-2026-0009"])


def test_tc11_bos_sonuc(istemci):
    i = istemci
    i.giris("zeynep.arslan")
    filtrele(i, "2026-12-01", "2026-12-01", "Açıldı")
    i.kare()
    sayi, liste = sonuc(i)
    bos = i.s.locator("#bos-sonuc").inner_text()
    i.not_al(f"Kayıt sayısı: {sayi}; mesaj: {bos}")
    assert (sayi, liste) == (0, [])
    assert bos == "Filtreye uyan kayıt yok."


def test_tc12_ters_tarih_araligi(istemci):
    i = istemci
    i.giris("zeynep.arslan")
    filtrele(i, "2026-12-05", "2026-12-01")
    i.kare()
    listeler = i.s.locator("table").count()
    i.not_al(f"Mesaj: {i.mesaj()}; sayfadaki liste sayısı: {listeler}")
    assert i.mesaj() == "Başlangıç tarihi bitiş tarihinden sonra olamaz."
    assert listeler == 0


def test_tc13_yeni_talep_raporda(istemci):
    i = istemci
    bugun = date.today().isoformat()

    def say(durum, ad):
        i.giris("zeynep.arslan")
        filtrele(i, bugun, bugun, durum)
        i.kare(ad)
        i.not_al(f'{ad}: "{durum}" = {sonuc(i)[0]}')
        return sonuc(i)[0]

    assert say("Açıldı", "1-once") == 0
    i.giris("ayse.yilmaz")
    i.s.goto("/talepler/yeni")
    for alan, deger in (("cihaz_turu", "Tablet"), ("marka", "Huawei"), ("model", "MatePad"),
                        ("aciklama", "Ekran donuyor")):
        i.s.fill(f"[name={alan}]", deger)
    i.s.click("text=Talebi aç")
    assert say("Açıldı", "2-talep-acildi") == 1
    i.s.goto("/talepler/10")
    i.s.click("button:has-text('Teknisyene ata')")
    assert say("Açıldı", "3-atandiktan-sonra") == 0
    assert say("Atandı", "4-atandi") == 1


def test_tc14_rapor_yetkisi(istemci):
    i = istemci
    i.giris("ayse.yilmaz")
    menu = i.s.locator("nav").inner_text().split("\n")
    yanit = i.s.goto("/rapor")
    i.kare()
    i.not_al(f"HTTP {yanit.status}; mesaj: {i.mesaj()}; menü: {' '.join(menu)}")
    assert yanit.status == 403
    assert i.mesaj() == "Bu işlem için yetkiniz yok."
    assert "Rapor" not in " ".join(menu)


def test_tc15_gecersiz_parametreler(istemci):
    i = istemci
    i.giris("zeynep.arslan")
    for ad, adres in (("tarih", "/rapor?baslangic=2026-02-30"), ("durum", "/rapor?durum=Bilinmeyen")):
        yanit = i.s.goto(adres)
        i.kare(ad)
        i.not_al(f"{adres}: HTTP {yanit.status}, {i.s.locator('body').inner_text().splitlines()[-1]}")
        assert yanit.status < 500
        assert i.s.locator(".mesaj.hata").count() == 1
        assert i.s.locator("table").count() == 0
