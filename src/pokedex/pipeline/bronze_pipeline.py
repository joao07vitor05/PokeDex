from itertools import islice

from pokedex.config import get_engine
from pokedex.extract.pokeapi_client import PokeAPIClient
from pokedex.extract.pokeapi_extractor import PokeAPIExtractor
from pokedex.load.bronze import BronzeLoader


def run_bronze_pipeline() -> None:
    engine = get_engine()

    with PokeAPIClient() as client:
        extractor = PokeAPIExtractor(
            client=client,
            limit=2,
        )

        loader = BronzeLoader(
            engine=engine,
            batch_size=2,
        )

        records = islice(
            extractor.extract_resource("pokemon"),
            3,
        )

        loader.run(
            records=records,
            source="pokeapi",
        )

        print("Pipeline Bronze finalizada.")
        print(f"Run ID: {loader.run_id}")
        print(f"Registros persistidos: {loader.persisted_records}")


if __name__ == "__main__":
    run_bronze_pipeline()
