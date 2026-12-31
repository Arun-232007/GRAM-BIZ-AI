"""
Lightweight SQLite persistence layer for Gram-Biz AI.

Uses Python's built-in sqlite3 module so no extra database dependencies
are required for local development or single-node deployments.
"""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Any, Optional
import uuid

from app import config


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _resolve_db_path(db_path: Optional[Path] = None) -> Path:
    return Path(db_path) if db_path is not None else Path(config.DB_PATH)


@contextmanager
def get_connection(db_path: Optional[Path] = None):
    path = _resolve_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[Path] = None) -> None:
    """Create tables and indexes if they do not already exist."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                location TEXT NOT NULL,
                business_category TEXT NOT NULL,
                margin_capital REAL NOT NULL,
                overall_score REAL NOT NULL,
                decision TEXT NOT NULL,
                request_json TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_assessments_created_at
            ON assessments (created_at DESC)
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS monthly_plans (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                location TEXT NOT NULL,
                business_category TEXT NOT NULL,
                starting_capital REAL NOT NULL,
                monthly_revenue REAL NOT NULL,
                monthly_expenses REAL NOT NULL,
                total_profit REAL NOT NULL,
                plan_json TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_monthly_plans_created_at
            ON monthly_plans (created_at DESC)
            """
        )


def check_db_health(db_path: Optional[Path] = None) -> dict[str, Any]:
    """Verify database connectivity and return basic row counts."""
    with get_connection(db_path) as conn:
        assessments_count = conn.execute(
            "SELECT COUNT(*) FROM assessments"
        ).fetchone()[0]
        plans_count = conn.execute(
            "SELECT COUNT(*) FROM monthly_plans"
        ).fetchone()[0]
    return {
        "status": "ok",
        "path": str(_resolve_db_path(db_path).name),
        "assessments_count": assessments_count,
        "monthly_plans_count": plans_count,
    }


def save_assessment(
    request_payload: dict[str, Any],
    result_payload: dict[str, Any],
    db_path: Optional[Path] = None,
) -> tuple[str, str]:
    """Persist an assessment and return (id, created_at)."""
    assessment_id = str(uuid.uuid4())
    created_at = _utc_now_iso()
    feasibility = result_payload.get("feasibility", {})

    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO assessments (
                id, created_at, location, business_category,
                margin_capital, overall_score, decision,
                request_json, result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                assessment_id,
                created_at,
                str(result_payload.get("location", "")),
                str(result_payload.get("business_category", "")),
                float(request_payload.get("margin_capital", 0)),
                float(feasibility.get("overall_score", 0)),
                str(feasibility.get("decision", "UNKNOWN")),
                json.dumps(request_payload),
                json.dumps({**result_payload, "id": assessment_id, "created_at": created_at}),
            ),
        )
    return assessment_id, created_at


def list_assessments(
    limit: int = 20,
    offset: int = 0,
    business_category: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> list[dict[str, Any]]:
    """Return recent saved assessment summaries with optional pagination/filtering."""
    safe_limit = max(1, min(limit, 100))
    safe_offset = max(0, offset)
    with get_connection(db_path) as conn:
        if business_category:
            rows = conn.execute(
                """
                SELECT id, created_at, location, business_category,
                       margin_capital, overall_score, decision
                FROM assessments
                WHERE LOWER(business_category) = LOWER(?)
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """,
                (business_category.strip(), safe_limit, safe_offset),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, created_at, location, business_category,
                       margin_capital, overall_score, decision
                FROM assessments
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """,
                (safe_limit, safe_offset),
            ).fetchall()
    return [dict(row) for row in rows]


def get_assessment_stats(db_path: Optional[Path] = None) -> dict[str, Any]:
    """Compute aggregate assessment metrics directly in SQL."""
    with get_connection(db_path) as conn:
        summary_row = conn.execute(
            """
            SELECT COUNT(*) AS total_assessments,
                   COALESCE(AVG(overall_score), 0) AS average_score,
                   COALESCE(SUM(margin_capital), 0) AS total_margin_capital
            FROM assessments
            """
        ).fetchone()
        decision_rows = conn.execute(
            """
            SELECT decision, COUNT(*) AS count
            FROM assessments
            GROUP BY decision
            ORDER BY count DESC
            """
        ).fetchall()
        category_rows = conn.execute(
            """
            SELECT business_category, COUNT(*) AS count
            FROM assessments
            GROUP BY business_category
            ORDER BY count DESC
            """
        ).fetchall()
        plans_count = conn.execute(
            "SELECT COUNT(*) FROM monthly_plans"
        ).fetchone()[0]

    return {
        "total_assessments": int(summary_row["total_assessments"]),
        "total_monthly_plans": int(plans_count),
        "average_score": round(float(summary_row["average_score"]), 2),
        "total_margin_capital": round(float(summary_row["total_margin_capital"]), 2),
        "by_decision": {row["decision"]: int(row["count"]) for row in decision_rows},
        "by_category": {row["business_category"]: int(row["count"]) for row in category_rows},
    }


def get_assessment(assessment_id: str, db_path: Optional[Path] = None) -> Optional[dict[str, Any]]:
    """Fetch a single saved assessment result by ID."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT result_json FROM assessments WHERE id = ?",
            (assessment_id,),
        ).fetchone()
    if not row:
        return None
    return json.loads(row["result_json"])


def delete_assessment(assessment_id: str, db_path: Optional[Path] = None) -> bool:
    """Delete an assessment by ID. Returns True if a row was removed."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM assessments WHERE id = ?",
            (assessment_id,),
        )
    return cursor.rowcount > 0


def save_monthly_plan(
    request_payload: dict[str, Any],
    response_payload: dict[str, Any],
    db_path: Optional[Path] = None,
) -> tuple[str, str]:
    """Persist a generated 12-month startup guidance plan."""
    plan_id = str(uuid.uuid4())
    created_at = _utc_now_iso()

    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO monthly_plans (
                id, created_at, location, business_category,
                starting_capital, monthly_revenue, monthly_expenses,
                total_profit, plan_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                plan_id,
                created_at,
                str(request_payload.get("location", "")),
                str(request_payload.get("business_category", "")),
                float(request_payload.get("starting_capital", 0)),
                float(request_payload.get("monthly_revenue", 0)),
                float(request_payload.get("monthly_expenses", 0)),
                float(response_payload.get("total_profit", 0)),
                json.dumps(response_payload),
            ),
        )
    return plan_id, created_at
