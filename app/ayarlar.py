"""Uygulama ayarları. Parola ve anahtar koda yazılmaz, .env dosyasından okunur."""
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

KOK = Path(__file__).resolve().parent.parent
load_dotenv(KOK / ".env")

DATABASE_URL = os.environ.get("DATABASE_URL", "")
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "")
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
