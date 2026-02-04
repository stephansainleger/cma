"""SQLite database management for the CMA simulator"""

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import tempfile


@dataclass
class SequenceData:
    """Data from a simulation sequence"""

    sequence_id: int
    cf_balance: float
    bcm_balance: float
    ratio_r: float
    loading_count: int
    transaction_count: int
    commissioned_reconversion_count: int
    non_commissioned_reconversion_count: int
    correction_rates: list[float] = field(default_factory=list)

    @property
    def avg_correction_rate(self) -> float:
        """Average correction rate C"""
        if not self.correction_rates:
            return 0.0
        return sum(self.correction_rates) / len(self.correction_rates)

    @property
    def total_reconversions(self) -> int:
        """Total number of reconversions"""
        return (
            self.commissioned_reconversion_count
            + self.non_commissioned_reconversion_count
        )

    def to_dict(self) -> dict:
        """Converts to dictionary"""
        return {
            "sequence_id": self.sequence_id,
            "cf_balance": self.cf_balance,
            "bcm_balance": self.bcm_balance,
            "ratio_r": self.ratio_r,
            "loading_count": self.loading_count,
            "transaction_count": self.transaction_count,
            "commissioned_reconversion_count": self.commissioned_reconversion_count,
            "non_commissioned_reconversion_count": self.non_commissioned_reconversion_count,
            "avg_correction_rate": self.avg_correction_rate,
            "correction_rates": self.correction_rates,
        }


class SimulationDatabase:
    """SQLite database manager for a simulation"""

    def __init__(self, db_path: Optional[str] = None):
        """
        Initializes the database.

        Args:
            db_path: Path to the database file.
                    If None, uses a temporary file.
        """
        if db_path is None:
            # Create a temporary file
            self._temp_file = tempfile.NamedTemporaryFile(
                suffix=".db", delete=False, prefix="cma_simulation_"
            )
            self.db_path = self._temp_file.name
            self._temp_file.close()
        else:
            self.db_path = db_path
            self._temp_file = None

        self._connection: Optional[sqlite3.Connection] = None
        self._init_database()

    def _init_database(self) -> None:
        """Initializes the database schema"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sequence_data (
                sequence_id INTEGER PRIMARY KEY,
                cf_balance REAL NOT NULL,
                bcm_balance REAL NOT NULL,
                ratio_r REAL NOT NULL,
                loading_count INTEGER NOT NULL,
                transaction_count INTEGER NOT NULL,
                commissioned_reconversion_count INTEGER NOT NULL,
                non_commissioned_reconversion_count INTEGER NOT NULL,
                correction_rates TEXT NOT NULL
            )
        """)

        conn.commit()

    def _get_connection(self) -> sqlite3.Connection:
        """Gets or creates a database connection"""
        if self._connection is None:
            self._connection = sqlite3.connect(self.db_path)
            self._connection.row_factory = sqlite3.Row
        return self._connection

    def clear(self) -> None:
        """Clears all simulation data"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sequence_data")
        conn.commit()

    def insert_sequence(self, data: SequenceData) -> None:
        """Inserts sequence data"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO sequence_data (
                sequence_id, cf_balance, bcm_balance, ratio_r,
                loading_count, transaction_count,
                commissioned_reconversion_count, non_commissioned_reconversion_count,
                correction_rates
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                data.sequence_id,
                data.cf_balance,
                data.bcm_balance,
                data.ratio_r,
                data.loading_count,
                data.transaction_count,
                data.commissioned_reconversion_count,
                data.non_commissioned_reconversion_count,
                json.dumps(data.correction_rates),
            ),
        )

        conn.commit()

    def get_sequence(self, sequence_id: int) -> Optional[SequenceData]:
        """Retrieves data for a specific sequence"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM sequence_data WHERE sequence_id = ?", (sequence_id,)
        )

        row = cursor.fetchone()
        if row is None:
            return None

        return self._row_to_sequence_data(row)

    def get_all_sequences(self) -> list[SequenceData]:
        """Retrieves all sequences"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM sequence_data ORDER BY sequence_id")

        return [self._row_to_sequence_data(row) for row in cursor.fetchall()]

    def get_sequence_count(self) -> int:
        """Returns the number of recorded sequences"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM sequence_data")
        return cursor.fetchone()[0]

    def _row_to_sequence_data(self, row: sqlite3.Row) -> SequenceData:
        """Converts a SQLite row to SequenceData"""
        return SequenceData(
            sequence_id=row["sequence_id"],
            cf_balance=row["cf_balance"],
            bcm_balance=row["bcm_balance"],
            ratio_r=row["ratio_r"],
            loading_count=row["loading_count"],
            transaction_count=row["transaction_count"],
            commissioned_reconversion_count=row["commissioned_reconversion_count"],
            non_commissioned_reconversion_count=row[
                "non_commissioned_reconversion_count"
            ],
            correction_rates=json.loads(row["correction_rates"]),
        )

    def get_totals(self) -> dict:
        """Computes totals across all sequences"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                SUM(loading_count) as total_loadings,
                SUM(transaction_count) as total_transactions,
                SUM(commissioned_reconversion_count) as total_commissioned_reconversions,
                SUM(non_commissioned_reconversion_count) as total_non_commissioned_reconversions
            FROM sequence_data
        """)

        row = cursor.fetchone()

        return {
            "total_loadings": row["total_loadings"] or 0,
            "total_transactions": row["total_transactions"] or 0,
            "total_commissioned_reconversions": row["total_commissioned_reconversions"]
            or 0,
            "total_non_commissioned_reconversions": row[
                "total_non_commissioned_reconversions"
            ]
            or 0,
            "total_reconversions": (row["total_commissioned_reconversions"] or 0)
            + (row["total_non_commissioned_reconversions"] or 0),
        }

    def get_final_state(self) -> Optional[dict]:
        """Retrieves the final state (last sequence)"""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cf_balance, bcm_balance, ratio_r
            FROM sequence_data
            ORDER BY sequence_id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()
        if row is None:
            return None

        return {
            "cf_balance": row["cf_balance"],
            "bcm_balance": row["bcm_balance"],
            "ratio_r": row["ratio_r"],
        }

    def close(self) -> None:
        """Closes the database connection"""
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def cleanup(self) -> None:
        """Closes the connection and deletes the temporary file if applicable"""
        self.close()

        if self._temp_file is not None:
            try:
                Path(self.db_path).unlink(missing_ok=True)
            except Exception:
                pass  # Ignore deletion errors

    def __enter__(self) -> "SimulationDatabase":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.cleanup()
