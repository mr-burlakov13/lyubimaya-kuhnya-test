"""
Unit tests for cache module.
"""
import pytest
from time import sleep

from src.core.cache import InMemoryCache


def test_cache_set_and_get():
    """Test setting and getting cache values."""
    cache = InMemoryCache()
    cache.set("key1", "value1", ttl_seconds=60)

    assert cache.get("key1") == "value1"


def test_cache_get_nonexistent():
    """Test getting non-existent key."""
    cache = InMemoryCache()

    assert cache.get("nonexistent") is None


def test_cache_expiry():
    """Test cache expiry."""
    cache = InMemoryCache()
    cache.set("key1", "value1", ttl_seconds=1)

    assert cache.get("key1") == "value1"

    # Wait for expiry
    sleep(1.1)

    assert cache.get("key1") is None


def test_cache_invalidate():
    """Test cache invalidation by pattern."""
    cache = InMemoryCache()
    cache.set("deals_summary:1", {"total": 10}, ttl_seconds=60)
    cache.set("deals_summary:2", {"total": 20}, ttl_seconds=60)
    cache.set("sales_funnel:1", {"stages": []}, ttl_seconds=60)

    # Invalidate deals_summary entries
    cache.invalidate("deals_summary")

    assert cache.get("deals_summary:1") is None
    assert cache.get("deals_summary:2") is None
    assert cache.get("sales_funnel:1") is not None


def test_cache_clear():
    """Test clearing entire cache."""
    cache = InMemoryCache()
    cache.set("key1", "value1", ttl_seconds=60)
    cache.set("key2", "value2", ttl_seconds=60)
    cache.set("key3", "value3", ttl_seconds=60)

    cache.clear()

    assert cache.get("key1") is None
    assert cache.get("key2") is None
    assert cache.get("key3") is None


def test_cache_complex_values():
    """Test caching complex data structures."""
    cache = InMemoryCache()
    data = {
        "summary": {"total": 100, "won": 50},
        "funnel": [{"stage": "proposal", "count": 10}],
    }

    cache.set("analytics:1", data, ttl_seconds=60)

    cached = cache.get("analytics:1")
    assert cached == data
    assert cached["summary"]["total"] == 100

