from sqlalchemy import text
from app.db.database import engine
from app.security.sql_validator import SQLValidator

def execute_query(sql: str) -> dict:
    """
    Mandatory Tool 2: execute_query()
    Validates and executes SQL query against database safely.
    Returns:
        {
            "success": bool,
            "sql": str,
            "columns": list[str],
            "rows": list[dict],
            "row_count": int,
            "error": str | None
        }
    """
    is_safe, sanitized_sql, error_msg = SQLValidator.validate_and_sanitize(sql)
    if not is_safe:
        return {
            "success": False,
            "sql": sql,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": f"Security Blocked: {error_msg}"
        }

    try:
        with engine.connect() as conn:
            result = conn.execute(text(sanitized_sql))
            columns = list(result.keys())
            rows_raw = result.fetchall()
            
            rows = [dict(zip(columns, row)) for row in rows_raw]

            return {
                "success": True,
                "sql": sanitized_sql,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "error": None
            }

    except Exception as exc:
        return {
            "success": False,
            "sql": sanitized_sql,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": f"Database Execution Error: {str(exc)}"
        }
