import json
import re
import logging
from typing import Any, Optional
from app.config import settings
from app.tools import get_schema, execute_query, generate_chart, generate_flowchart, explain_data

logger = logging.getLogger(__name__)

# Mandatory tool definitions for Mistral API tool calling
MISTRAL_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_schema",
            "description": "Discover database tables, columns, primary keys, foreign keys, and relationships.",
            "parameters": {
                "type": "object",
                "properties": {
                    "include_samples": {"type": "boolean", "description": "Whether to include sample table rows."}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_query",
            "description": "Executes a safe SELECT SQL query against the SQLite database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "The SELECT SQL query string to execute."}
                },
                "required": ["sql"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_chart",
            "description": "Generate dynamic data visualization spec (bar, line, pie, scatter).",
            "parameters": {
                "type": "object",
                "properties": {
                    "chart_type": {"type": "string", "enum": ["bar", "line", "pie", "scatter"], "description": "Type of chart."},
                    "x_col": {"type": "string", "description": "Column name for X axis or category labels."},
                    "y_col": {"type": "string", "description": "Column name for Y axis or values."},
                    "title": {"type": "string", "description": "Title of the chart."}
                },
                "required": ["chart_type", "x_col", "y_col"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_flowchart",
            "description": "Generate dynamic Mermaid.js diagram (ER Diagram, Process Flow, or Decision Tree).",
            "parameters": {
                "type": "object",
                "properties": {
                    "diagram_type": {"type": "string", "enum": ["er_diagram", "process_flow", "decision_tree"], "description": "Type of diagram."},
                    "title": {"type": "string", "description": "Title of the diagram."}
                },
                "required": ["diagram_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "explain_data",
            "description": "Analyze query results and produce natural language insights.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query_description": {"type": "string", "description": "Description of query intent."}
                },
                "required": ["query_description"]
            }
        }
    }
]

# System prompt for SQL generation
SQL_GENERATION_SYSTEM_PROMPT = """You are an expert SQL query generator for a SQLite e-commerce database.
Your ONLY job is to translate natural language questions into valid SQLite SELECT queries.

{schema}

CRITICAL RULES:
1. ONLY generate SELECT queries. Never use INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, or any mutation.
2. Use proper JOINs based on foreign key relationships shown above.
3. Use aggregation functions (SUM, COUNT, AVG, MIN, MAX) where the question asks for totals, counts, or averages.
4. Add ORDER BY for ranked/sorted results (DESC for "top", "highest", "most"; ASC for "lowest", "least").
5. Include LIMIT for top-N queries (default LIMIT 10 if the user asks for "top" without a number).
6. Use strftime('%Y-%m', column) for monthly grouping in SQLite.
7. Use strftime('%Y', column) for yearly grouping in SQLite.
8. Filter out cancelled orders with WHERE status != 'Cancelled' when calculating revenue or sales metrics.
9. When computing revenue from order_items, use SUM(quantity * unit_price) or SUM(total_price).
10. Return ONLY the raw SQL query text. No markdown, no explanation, no code fences, no prefixes.
11. The query must be a single statement (no semicolons separating multiple queries).
12. If the user references previous results (e.g., "their", "these", "those products"), use the conversation history to understand what they are referring to and write a self-contained SQL query for it.
"""


class MistralAgent:
    """
    Mistral LLM Tool Calling Orchestrator for Cipher AI.
    Provides actual Mistral API integration for NL→SQL translation and tool execution.
    """

    def __init__(self):
        self.api_key = settings.MISTRAL_API_KEY
        self.model = settings.MISTRAL_MODEL
        self.client = None

        if self.api_key and self.api_key not in ("mock_or_your_api_key_here", "your_mistral_api_key_here", ""):
            try:
                try:
                    from mistralai import Mistral
                    self.client = Mistral(api_key=self.api_key)
                except ImportError:
                    from mistralai.client import MistralClient
                    self.client = MistralClient(api_key=self.api_key)
                logger.info("Mistral client initialized successfully.")
            except Exception as e:
                logger.warning(f"Could not initialize Mistral client: {e}. Falling back to rule-based SQL engine.")

    @property
    def is_available(self) -> bool:
        """Check if the Mistral API client is properly initialized and ready."""
        return self.client is not None

    def generate_sql_from_nl(
        self,
        question: str,
        schema_summary: str,
        chat_history: Optional[list[dict[str, str]]] = None
    ) -> Optional[str]:
        """
        Uses the Mistral API to translate a natural language question into a SQLite SELECT query.
        Sends schema context and conversation history for anaphora/follow-up resolution.

        Returns:
            The generated SQL string, or None if Mistral is unavailable or the call fails.
        """
        if not self.is_available:
            logger.info("Mistral client not available; returning None to trigger fallback.")
            return None

        # Build the system prompt with schema context
        system_prompt = SQL_GENERATION_SYSTEM_PROMPT.format(schema=schema_summary)

        messages = [{"role": "system", "content": system_prompt}]

        # Inject recent conversation history for context memory / anaphora resolution
        if chat_history:
            # Include the last 6 turns to keep context window manageable
            recent_history = chat_history[-6:]
            for msg in recent_history:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role in ("user", "assistant") and content.strip():
                    messages.append({"role": role, "content": content})

        # Add the current user question
        messages.append({"role": "user", "content": question})

        try:
            # Call Mistral Chat API
            response = self.client.chat.complete(
                model=self.model,
                messages=messages,
                temperature=0.1,  # Low temperature for deterministic SQL output
                max_tokens=500
            )

            raw_sql = response.choices[0].message.content.strip()
            logger.info(f"Mistral raw response: {raw_sql[:200]}")

            # Clean up: strip markdown code fences if present
            cleaned_sql = self._clean_sql_response(raw_sql)

            if not cleaned_sql:
                logger.warning("Mistral returned empty SQL after cleaning.")
                return None

            return cleaned_sql

        except Exception as e:
            logger.error(f"Mistral API call failed: {e}")
            return None

    def _clean_sql_response(self, raw: str) -> str:
        """
        Strips markdown code fences, backticks, and prefixes from the Mistral response
        to extract the raw SQL statement.
        """
        text = raw.strip()

        # Remove ```sql ... ``` or ``` ... ``` code fences
        if text.startswith("```"):
            lines = text.split("\n")
            # Remove first line (```sql or ```)
            lines = lines[1:]
            # Remove last line if it's ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines).strip()

        # Remove leading "sql" or "SQL" prefix (some models prepend this)
        if text.upper().startswith("SQL"):
            text = text[3:].strip()
            if text.startswith(":"):
                text = text[1:].strip()

        # Remove trailing semicolons
        text = text.rstrip(";").strip()

        # Basic sanity check: must start with SELECT or WITH
        text_upper = text.upper().lstrip()
        if not (text_upper.startswith("SELECT") or text_upper.startswith("WITH")):
            logger.warning(f"Mistral response does not look like a SELECT query: {text[:100]}")
            return ""

        return text

    def run_tool(self, tool_name: str, args: dict[str, Any], query_context: Optional[dict] = None) -> Any:
        """Executes one of the 5 mandatory backend tools."""
        if tool_name == "get_schema":
            return get_schema(include_samples=args.get("include_samples", False))
        elif tool_name == "execute_query":
            return execute_query(args.get("sql", ""))
        elif tool_name == "generate_chart":
            data = query_context.get("rows", []) if query_context else []
            return generate_chart(
                data=data,
                chart_type=args.get("chart_type", "bar"),
                x_col=args.get("x_col"),
                y_col=args.get("y_col"),
                title=args.get("title", "Data Visualization")
            )
        elif tool_name == "generate_flowchart":
            return generate_flowchart(
                diagram_type=args.get("diagram_type", "er_diagram"),
                title=args.get("title", "Database Flowchart")
            )
        elif tool_name == "explain_data":
            rows = query_context.get("rows", []) if query_context else []
            cols = query_context.get("columns", []) if query_context else []
            return explain_data(
                query_description=args.get("query_description", ""),
                columns=cols,
                rows=rows
            )
        else:
            return {"error": f"Unknown tool: {tool_name}"}
