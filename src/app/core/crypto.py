"""Phone numbers are encrypted in the database (Act 843, NFR06).

Encrypted text cannot be searched, so we also store a keyed hash (phone_hash) of the number.
Use the hash to find a user by phone; use decrypt() to read the number back.
"""

import base64
import hashlib
import hmac

from cryptography.fernet import Fernet

from app.core.config import settings


def _fernet() -> Fernet:
    key = base64.urlsafe_b64encode(hashlib.sha256(settings.secret_key.encode()).digest())
    return Fernet(key)


def encrypt(text: str) -> str:
    return _fernet().encrypt(text.encode()).decode()


def decrypt(token: str) -> str:
    return _fernet().decrypt(token.encode()).decode()


def normalize_phone(phone: str) -> str:
    """'024 123 4567' -> '+233241234567'"""
    phone = "".join(ch for ch in phone if ch.isdigit() or ch == "+")
    if phone.startswith("0") and len(phone) == 10:
        phone = "+233" + phone[1:]
    elif phone.startswith("233"):
        phone = "+" + phone
    return phone


def hash_phone(phone: str) -> str:
    return hmac.new(settings.secret_key.encode(), phone.encode(), hashlib.sha256).hexdigest()
