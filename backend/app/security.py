"""密码、登录会话、限制频率。只用标准库。"""
import hashlib
import hmac
import secrets
import threading
import time
from collections import defaultdict, deque

N, R, P = 2 ** 14, 8, 1
MIN_PASSWORD = 10


def hash_password(pw):
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=N, r=R, p=P, dklen=32)
    return f"scrypt${N}${R}${P}${salt.hex()}${h.hex()}"


def check_password(pw, stored):
    try:
        _, n, r, p, salt, h = stored.split("$")
        got = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(got.hex(), h)


# 账号不存在时也算一次，免得从响应快慢看出有没有这个账号
DUMMY = hash_password(secrets.token_urlsafe(16))


def new_token():
    return secrets.token_urlsafe(32)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class Limiter:
    """记在内存里的滑动窗口计数。单进程够用，重启清零。"""

    def __init__(self):
        self.hits = defaultdict(deque)
        self.lock = threading.Lock()

    def _trim(self, key, window):
        q, edge = self.hits[key], time.monotonic() - window
        while q and q[0] < edge:
            q.popleft()
        return q

    def count(self, key, window):
        with self.lock:
            n = len(self._trim(key, window))
            if not n:
                self.hits.pop(key, None)
            return n

    def add(self, key):
        with self.lock:
            self.hits[key].append(time.monotonic())

    def allow(self, key, limit, window):
        """没超就记一次并放行。"""
        with self.lock:
            q = self._trim(key, window)
            if len(q) >= limit:
                return False
            q.append(time.monotonic())
            return True

    def clear(self, key):
        with self.lock:
            self.hits.pop(key, None)
