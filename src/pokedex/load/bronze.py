import hashlib
import json
from collections.abc import Iterable
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Engine


def calculate_payload_hash(payload: Any) -> str:
    serialized_payload = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(serialized_payload.encode("utf-8")).hexdigest()


class BronzeLoader:
    def __init__(
        self,
        engine: Engine,
        batch_size: int = 500,
    ) -> None:
        self.engine = engine
        self.batch_size = batch_size
        self.buffer: list[dict[str, Any]] = []
        self.run_id: int | None = None
        self.source: str | None = None
        self.persisted_records = 0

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

        self.run_id = run_id
        self.source = source

        return self.run_id

    def add_record(self, record: dict[str, Any]) -> None:
        if self.run_id is None:
            raise RuntimeError("É necessário iniciar uma execução antes de adicionar registros.")

        self.buffer.append(record)

        if len(self.buffer) >= self.batch_size:
            self.flush()

    def flush(self) -> None:
        if not self.buffer:
            return

        if self.run_id is None or self.source is None:
            raise RuntimeError("É necessário iniciar uma execução antes de inserir registros.")

        query = text("""
            INSERT INTO bronze.api_responses (
                ingestion_run_id,
                source,
                resource,
                resource_id,
                response_kind,
                request_url,
                http_status,
                payload,
                payload_hash,
                error_message
            )
            VALUES (
                :ingestion_run_id,
                :source,
                :resource,
                :resource_id,
                :response_kind,
                :request_url,
                :http_status,
                CAST(:payload AS JSONB),
                :payload_hash,
                :error_message
            )
        """)

        rows = []

        for record in self.buffer:
            payload = record["payload"]

            rows.append(
                {
                    "ingestion_run_id": self.run_id,
                    "source": self.source,
                    "resource": record["resource"],
                    "resource_id": record["resource_id"],
                    "response_kind": record["response_kind"],
                    "request_url": record["request_url"],
                    "http_status": record.get("http_status"),
                    "payload": json.dumps(
                        payload,
                        ensure_ascii=False,
                    ),
                    "payload_hash": calculate_payload_hash(payload),
                    "error_message": record.get("error_message"),
                }
            )

        batch_count = len(rows)

        update_query = text("""
            UPDATE bronze.ingestion_runs
            SET
                total_requests = total_requests + :count,
                successful_requests = successful_requests + :count
            WHERE id = :run_id
        """)

        with self.engine.begin() as connection:
            connection.execute(query, rows)

            connection.execute(
                update_query,
                {
                    "count": batch_count,
                    "run_id": self.run_id,
                },
            )

        self.persisted_records += batch_count
        self.buffer.clear()

    def finish_run(
        self,
        status: str,
        error_message: str | None = None,
    ) -> None:
        if self.run_id is None:
            raise RuntimeError("Não existe uma execução ativa para finalizar.")

        allowed_statuses = {"success", "partial", "failed"}

        if status not in allowed_statuses:
            raise ValueError(f"Status inválido para finalização: {status}")

        query = text("""
            UPDATE bronze.ingestion_runs
            SET
                status = :status,
                finished_at = NOW(),
                error_message = :error_message
            WHERE id = :run_id
        """)

        with self.engine.begin() as connection:
            result = connection.execute(
                query,
                {
                    "status": status,
                    "error_message": error_message,
                    "run_id": self.run_id,
                },
            )

            if result.rowcount != 1:
                raise RuntimeError(f"Execução não encontrada: {self.run_id}")

    def run(
        self,
        records: Iterable[dict[str, Any]],
        source: str = "pokeapi",
    ) -> None:
        self.start_run(source)

        try:
            for record in records:
                self.add_record(record)

            self.flush()

        except Exception as error:
            error_message = f"{type(error).__name__}: {error}"

            try:
                self.flush()
            except Exception as flush_error:
                error_message += f" | Erro ao persistir o buffer restante: {flush_error}"

            status = "partial" if self.persisted_records > 0 else "failed"

            self.finish_run(
                status=status,
                error_message=error_message,
            )

            raise

        else:
            self.finish_run(status="success")
