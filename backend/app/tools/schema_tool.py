from sqlalchemy import inspect
from app.db.database import engine

def get_schema(include_samples: bool = False) -> dict:
    """
    Mandatory Tool 1: get_schema()
    Discovers database structure: tables, columns, types, PKs, FKs, relationships.
    """
    inspector = inspect(engine)
    schema_info = {
        "database_type": "SQLite",
        "tables": []
    }

    table_names = inspector.get_table_names()

    for table_name in table_names:
        columns = []
        for col in inspector.get_columns(table_name):
            columns.append({
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col.get("nullable", True),
                "primary_key": bool(col.get("primary_key", 0))
            })

        pks = inspector.get_pk_constraint(table_name).get("constrained_columns", [])
        fks = []
        for fk in inspector.get_foreign_keys(table_name):
            fks.append({
                "constrained_columns": fk.get("constrained_columns", []),
                "referred_table": fk.get("referred_table"),
                "referred_columns": fk.get("referred_columns", [])
            })

        table_data = {
            "table_name": table_name,
            "primary_keys": pks,
            "foreign_keys": fks,
            "columns": columns
        }

        schema_info["tables"].append(table_data)

    return schema_info

def get_schema_summary_string() -> str:
    """
    Formats the DB schema into a concise text prompt for Mistral LLM context.
    """
    schema = get_schema()
    lines = ["Database Schema Summary:"]
    for t in schema["tables"]:
        col_strs = []
        for c in t["columns"]:
            pk_str = " (PK)" if c["primary_key"] else ""
            col_strs.append(f"{c['name']}:{c['type']}{pk_str}")
        
        fk_strs = []
        for fk in t["foreign_keys"]:
            fk_strs.append(f"{', '.join(fk['constrained_columns'])} -> {fk['referred_table']}({', '.join(fk['referred_columns'])})")
        
        fk_summary = f" | FKs: {'; '.join(fk_strs)}" if fk_strs else ""
        lines.append(f"- Table: {t['table_name']} ({', '.join(col_strs)}){fk_summary}")
    
    return "\n".join(lines)
