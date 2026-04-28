"""
Encryption utilities for TechNova backend.

This module provides field-level encryption using Fernet (symmetric encryption)
for sensitive data like MFA secrets.
"""

import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from django.conf import settings


class EncryptionService:
    """
    Field-level encryption service using Fernet symmetric encryption.
    """

    _instance = None
    _fernet = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._fernet is None:
            self._initialize_fernet()

    def _initialize_fernet(self):
        """Initialize Fernet cipher with key from settings."""
        key = getattr(settings, "MFA_ENCRYPTION_KEY", None)

        if not key:
            raise ValueError(
                "MFA_ENCRYPTION_KEY not configured in settings. "
                'Generate a key using: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key())"'
            )

        if isinstance(key, str):
            key = key.encode() if isinstance(key, str) else key

        try:
            self._fernet = Fernet(key)
        except Exception as e:
            raise ValueError(f"Invalid MFA_ENCRYPTION_KEY: {e}")

    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt a plaintext string.

        Args:
            plaintext (str): String to encrypt

        Returns:
            str: Base64-encoded encrypted string
        """
        if not plaintext:
            return ""

        encrypted = self._fernet.encrypt(plaintext.encode())
        return encrypted.decode()

    def decrypt(self, encrypted: str) -> str:
        """
        Decrypt an encrypted string.

        Args:
            encrypted (str): Base64-encoded encrypted string

        Returns:
            str: Decrypted plaintext string
        """
        if not encrypted:
            return ""

        try:
            decrypted = self._fernet.decrypt(encrypted.encode())
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Failed to decrypt: {e}")


def generate_encryption_key() -> bytes:
    """
    Generate a new Fernet encryption key.

    Returns:
        bytes: Encryption key
    """
    return Fernet.generate_key()


encryption_service = EncryptionService()
