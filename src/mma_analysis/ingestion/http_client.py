"""
Cliente HTTP com rate limiting e retry
"""

import logging
import time

import httpx

from mma_analysis import config

logger = logging.getLogger(__name__)


class FetchError(Exception):
    """Falha ao obter um recurso após esgotar as tentativas."""


class RateLimitedClient:
    """Cliente HTTP que respeita um intervalo mínimo entre requisições.

    Mantém uma conexão persistente (keep-alive) e o instante da última
    requisição — por isso é uma classe e não uma função: há estado e há
    um recurso com ciclo de vida a ser fechado.

    Uso:
        with RateLimitedClient() as client:
            html = client.get("http://exemplo.com")
    """

    def __init__(
        self,
        delay_seconds: float = config.REQUEST_DELAY_SECONDS,
        timeout_seconds: float = config.REQUEST_TIMEOUT_SECONDS,
        max_retries: int = config.MAX_RETRIES,
        user_agent: str = config.USER_AGENT,
    ) -> None:
        self._delay = delay_seconds
        self._max_retries = max_retries
        self._last_request_at: float | None = None
        self._client = httpx.Client(
            timeout=timeout_seconds,
            headers={"User-Agent": user_agent},
            follow_redirects=True,
        )

    def __enter__(self) -> "RateLimitedClient":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._client.close()

    def _wait_for_rate_limit(self) -> None:
        """Bloqueia até que o intervalo mínimo desde a última requisição passe."""
        if self._last_request_at is None:
            return
        elapsed = time.monotonic() - self._last_request_at
        remaining = self._delay - elapsed
        if remaining > 0:
            time.sleep(remaining)

    def get(self, url: str) -> str:
        """Busca uma URL e devolve o corpo como texto.

        Faz retry com backoff exponencial em erros de rede e respostas 5xx.
        Não faz retry em 4xx: o problema é a requisição, repetir não ajuda.

        Raises:
            FetchError: se todas as tentativas falharem.
        """
        last_error: Exception | None = None

        for attempt in range(1, self._max_retries + 1):
            self._wait_for_rate_limit()
            self._last_request_at = time.monotonic()

            try:
                response = self._client.get(url)
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                if status < 500:
                    raise FetchError(f"{status} ao buscar {url}") from exc
                last_error = exc
                logger.warning("HTTP %s em %s (tentativa %d)", status, url, attempt)
            except httpx.RequestError as exc:
                last_error = exc
                logger.warning("Erro de rede em %s (tentativa %d): %s", url, attempt, exc)
            else:
                logger.debug("OK %s (%d bytes)", url, len(response.text))
                return response.text

            if attempt < self._max_retries:
                backoff = config.BACKOFF_FACTOR ** (attempt - 1)
                logger.info("Aguardando %.1fs antes de nova tentativa", backoff)
                time.sleep(backoff)

        raise FetchError(
            f"Falha ao buscar {url} após {self._max_retries} tentativas"
        ) from last_error
