"""Parola özeti (PBKDF2-SHA256). Biçim: pbkdf2_sha256$tur$tuz$özet"""
import hashlib
import hmac


def parola_dogru_mu(parola: str, kayitli: str) -> bool:
    _, tur, tuz, ozet = kayitli.split("$")
    hesaplanan = hashlib.pbkdf2_hmac("sha256", parola.encode(), bytes.fromhex(tuz), int(tur)).hex()
    return hmac.compare_digest(hesaplanan, ozet)
