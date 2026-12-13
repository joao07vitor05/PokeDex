from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Engine


class BronzeLoader:
    def __init__(
        self,
        engine: Engine,
        batch_size: int = 500,
    ) -> None:
        self.engine = engine
        self.batch_size = batch_size
        self.buffer: list[dict[str, Any]] = []

    def start_run(self, source: str = "pokeapi") -> int:
        query = text("""
            INSERT INTO bronze.ingestion_runs (source, status)
            VALUES (:source, 'running')
            RETURNING id
        """)

        with self.engine.begin() as connection:
            result = connection.execute(
                query,
                {"source": source},
            )

            run_id = result.scalar_one()

        return run_id

    
    def add_record(self, record: dict[str, Any]) -> None:
        self.buffer.append(record)

        if len(self.buffer) >= self.batch_size:
            self.flush()

