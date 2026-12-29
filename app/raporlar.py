"""Filtreli raporlama modülü (FR-09, FR-10)."""
from datetime import date

from app.servisler import TALEP_SORGUSU, ServisHatasi

DURUMLAR = [
    "Açıldı",
    "Atandı",
    "Teklif Verildi",
    "Onarımda",
    "Onarım Tamamlandı",
    "Teslim Edildi",
    "Kapandı (Ret)",
]


def _tarihi_coz(metin: str, alan: str):
    if not metin:
        return None
    try:
        return date.fromisoformat(metin)
    except ValueError:
        raise ServisHatasi(f"{alan} geçerli bir tarih olmalıdır.") from None


def talepleri_filtrele(conn, baslangic: str, bitis: str, durum: str):
    """Boş bırakılan ölçüt uygulanmaz; verilen ölçütlerin hepsi birlikte (AND) uygulanır."""
    ilk_gun = _tarihi_coz(baslangic, "Başlangıç tarihi")
    son_gun = _tarihi_coz(bitis, "Bitiş tarihi")
    if ilk_gun and son_gun and ilk_gun > son_gun:
        raise ServisHatasi("Başlangıç tarihi bitiş tarihinden sonra olamaz.")
    if durum and durum not in DURUMLAR:
        raise ServisHatasi("Tanımsız talep durumu.")

    kosullar, degerler = [], []
    if ilk_gun:
        kosullar.append("st.acilma_zamani >= %s")
        degerler.append(ilk_gun)
    if son_gun:
        # Bitiş gününün tamamı dahil olsun diye ertesi günün başından küçük olanlar alınır.
        kosullar.append("st.acilma_zamani < %s::date + 1")
        degerler.append(son_gun)
    if durum:
        kosullar.append("st.durum = %s")
        degerler.append(durum)
    where = "WHERE " + " AND ".join(kosullar) if kosullar else ""
    return conn.execute(
        f"{TALEP_SORGUSU} {where} ORDER BY st.acilma_zamani, st.id", degerler
    ).fetchall()
