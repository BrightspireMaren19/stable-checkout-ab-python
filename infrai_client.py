import json
import os
import time
import urllib.error
import urllib.request


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: object, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc"):
        self.base_url = base_url.rstrip("/")
        self.key = os.environ.get("INFRAI_API_KEY")
        if not self.key:
            raise RuntimeError("Set INFRAI_API_KEY before using the service")

    def call(self, method: str, path: str, payload: dict | None = None) -> dict:
        body = None if payload is None else json.dumps(payload).encode()
        request = urllib.request.Request(
            self.base_url + path,
            data=body,
            method=method,
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
                    raw = response.read()
            except urllib.error.HTTPError as exc:
                status = exc.code
                raw = exc.read()
                if status == 429 and attempt < 3:
                    delay = exc.headers.get("Retry-After")
                    time.sleep(float(delay) if delay else 2**attempt)
                    continue
                if status >= 500:
                    raise RuntimeError(f"Infrai transport error {status}") from exc
            except urllib.error.URLError as exc:
                raise RuntimeError("Infrai transport error") from exc
            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "UNKNOWN"), error, status)
            return envelope.get("data") or {}
        raise RuntimeError("Infrai request retry budget exhausted")

    def resolve_user(self, user_id: str) -> dict:
        return self.call("GET", f"/v1/auth/user/get/{user_id}")

    def flag_value(self, key: str) -> dict:
        return self.call("GET", f"/v1/flags/get_value/{key}")
