import time
from typing import Any

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from pokedex.config import POKEAPI_BASE_URL


def is_retryable_error(exception: BaseException) -> bool:
    if isinstance(exception, (httpx.TimeoutException, httpx.NetworkError)):
        return True

    if isinstance(exception, httpx.HTTPStatusError):
        status_code = exception.response.status_code
        return status_code == 429 or status_code >= 500

    return False


class PokeAPIClient:
    def __init__(
        self,
        timeout: float = 30.0,
        request_interval: float = 0.5,
    ) -> None:
        self.request_interval = request_interval

        self.client = httpx.Client(
            base_url=f"{POKEAPI_BASE_URL}/",
            timeout=timeout,
            headers={"User-Agent": "PokeDax/1.0"},
        )

    @retry(
        retry=retry_if_exception(is_retryable_error),
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def _get_response(
        self,
        endpoint: str,
        params: dict[str, int] | None = None,
    ) -> httpx.Response:
        time.sleep(self.request_interval)

        response = self.client.get(endpoint, params=params)
        response.raise_for_status()

        return response

    def get_json(
        self,
        endpoint: str,
        params: dict[str, int] | None = None,
    ) -> Any:
        response = self._get_response(endpoint, params)
        return response.json()

    def close(self) -> None:
        self.client.close()

    def __enter__(self) -> "PokeAPIClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
