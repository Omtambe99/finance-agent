import asyncio
from datetime import date
from unittest.mock import AsyncMock

from app.cache.retrieval import make_search_key
from app.retrieval import hybrid
from app.retrieval.base import RetrievedChunk


def test_filter_order_does_not_change_key():
    filters = {"ticker": "AAPL", "filing_type": "10-K"}
    reordered = dict(reversed(list(filters.items())))
    assert make_search_key("sales", filters, k=3) == make_search_key("sales", reordered, k=3)


def test_search_cache_respects_result_limit(monkeypatch):
    cache = {}

    async def store(key, rows):
        cache[key] = rows

    chunks = [
        RetrievedChunk(str(i), "f", "AAPL", "10-K", date(2024, 1, 1), None, "sales", 1.0)
        for i in range(4)
    ]
    vector = AsyncMock(return_value=chunks)
    monkeypatch.setattr(hybrid, "get_cached_search", AsyncMock(side_effect=cache.get))
    monkeypatch.setattr(hybrid, "set_cached_search", store)
    monkeypatch.setattr(hybrid, "vector_search", vector)
    monkeypatch.setattr(hybrid, "bm25_search", AsyncMock(return_value=[]))

    async def run():
        for limit in (2, 4, 2, 4):
            results = await hybrid.hybrid_search(AsyncMock(), "sales", k=limit)
            assert len(results) == limit

    asyncio.run(run())
    assert vector.await_count == 2
