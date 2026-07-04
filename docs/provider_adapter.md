# Creating a provider adapter

Implement the `ProviderAdapter` protocol from `scraper/base.py` and return a normalized `ProductResult`.

The included `SampleProviderAdapter` is deliberately offline. It generates deterministic demo values from example URLs and never contacts a supplier website or API.

For an authorized production integration:

1. Use the supplier's documented API, approved export, or permitted product feed.
2. Add timeouts and bounded retries to network calls.
3. Convert provider fields into `stock_status`, `price`, `currency`, and `error`.
4. Keep failures isolated so one product cannot stop the complete job.
5. Store credentials in environment variables or mounted secret files, never in Git.

No supplier-specific endpoint or anti-bot implementation is included in this portfolio repository.
