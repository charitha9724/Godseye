# crypto_utils.py
import os
from cryptography.fernet import Fernet

_KEY_PATH = "secret.key"
_fernet = None


def _load_or_create_key() -> bytes:
    """
    Load AES-based key from file, or create one if it doesn't exist.
    """
    if os.path.exists(_KEY_PATH):
        with open(_KEY_PATH, "rb") as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        with open(_KEY_PATH, "wb") as f:
            f.write(key)
        return key


def get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        key = _load_or_create_key()
        _fernet = Fernet(key)
    return _fernet


def encrypt_bytes(data: bytes) -> bytes:
    """
    Encrypt raw bytes (image, frame, etc.) using AES-based Fernet.
    """
    f = get_fernet()
    return f.encrypt(data)


def decrypt_bytes(token: bytes) -> bytes:
    """
    Decrypt previously encrypted bytes.
    """
    f = get_fernet()
    return f.decrypt(token)
