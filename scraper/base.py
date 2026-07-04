from __future__ import annotations

from typing import Protocol

from scraper.models import ProductResult


class ProviderAdapter(Protocol):
    def fetch(self, url: str) -> ProductResult:
        """Return normalized product data for one direct product URL."""
