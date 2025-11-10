import json
from typing import List, Dict, Any, Optional

import requests


class ABEClient:
    """
    Python 3 client for the ABE microservice (running in Docker on port 8080).
    """

    def __init__(self, base_url: str = "http://localhost:8080") -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def health(self) -> bool:
        try:
            resp = self.session.get(f"{self.base_url}/health", timeout=5)
            return resp.ok
        except requests.RequestException:
            return False

    def setup(self) -> None:
        resp = self.session.post(f"{self.base_url}/setup", timeout=10)
        resp.raise_for_status()

    def keygen(self, attributes: List[str]) -> Dict[str, Any]:
        payload = {"attributes": attributes}
        resp = self.session.post(
            f"{self.base_url}/keygen",
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("key")

    def encrypt(self, message: str, policy: str) -> Dict[str, Any]:
        payload = {"message": message, "policy": policy}
        resp = self.session.post(
            f"{self.base_url}/encrypt",
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("ciphertext")

    def decrypt(self, ciphertext: Dict[str, Any], key: Dict[str, Any]) -> Optional[str]:
        payload = {"ciphertext": ciphertext, "key": key}
        resp = self.session.post(
            f"{self.base_url}/decrypt",
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        if not data.get("authorized"):
            return None
        message_bytes = data.get("message")
        if message_bytes is None:
            return None
        # Flask returns bytes already decoded to str; ensure string
        return message_bytes if isinstance(message_bytes, str) else str(message_bytes)

