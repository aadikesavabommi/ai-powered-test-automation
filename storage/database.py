import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config.settings import DATABASE_PATH


@contextmanager
def get_connection(db_path: Path = DATABASE_PATH):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database(db_path: Path = DATABASE_PATH):
    with get_connection(db_path) as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS test_runs (
                run_id TEXT PRIMARY KEY,
                requirement_id TEXT NOT NULL,
                requirement_title TEXT NOT NULL,
                ai_mode TEXT NOT NULL,
                executed_at TEXT NOT NULL,
                total_tests INTEGER NOT NULL,
                passed INTEGER NOT NULL,
                failed INTEGER NOT NULL,
                errors INTEGER NOT NULL,
                pass_rate REAL NOT NULL,
                average_response_time_ms REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                test_id TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK(status IN ('passed', 'failed', 'error')),
                response_time_ms REAL NOT NULL,
                result_json TEXT NOT NULL,
                FOREIGN KEY (run_id)
                    REFERENCES test_runs(run_id)
                    ON DELETE CASCADE,
                UNIQUE (run_id, test_id)
            );

            CREATE INDEX IF NOT EXISTS idx_results_run_id
            ON test_results(run_id);
        """)