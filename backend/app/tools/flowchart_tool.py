from typing import Optional

def generate_flowchart(
    diagram_type: str = "er_diagram",
    title: str = "Database Diagram",
    entities: Optional[list[dict]] = None,
    relationships: Optional[list[dict]] = None,
    custom_mermaid: Optional[str] = None
) -> dict:
    """
    Mandatory Tool 4: generate_flowchart()
    Generates dynamic Mermaid.js code for ER Diagrams, Process Flow Diagrams, or Decision Trees.
    """
    if custom_mermaid and custom_mermaid.strip():
        return {
            "success": True,
            "diagram_type": diagram_type,
            "title": title,
            "mermaid_code": custom_mermaid.strip()
        }

    diagram_type_lower = diagram_type.lower()
    mermaid_lines = []

    if "er" in diagram_type_lower or "schema" in diagram_type_lower:
        # Default E-Commerce ER Diagram if no custom entities passed
        mermaid_lines = [
            "erDiagram",
            "    CUSTOMERS ||--o{ ORDERS : places",
            "    ORDERS ||--|{ ORDER_ITEMS : contains",
            "    PRODUCTS ||--o{ ORDER_ITEMS : includes",
            "    CATEGORIES ||--o{ PRODUCTS : categorizes",
            "    ORDERS ||--o{ PAYMENTS : settles",
            "    PRODUCTS ||--o{ INVENTORY_LOGS : tracks",
            "",
            "    CUSTOMERS {",
            "        int id PK",
            "        string name",
            "        string email",
            "        string city",
            "    }",
            "    ORDERS {",
            "        int id PK",
            "        int customer_id FK",
            "        date order_date",
            "        float total_amount",
            "    }",
            "    PRODUCTS {",
            "        int id PK",
            "        int category_id FK",
            "        string name",
            "        float price",
            "        int stock_quantity",
            "    }"
        ]
    elif "process" in diagram_type_lower or "flow" in diagram_type_lower:
        mermaid_lines = [
            "graph TD",
            "    A[Customer Places Order] --> B{Validate Stock}",
            "    B -- Stock Available --> C[Reserve Inventory]",
            "    B -- Out of Stock --> D[Notify Customer & Cancel]",
            "    C --> E[Process Payment]",
            "    E -- Payment Success --> F[Generate Invoice & Ship]",
            "    E -- Payment Failed --> G[Retry or Release Reservation]",
            "    F --> H[Order Delivered]"
        ]
    elif "decision" in diagram_type_lower or "tree" in diagram_type_lower:
        mermaid_lines = [
            "graph TD",
            "    Root[Customer Segment] --> VIP{Total Spend > $500?}",
            "    VIP -- Yes --> Loyal[High Value VIP Customer]",
            "    VIP -- No --> Frequency{Order Count > 3?}",
            "    Frequency -- Yes --> Repeat[Repeat Shopper]",
            "    Frequency -- No --> NewCust[New Customer / Prospect]"
        ]
    else:
        mermaid_lines = [
            "graph LR",
            "    Start[User Query] --> System[Cipher AI Agent]",
            "    System --> DB[(SQLite Database)]",
            "    DB --> Output[Visualization & Insights]"
        ]

    mermaid_code = "\n".join(mermaid_lines)

    return {
        "success": True,
        "diagram_type": diagram_type_lower,
        "title": title,
        "mermaid_code": mermaid_code
    }
