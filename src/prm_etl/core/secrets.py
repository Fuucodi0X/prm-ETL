from __future__ import annotations

import base64
import json
from pathlib import Path

from cryptography.fernet import Fernet


class SecretsError(RuntimeError):
    pass


def load_encrypted_secrets(file_path: str | None, key: str | None) -> dict[str, str]:
    if not file_path:
        return {}
    if not key:
        raise SecretsError("Encrypted secrets file configured but PRM_ETL_SECRETS_KEY is not set")

    payload = Path(file_path).read_bytes()
    fernet = Fernet(_normalize_fernet_key(key))
    decrypted = fernet.decrypt(payload)
    data = json.loads(decrypted.decode("utf-8"))

    if not isinstance(data, dict):
        raise SecretsError("Decrypted secrets payload must be a JSON object")

    return {str(k): str(v) for k, v in data.items()}


def _normalize_fernet_key(raw_key: str) -> bytes:
    # Support either proper fernet keys or 32-byte values.
    if len(raw_key) == 44:
        return raw_key.encode("utf-8")

    raw_bytes = raw_key.encode("utf-8")
    if len(raw_bytes) < 32:
        raise SecretsError("PRM_ETL_SECRETS_KEY must be a valid Fernet key or at least 32 bytes")

    return base64.urlsafe_b64encode(raw_bytes[:32])
