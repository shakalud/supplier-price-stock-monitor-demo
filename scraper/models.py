from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class ProductResult:
    url: str
    stock_status: str = "unknown"
    price: str = ""
    currency: str = ""
    checked_at: str = ""
    error: str = ""

    def as_dict(self) -> dict[str, str]:
        return asdict(self)
