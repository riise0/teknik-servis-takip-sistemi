"""Parola özeti (PBKDF2-SHA256). Biçim: pbkdf2_sha256$tur$tuz$özet"""
import hashlib
import hmac
import secrets

TUR_SAYISI = 200_000


def parola_ozeti(parola: str) -> str:
    """Her parola için rastgele bir tuz üretir; parolanın kendisi saklanmaz."""
    tuz = secrets.token_bytes(16)
    ozet = hashlib.pbkdf2_hmac("sha256", parola.encode(), tuz, TUR_SAYISI).hex()
    return f"pbkdf2_sha256${TUR_SAYISI}${tuz.hex()}${ozet}"


def parola_dogru_mu(parola: str, kayitli: str) -> bool:
    _, tur, tuz, ozet = kayitli.split("$")
    hesaplanan = hashlib.pbkdf2_hmac("sha256", parola.encode(), bytes.fromhex(tuz), int(tur)).hex()
    return hmac.compare_digest(hesaplanan, ozet)
