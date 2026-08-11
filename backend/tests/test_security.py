import pytest
from app.security import SQLValidator

def test_valid_select_query():
    sql = "SELECT name, price FROM products WHERE price > 50"
    is_safe, sanitized_sql, error = SQLValidator.validate_and_sanitize(sql)
    assert is_safe is True
    assert "LIMIT 100" in sanitized_sql
    assert error == ""

def test_blocked_delete_query():
    sql = "DELETE FROM customers WHERE id = 1"
    is_safe, sanitized_sql, error = SQLValidator.validate_and_sanitize(sql)
    assert is_safe is False
    assert "DELETE" in error

def test_blocked_drop_query():
    sql = "DROP TABLE orders;"
    is_safe, sanitized_sql, error = SQLValidator.validate_and_sanitize(sql)
    assert is_safe is False
    assert "DROP" in error

def test_blocked_multi_statement():
    sql = "SELECT * FROM products; SELECT * FROM customers;"
    is_safe, sanitized_sql, error = SQLValidator.validate_and_sanitize(sql)
    assert is_safe is False
    assert "Multi-statement" in error
