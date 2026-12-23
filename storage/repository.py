from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from config.settings import DATABASE_PATH
from core.metrics import calculate_metrics
from models.requirement import Requirement
from models.test_result import TestResult
from storage.database import get_connection, initialize_database


class TestRepository:

    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path
        initialize_database(self.db_path)

    def save_run(
        self,
        requirement: Requirement,
        results: list[TestResult],
        ai_mode: str,
    ) -> str:

        if not results:
            raise ValueError("Cannot save an empty execution run")

        if any(
            r.requirement_id != requirement.requirement_id
            for r in results
        ):
            raise ValueError("Result requirement ID does not match")

        if ai_mode not in {"mock", "live"}:
            raise ValueError("Invalid AI mode")

        run_id = str(uuid4())
        executed_at = datetime.now(timezone.utc).isoformat()
        metrics = calculate_metrics(results)

        with get_connection(self.db_path) as connection:

            connection.execute("""
                INSERT INTO test_runs (
                    run_id,
                    requirement_id,
                    requirement_title,
                    ai_mode,
                    executed_at,
                    total_tests,
                    passed,
                    failed,
                    errors,
                    pass_rate,
                    average_response_time_ms
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                requirement.requirement_id,
                requirement.title,
                ai_mode,
                executed_at,
                metrics["total_tests"],
                metrics["passed"],
                metrics["failed"],
                metrics["errors"],
                metrics["pass_rate"],
                metrics["average_response_time_ms"],
            ))

            connection.executemany("""
                INSERT INTO test_results (
                    run_id,
                    test_id,
                    status,
                    response_time_ms,
                    result_json
                )
                VALUES (?, ?, ?, ?, ?)
            """, [
                (
                    run_id,
                    result.test_id,
                    result.status,
                    result.response_time_ms,
                    result.model_dump_json(),
                )
                for result in results
            ])

        return run_id

    def get_runs(self) -> list[dict]:
        with get_connection(self.db_path) as connection:
            rows = connection.execute("""
                SELECT *
                FROM test_runs
                ORDER BY executed_at DESC
            """).fetchall()

        return [dict(row) for row in rows]

    def get_run(self, run_id: str) -> dict | None:
        with get_connection(self.db_path) as connection:
            row = connection.execute("""
                SELECT *
                FROM test_runs
                WHERE run_id = ?
            """, (run_id,)).fetchone()

        return dict(row) if row else None

    def get_results(self, run_id: str) -> list[TestResult]:
        with get_connection(self.db_path) as connection:
            rows = connection.execute("""
                SELECT result_json
                FROM test_results
                WHERE run_id = ?
                ORDER BY id
            """, (run_id,)).fetchall()

        return [
            TestResult.model_validate_json(row["result_json"])
            for row in rows
        ]