"""
Entrypoint de ingestão do ufcstats.
"""

import logging

from mma_analysis.ingestion.http_client import RateLimitedClient
from mma_analysis.ingestion.raw_store import RawStore
from mma_analysis.ingestion.ufcstats import SOURCE_NAME, fetch_events_index


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )

    store = RawStore(source=SOURCE_NAME)
    with RateLimitedClient() as client:
        html = fetch_events_index(client, store)

    print(f"Índice coletado: {len(html):,} bytes")


if __name__ == "__main__":
    main()
