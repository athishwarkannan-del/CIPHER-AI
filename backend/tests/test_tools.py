import pytest
from app.tools import get_schema, execute_query, generate_chart, generate_flowchart, explain_data

def test_get_schema_tool():
    schema = get_schema()
    assert "tables" in schema
    table_names = [t["table_name"] for t in schema["tables"]]
    assert "customers" in table_names
    assert "products" in table_names
    assert "orders" in table_names

def test_execute_query_tool():
    sql = "SELECT name, price FROM products LIMIT 5;"
    result = execute_query(sql)
    assert result["success"] is True
    assert len(result["rows"]) > 0
    assert "name" in result["columns"]

def test_generate_chart_tool():
    data = [
        {"product_name": "Headphones", "total_revenue": 1200.0},
        {"product_name": "Monitor", "total_revenue": 800.0}
    ]
    chart = generate_chart(data, chart_type="bar", x_col="product_name", y_col="total_revenue")
    assert chart["success"] is True
    assert chart["plotly_spec"]["data"][0]["type"] == "bar"

def test_generate_flowchart_tool():
    er_res = generate_flowchart(diagram_type="er_diagram")
    assert er_res["success"] is True
    assert "erDiagram" in er_res["mermaid_code"]

def test_explain_data_tool():
    rows = [{"name": "Laptop", "revenue": 5000.0}]
    explanation = explain_data("top products", ["name", "revenue"], rows)
    assert "Laptop" in explanation
    assert "5,000.00" in explanation
