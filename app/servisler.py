"""İş kuralları (FR-01 ... FR-08, FR-11). Web katmanından bağımsızdır."""
import re
from decimal import Decimal, InvalidOperation

from psycopg.errors import UniqueViolation

from app.guvenlik import parola_dogru_mu, parola_ozeti

EN_BUYUK_TUTAR = Decimal("99999999.99")
EN_KISA_PAROLA = 8
EN_UZUN_PAROLA = 128

# Rol adı -> kullanıcı tablosu. Tablo adı yalnızca buradan alınır, kullanıcıdan gelmez.
ROL_TABLOLARI = {
    "musteri": "musteriler",
    "gorevli": "servis_gorevlileri",
    "teknisyen": "teknisyenler",
}


class ServisHatasi(Exception):
    """Kullanıcıya gösterilecek hata."""


def _saklanamaz(deger: str) -> bool:
    """NUL karakteri ya da UTF-8'e çevrilemeyen karakter içeren metin veritabanına yazılamaz."""
    return "\x00" in deger or any("\ud800" <= k <= "\udfff" for k in deger)


def _nul_yok(deger: str, alan: str):
    """Saklanamayacak metin veritabanına gitmeden reddedilir (SERVIS-50)."""
    if _saklanamaz(deger):
        raise ServisHatasi(f"{alan} geçersiz karakter içeriyor.")


def _zorunlu(deger: str, alan: str, en_uzun: int) -> str:
    _nul_yok(deger, alan)
    deger = deger.strip()
    if not deger:
        raise ServisHatasi(f"{alan} boş bırakılamaz.")
    if len(deger) > en_uzun:
        raise ServisHatasi(f"{alan} en fazla {en_uzun} karakter olabilir.")
    return deger


def giris_yap(conn, eposta: str, parola: str):
    """E-posta ve parola doğruysa kullanıcıyı rolüyle döndürür, değilse None."""
    if _saklanamaz(eposta + parola):
        return None
    for rol, tablo in ROL_TABLOLARI.items():
        k = conn.execute(
            f"SELECT id, ad_soyad, parola_ozeti FROM {tablo} WHERE eposta = %s",
            (eposta.strip().lower(),),
        ).fetchone()
        if k and parola_dogru_mu(parola, k["parola_ozeti"]):
            return {"id": k["id"], "ad_soyad": k["ad_soyad"], "eposta": eposta.strip().lower(), "rol": rol}
    return None


def oturum_gecerli_mi(conn, k) -> bool:
    """Oturumdaki hesap hâlâ var mı? Silinmiş hesabın açık oturumu kullanılamaz (SERVIS-54)."""
    return conn.execute(
        f"SELECT 1 FROM {ROL_TABLOLARI[k['rol']]} WHERE id = %s AND eposta = %s AND ad_soyad = %s",
        (k["id"], k.get("eposta"), k["ad_soyad"]),
    ).fetchone() is not None


def musteri_kaydet(conn, ad_soyad: str, eposta: str, telefon: str, parola: str, parola_tekrar: str):
    """FR-11: yeni müşteri oluşturur. Kayıt ekranından yalnızca müşteri rolü açılabilir."""
    ad_soyad = _zorunlu(ad_soyad, "Ad soyad", 100)
    eposta = _zorunlu(eposta, "E-posta", 150)
    if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", eposta):
        raise ServisHatasi("Geçerli bir e-posta adresi yazın.")
    eposta = eposta.lower()
    telefon = telefon.strip()
    if telefon and not re.fullmatch(r"[0-9+() -]{7,20}", telefon):
        raise ServisHatasi("Geçerli bir telefon numarası yazın ya da alanı boş bırakın.")
    _nul_yok(parola, "Parola")
    if len(parola) < EN_KISA_PAROLA:
        raise ServisHatasi(f"Parola en az {EN_KISA_PAROLA} karakter olmalıdır.")
    if len(parola) > EN_UZUN_PAROLA:
        raise ServisHatasi(f"Parola en fazla {EN_UZUN_PAROLA} karakter olabilir.")
    if parola != parola_tekrar:
        raise ServisHatasi("Parolalar aynı değil.")
    kayitli = ServisHatasi("Bu e-posta adresi zaten kayıtlı.")
    for tablo in ROL_TABLOLARI.values():
        if conn.execute(f"SELECT 1 FROM {tablo} WHERE eposta = %s", (eposta,)).fetchone():
            raise kayitli
    try:
        k = conn.execute(
            "INSERT INTO musteriler (ad_soyad, eposta, telefon, parola_ozeti) "
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (ad_soyad, eposta, telefon or None, parola_ozeti(parola)),
        ).fetchone()
    except UniqueViolation:  # aynı e-postayla aynı anda gelen ikinci kayıt
        raise kayitli from None
    return {"id": k["id"], "ad_soyad": ad_soyad, "eposta": eposta, "rol": "musteri"}


# --- Listeleme -------------------------------------------------------------

TALEP_SORGUSU = """
    SELECT st.id, st.talep_no, st.durum, st.ariza_aciklamasi, st.teknisyen_id,
           st.acilma_zamani, st.atama_zamani, st.tamamlanma_zamani, st.teslim_zamani,
           m.id AS musteri_id, m.ad_soyad AS musteri,
           c.cihaz_turu, c.marka || ' ' || c.model AS cihaz,
           t.ad_soyad AS teknisyen, g.ad_soyad AS atayan,
           tk.inceleme_notu, tk.tutar, tk.durum AS teklif_durumu,
           tk.teklif_zamani, tk.karar_zamani
    FROM servis_talepleri st
    JOIN cihazlar c ON c.id = st.cihaz_id
    JOIN musteriler m ON m.id = c.musteri_id
    LEFT JOIN teknisyenler t ON t.id = st.teknisyen_id
    LEFT JOIN servis_gorevlileri g ON g.id = st.atayan_gorevli_id
    LEFT JOIN teklifler tk ON tk.talep_id = st.id
"""


def talepleri_listele(conn, kullanici):
    """Müşteri kendi taleplerini, teknisyen kendine atananları, görevli hepsini görür."""
    kosul, deger = "", ()
    if kullanici["rol"] == "musteri":
        kosul, deger = "WHERE m.id = %s", (kullanici["id"],)
    elif kullanici["rol"] == "teknisyen":
        kosul, deger = "WHERE st.teknisyen_id = %s", (kullanici["id"],)
    return conn.execute(f"{TALEP_SORGUSU} {kosul} ORDER BY st.id DESC", deger).fetchall()


def talep_getir(conn, kullanici, talep_id: int):
    """Talebi getirir. Kullanıcının görme hakkı yoksa talep yokmuş gibi davranır."""
    t = conn.execute(f"{TALEP_SORGUSU} WHERE st.id = %s", (talep_id,)).fetchone()
    if (
        t is None
        or (kullanici["rol"] == "musteri" and t["musteri_id"] != kullanici["id"])
        or (kullanici["rol"] == "teknisyen" and t["teknisyen_id"] != kullanici["id"])
    ):
        raise ServisHatasi("Talep bulunamadı.")
    return t


def teknisyenleri_listele(conn):
    return conn.execute("SELECT id, ad_soyad FROM teknisyenler ORDER BY ad_soyad").fetchall()


def _talebi_kilitle(conn, kullanici, talep_id: int, beklenen_durum: str):
    """Aynı talebi iki kişi aynı anda değiştiremesin diye satırı kilitler, sonra durumu kontrol eder."""
    conn.execute("SELECT id FROM servis_talepleri WHERE id = %s FOR UPDATE", (talep_id,))
    t = talep_getir(conn, kullanici, talep_id)
    if t["durum"] != beklenen_durum:
        raise ServisHatasi(
            f'Bu işlem yalnızca "{beklenen_durum}" durumundaki talep için yapılabilir '
            f'(şu anki durum: "{t["durum"]}").'
        )
    return t


# --- Süreç adımları --------------------------------------------------------


def talep_ac(conn, musteri, cihaz_turu, marka, model, seri_no, aciklama) -> int:
    """FR-01"""
    cihaz_turu = _zorunlu(cihaz_turu, "Cihaz türü", 50)
    marka = _zorunlu(marka, "Marka", 50)
    model = _zorunlu(model, "Model", 100)
    aciklama = _zorunlu(aciklama, "Arıza açıklaması", 1000)
    _nul_yok(seri_no, "Seri numarası")
    seri_no = seri_no.strip() or None
    if seri_no and len(seri_no) > 50:
        raise ServisHatasi("Seri numarası en fazla 50 karakter olabilir.")

    cihaz = None
    if seri_no:
        cihaz = conn.execute(
            "SELECT id, musteri_id, marka, model FROM cihazlar WHERE seri_no = %s", (seri_no,)
        ).fetchone()
        if cihaz and cihaz["musteri_id"] != musteri["id"]:
            raise ServisHatasi("Bu seri numarası başka bir müşteriye kayıtlı.")
        if cihaz and (cihaz["marka"].lower(), cihaz["model"].lower()) != (marka.lower(), model.lower()):
            raise ServisHatasi(  # SERVIS-51
                f"Bu seri numarası başka bir cihaza kayıtlı: {cihaz['marka']} {cihaz['model']}."
            )
    if cihaz is None:
        try:
            cihaz = conn.execute(
                "INSERT INTO cihazlar (musteri_id, cihaz_turu, marka, model, seri_no) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (musteri["id"], cihaz_turu, marka, model, seri_no),
            ).fetchone()
        except UniqueViolation:  # aynı seri numarasıyla aynı anda gelen ikinci talep
            raise ServisHatasi("Bu seri numarası az önce kaydedildi. Yeniden deneyin.") from None

    # Talep numarası, tablonun kendi sayacından üretilir; aynı numara iki kez verilemez.
    # En az dört hane yazılır; daha uzun numaralar kesilmez (SERVIS-49).
    yeni = conn.execute(
        "WITH n AS (SELECT nextval(pg_get_serial_sequence('servis_talepleri', 'id')) AS id) "
        "INSERT INTO servis_talepleri (id, talep_no, cihaz_id, ariza_aciklamasi) "
        "SELECT id, 'SRV-' || to_char(now(), 'YYYY') || '-' || lpad(id::text, greatest(4, length(id::text)), '0'), %s, %s "
        "FROM n RETURNING id",
        (cihaz["id"], aciklama),
    ).fetchone()
    return yeni["id"]


def teknisyene_ata(conn, gorevli, talep_id: int, teknisyen_id: int):
    """FR-02"""
    _talebi_kilitle(conn, gorevli, talep_id, "Açıldı")
    if not conn.execute("SELECT 1 FROM teknisyenler WHERE id = %s", (teknisyen_id,)).fetchone():
        raise ServisHatasi("Teknisyen bulunamadı.")
    conn.execute(
        "UPDATE servis_talepleri SET teknisyen_id = %s, atayan_gorevli_id = %s, "
        "atama_zamani = CURRENT_TIMESTAMP, durum = 'Atandı' WHERE id = %s",
        (teknisyen_id, gorevli["id"], talep_id),
    )


def tutari_coz(metin: str) -> Decimal:
    """'1500', '1500,50', '1500.50' ve binlik noktalı '1.500' ya da '1.500,50' yazımını kabul eder."""
    metin = metin.strip()
    if re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+(,\d+)?", metin):
        metin = metin.replace(".", "")  # nokta binlik ayırıcıdır (SERVIS-48, SERVIS-55)
    try:
        tutar = Decimal(metin.replace(",", "."))
    except InvalidOperation:
        raise ServisHatasi("Tutar geçerli bir sayı olmalıdır.") from None
    if not tutar.is_finite():
        raise ServisHatasi("Tutar geçerli bir sayı olmalıdır.")
    if tutar <= 0:
        raise ServisHatasi("Tutar sıfırdan büyük olmalıdır.")
    if tutar > EN_BUYUK_TUTAR:
        raise ServisHatasi("Tutar çok büyük.")
    if tutar != tutar.quantize(Decimal("0.01")):
        raise ServisHatasi("Tutar en fazla iki ondalık basamak içerebilir.")
    return tutar


def teklif_ver(conn, teknisyen, talep_id: int, inceleme_notu: str, tutar_metni: str):
    """FR-03"""
    inceleme_notu = _zorunlu(inceleme_notu, "İnceleme notu", 1000)
    tutar = tutari_coz(tutar_metni)
    _talebi_kilitle(conn, teknisyen, talep_id, "Atandı")
    conn.execute(
        "INSERT INTO teklifler (talep_id, inceleme_notu, tutar) VALUES (%s, %s, %s)",
        (talep_id, inceleme_notu, tutar),
    )
    conn.execute("UPDATE servis_talepleri SET durum = 'Teklif Verildi' WHERE id = %s", (talep_id,))


def teklife_karar_ver(conn, musteri, talep_id: int, kabul: bool):
    """FR-04 (kabul) ve FR-05 (ret)"""
    t = _talebi_kilitle(conn, musteri, talep_id, "Teklif Verildi")
    if t["teklif_durumu"] != "Müşteri Bekleniyor":
        raise ServisHatasi("Bu teklif için karar zaten verilmiş.")
    conn.execute(
        "UPDATE teklifler SET durum = %s, karar_zamani = CURRENT_TIMESTAMP WHERE talep_id = %s",
        ("Kabul Edildi" if kabul else "Reddedildi", talep_id),
    )
    if not kabul:
        conn.execute(
            "UPDATE servis_talepleri SET durum = 'Kapandı (Ret)' WHERE id = %s", (talep_id,)
        )


def onarimi_baslat(conn, teknisyen, talep_id: int):
    """FR-06 ve BR-01: kabul edilmiş teklif yoksa onarım başlamaz."""
    t = _talebi_kilitle(conn, teknisyen, talep_id, "Teklif Verildi")
    if t["teklif_durumu"] != "Kabul Edildi":
        raise ServisHatasi("Teklif kabul edilmeden onarım başlayamaz.")
    conn.execute("UPDATE servis_talepleri SET durum = 'Onarımda' WHERE id = %s", (talep_id,))


def onarimi_tamamla(conn, teknisyen, talep_id: int):
    """FR-07"""
    _talebi_kilitle(conn, teknisyen, talep_id, "Onarımda")
    conn.execute(
        "UPDATE servis_talepleri SET durum = 'Onarım Tamamlandı', "
        "tamamlanma_zamani = CURRENT_TIMESTAMP WHERE id = %s",
        (talep_id,),
    )


def teslim_et(conn, gorevli, talep_id: int):
    """FR-08"""
    _talebi_kilitle(conn, gorevli, talep_id, "Onarım Tamamlandı")
    conn.execute(
        "UPDATE servis_talepleri SET durum = 'Teslim Edildi', "
        "teslim_zamani = CURRENT_TIMESTAMP WHERE id = %s",
        (talep_id,),
    )
