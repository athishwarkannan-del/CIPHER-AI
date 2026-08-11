from typing import Any

def explain_data(
    query_description: str,
    columns: list[str],
    rows: list[dict[str, Any]],
    user_question: str = ""
) -> str:
    """
    Mandatory Tool 5: explain_data()
    Analyzes returned database results and provides natural-language insights.
    Guarantees strict factual accuracy grounded ONLY in query results.
    """
    if not rows:
        return "No records were found matching the criteria in the database."

    total_records = len(rows)

    # Compute numeric summary if available
    numeric_cols = []
    if rows:
        first_row = rows[0]
        for col in columns:
            val = first_row.get(col)
            if isinstance(val, (int, float)) and not col.endswith("_id") and col != "id":
                numeric_cols.append(col)

    insights = []
    insights.append(f"Retrieved **{total_records} record(s)** from the database.")

    if numeric_cols:
        target_num_col = numeric_cols[0]
        # Find top performer
        try:
            sorted_rows = sorted(rows, key=lambda r: float(r.get(target_num_col, 0) or 0), reverse=True)
            top_row = sorted_rows[0]
            
            # Find name/label column
            label_col = columns[0]
            for c in columns:
                if any(kw in c.lower() for kw in ["name", "title", "method", "status", "city", "category"]):
                    label_col = c
                    break

            top_name = top_row.get(label_col, "Top Item")
            top_val = top_row.get(target_num_col, 0)

            if isinstance(top_val, float):
                formatted_val = f"${top_val:,.2f}" if "price" in target_num_col or "revenue" in target_num_col or "amount" in target_num_col or "total" in target_num_col else f"{top_val:,.2f}"
            else:
                formatted_val = f"{top_val:,}"

            total_sum = sum(float(r.get(target_num_col, 0) or 0) for r in rows)
            pct_share = (float(top_val) / total_sum * 100) if total_sum > 0 else 0

            insights.append(
                f"**{top_name}** generated the highest value for `{target_num_col}` at **{formatted_val}**, "
                f"accounting for **{pct_share:.1f}%** of the total {target_num_col} across these records."
            )
        except Exception:
            pass

    return "\n".join(insights)
