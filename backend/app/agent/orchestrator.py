import json
import re
import logging
from typing import Any, Optional
from app.agent.mistral_client import MistralAgent
from app.tools import get_schema, get_schema_summary_string, execute_query, generate_chart, generate_flowchart, explain_data

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """
    Main Orchestrator for Cipher AI.
    Executes the complete workflow:
    Understand -> Discover Schema -> Generate SQL (Mistral AI) -> Validate -> Execute -> Visualize -> Explain

    SQL Generation Strategy:
      1. Primary: Mistral API NL→SQL translation with schema context and conversation history.
      2. Fallback: Rule-based keyword matching for common query patterns (used when Mistral is unavailable).
    """

    def __init__(self):
        self.agent_client = MistralAgent()

    def process_message(
        self,
        user_message: str,
        chat_history: Optional[list[dict[str, str]]] = None
    ) -> dict[str, Any]:
        """
        Processes user natural language input and returns a structured response object.
        """
        question_lower = user_message.lower().strip()
        executed_tools = []
        
        # Step 1: Discover Schema if required or for SQL generation
        schema_info = get_schema()
        executed_tools.append({"tool": "get_schema", "status": "success"})
        schema_summary = get_schema_summary_string()

        # Check special question intents
        # A. ER Diagram request
        if "er diagram" in question_lower or "entity relationship" in question_lower or "database diagram" in question_lower:
            flowchart_res = generate_flowchart(diagram_type="er_diagram", title="SQLite E-Commerce Database ER Diagram")
            executed_tools.append({"tool": "generate_flowchart", "status": "success"})
            return {
                "answer": "Here is the Entity-Relationship (ER) diagram for your e-commerce database, showing all key tables and relationships.",
                "sql": None,
                "sql_explanation": None,
                "data": None,
                "chart": None,
                "diagram": flowchart_res,
                "insights": [
                    "Tables included: `customers`, `categories`, `products`, `orders`, `order_items`, `payments`, `inventory_logs`.",
                    "Primary Foreign Keys: `orders.customer_id`, `order_items.order_id`, `order_items.product_id`, `products.category_id`."
                ],
                "tool_calls": executed_tools
            }

        # B. Process Flow diagram request
        if "process flow" in question_lower or "order flow" in question_lower or "workflow" in question_lower:
            flowchart_res = generate_flowchart(diagram_type="process_flow", title="E-Commerce Order Fulfillment Process Flow")
            executed_tools.append({"tool": "generate_flowchart", "status": "success"})
            return {
                "answer": "Here is the process flow diagram illustrating how orders move through your e-commerce system from placement to delivery.",
                "sql": None,
                "sql_explanation": None,
                "data": None,
                "chart": None,
                "diagram": flowchart_res,
                "insights": [
                    "Stages: Customer Order -> Stock Validation -> Inventory Reservation -> Payment Processing -> Shipping -> Delivery.",
                    "Exception handlers included for out-of-stock items and payment failures."
                ],
                "tool_calls": executed_tools
            }

        # Step 2: Natural Language -> SQL Generation (Mistral AI with fallback)
        sql = self._generate_sql(user_message, schema_summary, chat_history)

        # Step 3: Security Validation & Query Execution
        query_result = execute_query(sql)
        executed_tools.append({"tool": "execute_query", "status": "success" if query_result["success"] else "error"})

        if not query_result["success"]:
            # If Mistral-generated SQL fails, attempt fallback with rule-based engine
            if self.agent_client.is_available:
                logger.info("Mistral-generated SQL failed execution. Attempting rule-based fallback.")
                fallback_sql = self._fallback_sql(user_message, chat_history)
                if fallback_sql != sql:
                    query_result = execute_query(fallback_sql)
                    if query_result["success"]:
                        sql = fallback_sql
                        executed_tools.append({"tool": "execute_query", "status": "success", "note": "fallback"})

        if not query_result["success"]:
            return {
                "answer": f"I encountered an issue executing the query safely: {query_result['error']}",
                "sql": sql,
                "sql_explanation": "Security or syntax error prevented query execution.",
                "data": None,
                "chart": None,
                "diagram": None,
                "insights": [f"Error: {query_result['error']}"],
                "tool_calls": executed_tools
            }

        rows = query_result["rows"]
        columns = query_result["columns"]

        # Step 4: Intelligent Visualization Selection
        chart_spec = None
        if rows and len(rows) > 0 and len(columns) >= 2:
            chart_type = self._determine_chart_type(user_message, columns, rows)
            
            # Select x_col and y_col
            x_col = columns[0]
            y_col = columns[1]
            for col in columns:
                if any(kw in col.lower() for kw in ["revenue", "total", "amount", "count", "sum", "quantity", "price"]):
                    y_col = col
                    break
            
            chart_res = generate_chart(
                data=rows[:20],
                chart_type=chart_type,
                x_col=x_col,
                y_col=y_col,
                title=f"{user_message.strip().title()}"
            )
            if chart_res.get("success"):
                chart_spec = chart_res
                executed_tools.append({"tool": "generate_chart", "status": "success"})

        # Step 5: Natural Language Data Explanation
        explanation_text = explain_data(
            query_description=user_message,
            columns=columns,
            rows=rows,
            user_question=user_message
        )
        executed_tools.append({"tool": "explain_data", "status": "success"})

        sql_explanation = f"This SQL query selects columns `{', '.join(columns)}` from the database, applying grouping, aggregation, and sorting to answer: '{user_message}'."

        answer_markdown = f"Here are the query results for **\"{user_message}\"**:\n\n{explanation_text}"

        return {
            "answer": answer_markdown,
            "sql": query_result["sql"],
            "sql_explanation": sql_explanation,
            "data": {
                "columns": columns,
                "rows": rows,
                "row_count": query_result["row_count"]
            },
            "chart": chart_spec,
            "diagram": None,
            "insights": [
                f"Total records retrieved: {query_result['row_count']}",
                f"Query executed safely under read-only security mode."
            ],
            "tool_calls": executed_tools
        }

    def _generate_sql(
        self,
        question: str,
        schema_summary: str,
        chat_history: Optional[list[dict[str, str]]] = None
    ) -> str:
        """
        Translates natural language question into standard SQLite SELECT query.

        Strategy:
          1. Try Mistral API for intelligent NL→SQL translation (with chat history for context memory).
          2. Fall back to rule-based keyword matching if Mistral is unavailable or fails.
        """
        # --- Primary: Mistral AI NL→SQL ---
        if self.agent_client.is_available:
            logger.info("Attempting Mistral API for SQL generation...")
            mistral_sql = self.agent_client.generate_sql_from_nl(
                question=question,
                schema_summary=schema_summary,
                chat_history=chat_history
            )
            if mistral_sql:
                logger.info(f"Mistral generated SQL: {mistral_sql[:200]}")
                return mistral_sql
            logger.warning("Mistral returned no SQL; falling back to rule-based engine.")

        # --- Fallback: Rule-based keyword matching ---
        return self._fallback_sql(question, chat_history)

    def _fallback_sql(
        self,
        question: str,
        chat_history: Optional[list[dict[str, str]]] = None
    ) -> str:
        """
        Rule-based keyword matching SQL generator.
        Used as fallback when Mistral API is unavailable or returns invalid SQL.
        Also handles basic anaphora resolution via chat history context.
        """
        q = question.lower().strip()

        # --- Context Memory: Basic anaphora resolution ---
        # If user says "their", "them", "these", "those", resolve from last assistant SQL context
        if chat_history and any(w in q for w in ["their", "them", "these", "those", "its", "that"]):
            resolved_context = self._resolve_anaphora(q, chat_history)
            if resolved_context:
                q = resolved_context

        if "top" in q and "product" in q:
            limit_num = 5
            limit_match = re.search(r'\b(\d+)\b', q)
            if limit_match:
                limit_num = int(limit_match.group(1))

            return (
                "SELECT p.name AS product_name, c.name AS category_name, "
                "SUM(oi.quantity * oi.unit_price) AS total_revenue, "
                "SUM(oi.quantity) AS total_units_sold "
                "FROM products p "
                "JOIN categories c ON p.category_id = c.id "
                "JOIN order_items oi ON p.id = oi.product_id "
                "JOIN orders o ON oi.order_id = o.id "
                "WHERE o.status != 'Cancelled' "
                "GROUP BY p.id, p.name, c.name "
                f"ORDER BY total_revenue DESC LIMIT {limit_num};"
            )

        if "monthly" in q or "month" in q or "trend" in q:
            return (
                "SELECT strftime('%Y-%m', o.order_date) AS month, "
                "COUNT(DISTINCT o.id) AS total_orders, "
                "ROUND(SUM(o.total_amount), 2) AS monthly_revenue "
                "FROM orders o "
                "WHERE o.status != 'Cancelled' "
                "GROUP BY month "
                "ORDER BY month ASC LIMIT 12;"
            )

        if "customer" in q and ("spent" in q or "top" in q or "highest" in q or "most" in q):
            return (
                "SELECT c.name AS customer_name, c.city, c.state, "
                "COUNT(o.id) AS total_orders, "
                "ROUND(SUM(o.total_amount), 2) AS total_spent "
                "FROM customers c "
                "JOIN orders o ON c.id = o.customer_id "
                "WHERE o.status != 'Cancelled' "
                "GROUP BY c.id, c.name "
                "ORDER BY total_spent DESC LIMIT 5;"
            )

        if "category" in q or "categories" in q:
            return (
                "SELECT c.name AS category_name, "
                "COUNT(DISTINCT p.id) AS total_products, "
                "ROUND(SUM(oi.total_price), 2) AS category_revenue "
                "FROM categories c "
                "LEFT JOIN products p ON c.id = p.category_id "
                "LEFT JOIN order_items oi ON p.id = oi.product_id "
                "GROUP BY c.id, c.name "
                "ORDER BY category_revenue DESC;"
            )

        if "payment" in q or "payment method" in q:
            return (
                "SELECT payment_method, "
                "COUNT(id) AS transaction_count, "
                "ROUND(SUM(amount), 2) AS total_processed "
                "FROM payments "
                "WHERE payment_status = 'Completed' "
                "GROUP BY payment_method "
                "ORDER BY total_processed DESC;"
            )

        if "inventory" in q or "stock" in q:
            return (
                "SELECT p.name AS product_name, c.name AS category, "
                "p.stock_quantity, p.price "
                "FROM products p "
                "JOIN categories c ON p.category_id = c.id "
                "ORDER BY p.stock_quantity ASC LIMIT 10;"
            )

        if "order" in q and ("recent" in q or "latest" in q or "last" in q):
            return (
                "SELECT o.id AS order_id, c.name AS customer_name, "
                "o.order_date, o.status, o.total_amount "
                "FROM orders o "
                "JOIN customers c ON o.customer_id = c.id "
                "ORDER BY o.order_date DESC LIMIT 10;"
            )

        if "revenue" in q or "sales" in q or "total" in q:
            return (
                "SELECT c.name AS category_name, "
                "ROUND(SUM(oi.total_price), 2) AS total_revenue, "
                "COUNT(DISTINCT oi.order_id) AS total_orders "
                "FROM categories c "
                "JOIN products p ON c.id = p.category_id "
                "JOIN order_items oi ON p.id = oi.product_id "
                "JOIN orders o ON oi.order_id = o.id "
                "WHERE o.status != 'Cancelled' "
                "GROUP BY c.id, c.name "
                "ORDER BY total_revenue DESC;"
            )

        # Generic default query fallback
        return (
            "SELECT p.name AS product_name, p.price, p.stock_quantity, c.name AS category "
            "FROM products p JOIN categories c ON p.category_id = c.id "
            "ORDER BY p.price DESC LIMIT 5;"
        )

    def _resolve_anaphora(self, question: str, chat_history: list[dict[str, str]]) -> Optional[str]:
        """
        Resolves anaphoric references (their, them, these, those) by extracting
        the subject from the most recent assistant response containing SQL context.

        For example:
          Turn 1: "Show me top 5 products by revenue"
          Turn 2: "Show their monthly trend" -> resolves to "monthly trend" (triggers monthly query)
        """
        # Walk backwards through history to find the last user question context
        last_user_subject = None
        for msg in reversed(chat_history):
            if msg.get("role") == "user":
                prev_q = msg.get("content", "").lower()
                # Extract subject keywords from the previous user question
                if "product" in prev_q:
                    last_user_subject = "product"
                elif "customer" in prev_q:
                    last_user_subject = "customer"
                elif "order" in prev_q:
                    last_user_subject = "order"
                elif "category" in prev_q or "categories" in prev_q:
                    last_user_subject = "category"
                elif "payment" in prev_q:
                    last_user_subject = "payment"
                elif "inventory" in prev_q or "stock" in prev_q:
                    last_user_subject = "inventory"
                if last_user_subject:
                    break

        if not last_user_subject:
            return None

        # Replace anaphoric references with the resolved subject
        resolved = question
        for pronoun in ["their", "them", "these", "those", "its", "that"]:
            resolved = resolved.replace(pronoun, last_user_subject)

        logger.info(f"Anaphora resolved: '{question}' -> '{resolved}'")
        return resolved

    def _determine_chart_type(self, question: str, columns: list[str], rows: list[dict]) -> str:
        """Intelligently determines the appropriate Plotly chart type."""
        q = question.lower()
        
        if any(kw in q for kw in ["trend", "monthly", "over time", "date", "year"]):
            return "line"
        if any(kw in q for kw in ["share", "percentage", "proportion", "breakdown", "distribution", "pie"]):
            return "pie"
        if any(kw in q for kw in ["correlation", "vs", "versus", "scatter"]):
            return "scatter"
        
        # Check column types
        first_col = columns[0].lower()
        if "month" in first_col or "date" in first_col:
            return "line"
            
        return "bar"
