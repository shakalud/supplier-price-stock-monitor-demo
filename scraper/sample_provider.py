from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from urllib.parse import urlparse

from scraper.models import ProductResult


class SampleProviderAdapter:
    """Offline adapter used only to demonstrate orchestration and output formats."""

    def fetch(self, url: str) -> ProductResult:
        checked_at = datetime.now(timezone.utc).isoformat()
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return ProductResult(url=url, checked_at=checked_at, error="Invalid product URL")

        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()
        cents = 1000 + int(digest[:6], 16) % 49000
        available = int(digest[6:8], 16) % 4 != 0
        return ProductResult(
            url=url,
            stock_status="in_stock" if available else "out_of_stock",
            price=f"{cents / 100:.2f}",
            currency="USD",
            checked_at=checked_at,
        )
