"""
Ingestão do ufcstats.com
"""

import logging

from mma_analysis import config
from mma_analysis.ingestion.http_client import RateLimitedClient
from mma_analysis.ingestion.raw_store import RawStore

logger = logging.getLogger(__name__)

SOURCE_NAME = "ufcstats"

CATEGORY_EVENTS_INDEX = "events_index"
CATEGORY_EVENT = "events"
CATEGORY_FIGHT = "fights"
CATEGORY_FIGHTER = "fighters"

EVENTS_INDEX_KEY = "completed_all"


def events_index_url() -> str:
    return f"{config.UFCSTATS_BASE_URL}/statistics/events/completed?page=all"


def event_url(event_id: str) -> str:
    return f"{config.UFCSTATS_BASE_URL}/event-details/{event_id}"


def fight_url(fight_id: str) -> str:
    return f"{config.UFCSTATS_BASE_URL}/fight-details/{fight_id}"


def fighter_url(fighter_id: str) -> str:
    return f"{config.UFCSTATS_BASE_URL}/fighter-details/{fighter_id}"


def fetch_events_index(
    client: RateLimitedClient,
    store: RawStore,
    *,
    force: bool = False,
) -> str:
    """Coleta o índice de todos os eventos concluídos.

    Args:
        client: cliente HTTP já configurado.
        store: destino da camada raw.
        force: se True, refaz a requisição mesmo que a página já exista em disco.

    Returns:
        O HTML da página (do disco ou da rede).
    """
    if not force and store.exists(CATEGORY_EVENTS_INDEX, EVENTS_INDEX_KEY):
        logger.info("Índice de eventos já coletado; usando cache local.")
        return store.load(CATEGORY_EVENTS_INDEX, EVENTS_INDEX_KEY)

    url = events_index_url()
    logger.info("Coletando índice de eventos: %s", url)
    html = client.get(url)
    store.save(CATEGORY_EVENTS_INDEX, EVENTS_INDEX_KEY, html, source_url=url)
    logger.info("Índice de eventos salvo (%d bytes).", len(html))
    return html
