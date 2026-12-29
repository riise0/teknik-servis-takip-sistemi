"""NFR-01, NFR-02 ve NFR-03 ölçümü. Ayrı bir veritabanı kurar, bitince siler.

Çalıştırma: python -m tests.nfr_olcum
"""
import time
from datetime import datetime

import psycopg
from psycopg import conninfo

from app import ayarlar, raporlar
from kur import kur
from psycopg.rows import dict_row

URL = conninfo.make_conninfo(ayarlar.TEST_DATABASE_URL, dbname="servis_olcum")
HATALI = {
    "geçersiz durum": "UPDATE servis_talepleri SET durum = 'Bilinmeyen' WHERE id = 6",
    "sıfır tutar": "INSERT INTO teklifler (talep_id, inceleme_notu, tutar) VALUES (6, 'x', 0)",
    "negatif tutar": "INSERT INTO teklifler (talep_id, inceleme_notu, tutar) VALUES (6, 'x', -1)",
    "olmayan cihaz": "INSERT INTO servis_talepleri (talep_no, cihaz_id, ariza_aciklamasi) "
                     "VALUES ('X', 9999, 'x')",
}


def sure(islem):
    t = time.perf_counter()
    sonuc = islem()
    return (time.perf_counter() - t) * 1000, sonuc


def main():
    print(f"NFR ölçümü – {datetime.now():%d.%m.%Y %H:%M}")
    ms, _ = sure(lambda: kur(URL))
    print(f"NFR-03 kurulum: {ms:.0f} ms, hatasız (hedef < 60.000 ms)")
    with psycopg.connect(URL, row_factory=dict_row) as conn:
        for ad, komut in HATALI.items():
            try:
                with conn.transaction():
                    conn.execute(komut)
                print(f"NFR-02 {ad}: KABUL EDİLDİ")
            except psycopg.errors.IntegrityError as e:
                print(f"NFR-02 {ad}: reddedildi ({e.diag.constraint_name})")
        conn.execute(
            "INSERT INTO cihazlar (musteri_id, cihaz_turu, marka, model) "
            "SELECT g % 3 + 1, 'Laptop', 'Marka', 'Model ' || g FROM generate_series(1, 10000) g")
        conn.execute(
            "INSERT INTO servis_talepleri (talep_no, cihaz_id, ariza_aciklamasi, acilma_zamani, "
            "teknisyen_id, atayan_gorevli_id, atama_zamani, durum) "
            "SELECT 'OLC-' || g, g + 9, 'Ölçüm', timestamp '2026-01-01' + g * interval '50 minutes', "
            "g % 3 + 1, 1, now(), 'Teklif Verildi' FROM generate_series(1, 10000) g")
        conn.execute("INSERT INTO teklifler (talep_id, inceleme_notu, tutar) "
                     "SELECT id, 'Ölçüm', 100 FROM servis_talepleri WHERE talep_no LIKE 'OLC-%'")
        conn.commit()
        conn.execute("ANALYZE")
        metin = (ayarlar.KOK / "sql" / "queries.sql").read_text(encoding="utf-8")
        sorgular = [s for s in metin.split(";") if "SELECT" in s]
        for no, s in enumerate(sorgular, 1):
            ms, satir = sure(lambda s=s: conn.execute(s).fetchall())
            print(f"NFR-01 queries.sql sorgu {no}: {ms:.0f} ms, {len(satir)} satır (hedef < 2.000 ms)")
        ms, satir = sure(lambda: raporlar.talepleri_filtrele(
            conn, "2026-03-01", "2026-03-31", "Teklif Verildi"))
        print(f"NFR-01 rapor filtresi: {ms:.0f} ms, {len(satir)} satır (hedef < 2.000 ms)")
    with psycopg.connect(conninfo.make_conninfo(URL, dbname="postgres"), autocommit=True) as conn:
        conn.execute("DROP DATABASE servis_olcum")


if __name__ == "__main__":
    main()
