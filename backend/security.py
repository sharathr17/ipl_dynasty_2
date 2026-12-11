import base64
import hashlib
import hmac
import json
import os
import re
import time
from collections import defaultdict, deque
from typing import Optional, Dict, Any

from .config import SECRET_KEY, TOKEN_EXPIRE_HOURS, RATE_LIMIT_PER_MINUTE

_RATE_BUCKETS: Dict[str, deque] = defaultdict(deque)


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"pbkdf2_sha256$100000${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algo, iter_s, salt_hex, dk_hex = stored_hash.split("$")
        if algo != "pbkdf2_sha256":
            return False
        iters = int(iter_s)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(dk_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iters)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def create_access_token(user_id: int, username: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "username": username,
        "role": role,
        "exp": int(time.time()) + TOKEN_EXPIRE_HOURS * 3600,
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        if not token or "." not in token:
            return None
        b64, sig = token.split(".", 1)
        expected_sig = hmac.new(SECRET_KEY.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return None
        padding = "=" * ((4 - len(b64) % 4) % 4)
        raw = base64.urlsafe_b64decode(b64 + padding).decode("utf-8")
        payload = json.loads(raw)
        if payload.get("exp", 0) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def sanitize_text(value: str, max_len: int = 80) -> str:
    cleaned = re.sub(r"[<>\"'`\x00-\x1f\x7f]", "", value.strip())
    return cleaned[:max_len]


def check_rate_limit(key: str, limit: int = RATE_LIMIT_PER_MINUTE) -> bool:
    now = time.time()
    window_start = now - 60.0
    dq = _RATE_BUCKETS[key]
    while dq and dq[0] < window_start:
        dq.popleft()
    if len(dq) >= limit:
        return False
    dq.append(now)
    return True
