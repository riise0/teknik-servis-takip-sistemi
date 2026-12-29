"""Veritabanını oluşturur, tabloları kurar ve örnek veriyi ekler.

Kullanım:  python kur.py          (DATABASE_URL içindeki veritabanı)
           python kur.py --bos    (örnek talep ve müşteri olmadan, yalnızca bir görevli ve bir teknisyen)
           python kur.py --test   (TEST_DATABASE_URL içindeki veritabanı)
Dikkat: Aynı veritabanı varsa içindeki veriler silinir ve örnek veri yeniden yüklenir.
"""
import sys

import psycopg
from psycopg import conninfo, sql

from app import ayarlar

BOSALT = """
TRUNCATE teklifler, servis_talepleri, cihazlar, musteriler RESTART IDENTITY;
DELETE FROM servis_gorevlileri WHERE id > 1;
DELETE FROM teknisyenler WHERE id > 1;
"""


def kur(url: str, bos: bool = False):
    ad = conninfo.conninfo_to_dict(url)["dbname"]
    yonetim = conninfo.make_conninfo(url, dbname="postgres")
    with psycopg.connect(yonetim, autocommit=True) as conn:
        if not conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (ad,)).fetchone():
            conn.execute(sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(sql.Identifier(ad)))
    with psycopg.connect(url) as conn:
        for dosya in ("schema.sql", "seed.sql"):
            conn.execute((ayarlar.KOK / "sql" / dosya).read_text(encoding="utf-8"))
        if bos:
            conn.execute(BOSALT)
    return ad


if __name__ == "__main__":
    test = "--test" in sys.argv
    adres = ayarlar.TEST_DATABASE_URL if test else ayarlar.DATABASE_URL
    if not adres:
        sys.exit("Önce .env.example dosyasını .env adıyla kopyalayıp parolanızı yazın.")
    print(f'"{kur(adres, "--bos" in sys.argv)}" veritabanı kuruldu.')
