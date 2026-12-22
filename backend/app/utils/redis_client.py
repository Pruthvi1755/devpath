"""Optional Redis client with graceful in-memory fallback when Redis is unavailable."""
from __future__ import annotations

import json
import logging
import time
from typing import Any

import redis

from app.config import get_settings

logger = logging.getLogger(__name__)


class CacheClient:
    def __init__(self) -> None:
        self._client: redis.Redis | None = None
        self._memory: dict[str, tuple[float, str]] = {}
        self._init_done = False

    def _connect(self) -> redis.Redis | None:
        if self._init_done:
            return self._client
        self._init_done = True
        url = get_settings().redis_url.strip()
        if not url:
            return None
        try:
            client = redis.from_url(url, socket_connect_timeout=0.5, socket_timeout=0.5, decode_responses=True)
            client.ping()
            self._client = client
        except Exception as exc:
            logger.info("Redis unavailable, using in-memory fallback cache: %s", exc)
            self._client = None
        return self._client

    @property
    def backend_name(self) -> str:
        return "redis" if self._connect() is not None else "memory-fallback"

    def get_json(self, key: str) -> Any | None:
        client = self._connect()
        if client is not None:
            try:
                raw = client.get(key)
                return json.loads(raw) if raw is not None else None
            except Exception:
                pass
        entry = self._memory.get(key)
        if not entry:
            return None
        expires_at, raw = entry
        if time.time() > expires_at:
            self._memory.pop(key, None)
            return None
        return json.loads(raw)

    def set_json(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        raw = json.dumps(value)
        client = self._connect()
        if client is not None:
            try:
                client.setex(key, ttl_seconds, raw)
                return
            except Exception:
                pass
        self._memory[key] = (time.time() + ttl_seconds, raw)

    def delete(self, key: str) -> None:
        client = self._connect()
        if client is not None:
            try:
                client.delete(key)
            except Exception:
                pass
        self._memory.pop(key, None)


cache = CacheClient()
