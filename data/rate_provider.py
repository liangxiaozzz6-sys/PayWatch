import json
import os
import time
from datetime import datetime, timedelta

import httpx

from config import RATE_API_URL, RATE_CACHE_TTL, MEMORY_DIR


class RateProvider:
    """真实汇率数据提供者，带本地缓存和历史存储"""

    def __init__(self):
        os.makedirs(MEMORY_DIR, exist_ok=True)
        self._cache_file = os.path.join(MEMORY_DIR, "rate_cache.json")
        self._history_file = os.path.join(MEMORY_DIR, "rate_history.json")
        self._cache = self._load_cache()

    def _load_cache(self) -> dict:
        try:
            if os.path.exists(self._cache_file):
                with open(self._cache_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
        return {}

    def _save_cache(self):
        try:
            os.makedirs(os.path.dirname(self._cache_file), exist_ok=True)
            with open(self._cache_file, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, ensure_ascii=False)
        except OSError:
            pass

    def _is_cache_valid(self) -> bool:
        ts = self._cache.get("timestamp", 0)
        return (time.time() - ts) < RATE_CACHE_TTL

    def _fetch_from_api(self, base: str = "USD") -> dict | None:
        try:
            url = f"{RATE_API_URL}/{base}"
            resp = httpx.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("result") == "success":
                return data.get("rates", {})
        except Exception:
            return None

    def _append_history(self, rates: dict):
        try:
            history = self._load_history()
            entry = {
                "timestamp": datetime.now().isoformat(),
                "rates": rates,
            }
            history.append(entry)
            if len(history) > 1500:
                history = history[-1440:]
            with open(self._history_file, "w", encoding="utf-8") as f:
                json.dump(history, f, ensure_ascii=False)
        except OSError:
            pass

    def _load_history(self) -> list:
        try:
            if os.path.exists(self._history_file):
                with open(self._history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
        return []

    def get_rate(self, pair: str) -> float | None:
        """获取汇率，如 USD/CNY -> 7.24"""
        parts = pair.upper().split("/")
        if len(parts) != 2:
            return None
        base, target = parts

        if self._is_cache_valid() and base in self._cache.get("data", {}):
            return self._cache["data"][base].get(target)

        rates = self._fetch_from_api(base)
        if rates:
            self._cache = {
                "timestamp": time.time(),
                "data": {base: rates},
            }
            self._save_cache()
            self._append_history({f"{base}/{target}": rates.get(target)})
            return rates.get(target)

        return None

    def get_all_rates(self) -> dict[str, float]:
        """获取所有关注的货币对汇率"""
        pairs = ["USD/CNY", "EUR/CNY", "MYR/CNY"]
        result = {}
        for pair in pairs:
            rate = self.get_rate(pair)
            if rate:
                result[pair] = rate
        return result

    def get_history(self, pair: str, days: int = 7) -> list[dict]:
        """获取历史汇率数据"""
        history = self._load_history()
        cutoff = datetime.now() - timedelta(days=days)
        result = []
        for entry in history:
            ts = datetime.fromisoformat(entry["timestamp"])
            if ts >= cutoff:
                rate = entry["rates"].get(pair)
                if rate:
                    result.append({"timestamp": entry["timestamp"], "rate": rate})
        return result

    def get_history_rates(self, pair: str, days: int = 7) -> list[float]:
        """获取历史汇率数值列表（用于计算均线）"""
        history = self.get_history(pair, days)
        if history:
            return [h["rate"] for h in history]
        # fallback: 如果没有历史数据，返回模拟数据
        fallback = {
            "USD/CNY": [7.21, 7.19, 7.22, 7.20, 7.23, 7.25, 7.24],
            "EUR/CNY": [7.82, 7.80, 7.83, 7.84, 7.86, 7.85, 7.85],
            "MYR/CNY": [1.57, 1.56, 1.58, 1.57, 1.59, 1.58, 1.58],
        }
        return fallback.get(pair.upper(), [])
