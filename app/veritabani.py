"""PostgreSQL bağlantısı."""
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app import ayarlar


@contextmanager
def baglanti():
    """Bir bağlantı açar. Blok hatasız biterse kaydeder, hata olursa bütün değişikliği geri alır."""
    with psycopg.connect(ayarlar.DATABASE_URL, row_factory=dict_row) as conn:
        yield conn
