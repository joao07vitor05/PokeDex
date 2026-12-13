from collections.abc import Iterator
from typing import Any
from urllib.parse import urlencode, urljoin

from pokedex.config import POKEAPI_BASE_URL, POKEAPI_RESOURCES
from pokedex.extract.pokeapi_client import PokeAPIClient


class PokeAPIExtractor:
    def __init__(
        self,
        client: PokeAPIClient,
        limit: int = 100,
    ) -> None:
        self.client = client
        self.limit = limit

    def _build_request_url(
        self,
        endpoint: str,
        params: dict[str, int] | None = None,
    ) -> str:
        url = urljoin(f"{POKEAPI_BASE_URL}/", endpoint)

        if params:
            url = f"{url}?{urlencode(params)}"

        return url

    def extract_resource(
        self,
        resource_name: str,
    ) -> Iterator[dict[str, Any]]:
        if resource_name not in POKEAPI_RESOURCES:
            raise ValueError(f"Recurso não cadastrado: {resource_name}")

        resource_config = POKEAPI_RESOURCES[resource_name]

        if not resource_config["enabled"]:
            return

        endpoint = resource_config["endpoint"]
        params = {"limit": self.limit, "offset": 0}

        while endpoint:
            request_url = self._build_request_url(endpoint, params)

            page = self.client.get_json(endpoint, params=params)

            yield {
                "resource": resource_name,
                "resource_id": None,
                "response_kind": "list",
                "request_url": request_url,
                "payload": page,
            }

            for item in page["results"]:
                detail_url = item["url"]
                detail = self.client.get_json(detail_url)

                resource_id = detail.get("id")

                if resource_id is None:
                    resource_id = detail_url.rstrip("/").rsplit("/", 1)[-1]

                yield {
                    "resource": resource_name,
                    "resource_id": str(resource_id),
                    "response_kind": "detail",
                    "request_url": detail_url,
                    "payload": detail,
                }

            endpoint = page["next"]
            params = None

    def extract_pokemon_encounters(self) -> Iterator[dict[str, Any]]:
        endpoint = "pokemon"
        params = {"limit": self.limit, "offset": 0}

        while endpoint:
            page = self.client.get_json(endpoint, params=params)

            for pokemon in page["results"]:
                pokemon_id = pokemon["url"].rstrip("/").rsplit("/", 1)[-1]

                encounters_endpoint = f"pokemon/{pokemon_id}/encounters"

                request_url = self._build_request_url(encounters_endpoint)

                encounters = self.client.get_json(encounters_endpoint)

                yield {
                    "resource": "pokemon-encounters",
                    "resource_id": pokemon_id,
                    "response_kind": "detail",
                    "request_url": request_url,
                    "payload": encounters,
                }

            endpoint = page["next"]
            params = None

    def extract_all(self) -> Iterator[dict[str, Any]]:
        for resource_name, resource_config in POKEAPI_RESOURCES.items():
            if resource_config["enabled"]:
                yield from self.extract_resource(resource_name)

        yield from self.extract_pokemon_encounters()
