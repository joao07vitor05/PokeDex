from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    postgres_db: str
    postgres_user: str
    postgres_password: str
    postgres_port: int = 5437


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_engine() -> Engine:
    settings = get_settings()

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.postgres_user,
        password=settings.postgres_password,
        host="localhost",
        port=settings.postgres_port,
        database=settings.postgres_db,
    )

    return create_engine(
        database_url,
        pool_pre_ping=True,
    )


POKEAPI_BASE_URL = "https://pokeapi.co/api/v2"

POKEAPI_RESOURCES = {
    # Berries
    "berry": {"endpoint": "berry", "enabled": True},
    "berry-firmness": {"endpoint": "berry-firmness", "enabled": True},
    "berry-flavor": {"endpoint": "berry-flavor", "enabled": True},
    # Contests
    "contest-type": {"endpoint": "contest-type", "enabled": True},
    "contest-effect": {"endpoint": "contest-effect", "enabled": True},
    "super-contest-effect": {"endpoint": "super-contest-effect", "enabled": True},
    # Encounters
    "encounter-method": {"endpoint": "encounter-method", "enabled": True},
    "encounter-condition": {"endpoint": "encounter-condition", "enabled": True},
    "encounter-condition-value": {"endpoint": "encounter-condition-value", "enabled": True},
    # Evolution
    "evolution-chain": {"endpoint": "evolution-chain", "enabled": True},
    "evolution-trigger": {"endpoint": "evolution-trigger", "enabled": True},
    "evolution-variable": {"endpoint": "evolution-variable", "enabled": True},
    # Games
    "generation": {"endpoint": "generation", "enabled": True},
    "pokedex": {"endpoint": "pokedex", "enabled": True},
    "version": {"endpoint": "version", "enabled": True},
    "version-group": {"endpoint": "version-group", "enabled": True},
    # Items
    "item": {"endpoint": "item", "enabled": True},
    "item-attribute": {"endpoint": "item-attribute", "enabled": True},
    "item-category": {"endpoint": "item-category", "enabled": True},
    "item-fling-effect": {"endpoint": "item-fling-effect", "enabled": True},
    "item-pocket": {"endpoint": "item-pocket", "enabled": True},
    "currency": {"endpoint": "currency", "enabled": True},
    # Locations
    "location": {"endpoint": "location", "enabled": True},
    "location-area": {"endpoint": "location-area", "enabled": True},
    "pal-park-area": {"endpoint": "pal-park-area", "enabled": True},
    "region": {"endpoint": "region", "enabled": True},
    # Machines
    "machine": {"endpoint": "machine", "enabled": True},
    # Moves
    "move": {"endpoint": "move", "enabled": True},
    "move-ailment": {"endpoint": "move-ailment", "enabled": True},
    "move-battle-style": {"endpoint": "move-battle-style", "enabled": True},
    "move-category": {"endpoint": "move-category", "enabled": True},
    "move-damage-class": {"endpoint": "move-damage-class", "enabled": True},
    "move-learn-method": {"endpoint": "move-learn-method", "enabled": True},
    "move-target": {"endpoint": "move-target", "enabled": True},
    # Pokemon
    "ability": {"endpoint": "ability", "enabled": True},
    "characteristic": {"endpoint": "characteristic", "enabled": True},
    "egg-group": {"endpoint": "egg-group", "enabled": True},
    "gender": {"endpoint": "gender", "enabled": True},
    "growth-rate": {"endpoint": "growth-rate", "enabled": True},
    "nature": {"endpoint": "nature", "enabled": True},
    "pokeathlon-stat": {"endpoint": "pokeathlon-stat", "enabled": True},
    "pokemon": {"endpoint": "pokemon", "enabled": True},
    "pokemon-color": {"endpoint": "pokemon-color", "enabled": True},
    "pokemon-form": {"endpoint": "pokemon-form", "enabled": True},
    "pokemon-habitat": {"endpoint": "pokemon-habitat", "enabled": True},
    "pokemon-shape": {"endpoint": "pokemon-shape", "enabled": True},
    "pokemon-species": {"endpoint": "pokemon-species", "enabled": True},
    "stat": {"endpoint": "stat", "enabled": True},
    "type": {"endpoint": "type", "enabled": True},
    # Utility
    "language": {"endpoint": "language", "enabled": True},
}
