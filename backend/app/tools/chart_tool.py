from typing import Any, Optional

def generate_chart(
    data: list[dict[str, Any]],
    chart_type: str = "bar",
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
    title: str = "Data Visualization",
    group_col: Optional[str] = None
) -> dict:
    """
    Mandatory Tool 3: generate_chart()
    Prepares a structured Plotly JSON spec for Bar, Line, Pie, and Scatter charts.
    """
    if not data or len(data) == 0:
        return {
            "success": False,
            "error": "No data provided to generate chart."
        }

    keys = list(data[0].keys())

    # Infer columns if not provided
    if not x_col and len(keys) > 0:
        x_col = keys[0]
    if not y_col and len(keys) > 1:
        y_col = keys[1]
    elif not y_col:
        y_col = x_col

    chart_type_lower = chart_type.lower()
    x_vals = [row.get(x_col) for row in data]
    y_vals = [row.get(y_col) for row in data]

    plotly_traces = []

    if chart_type_lower == "pie":
        plotly_traces.append({
            "type": "pie",
            "labels": x_vals,
            "values": y_vals,
            "hoverinfo": "label+percent+value",
            "textinfo": "label+percent",
            "marker": {
                "colors": ["#6366f1", "#a855f7", "#ec4899", "#3b82f6", "#10b981", "#f59e0b", "#ef4444"]
            }
        })
    elif chart_type_lower == "line":
        plotly_traces.append({
            "type": "scatter",
            "mode": "lines+markers",
            "x": x_vals,
            "y": y_vals,
            "name": y_col,
            "line": {"color": "#6366f1", "width": 3},
            "marker": {"size": 8, "color": "#4f46e5"}
        })
    elif chart_type_lower == "scatter":
        plotly_traces.append({
            "type": "scatter",
            "mode": "markers",
            "x": x_vals,
            "y": y_vals,
            "name": f"{x_col} vs {y_col}",
            "marker": {"size": 10, "color": "#ec4899", "opacity": 0.8}
        })
    else: # Default: bar chart
        plotly_traces.append({
            "type": "bar",
            "x": x_vals,
            "y": y_vals,
            "name": y_col,
            "marker": {
                "color": "#6366f1",
                "cornerradius": 4
            }
        })

    layout = {
        "title": {"text": title, "font": {"family": "Inter, sans-serif", "size": 18, "color": "#1e293b"}},
        "paper_bgcolor": "transparent",
        "plot_bgcolor": "transparent",
        "margin": {"l": 50, "r": 30, "t": 60, "b": 50},
        "xaxis": {
            "title": {"text": x_col},
            "gridcolor": "#f1f5f9",
            "zeroline": False
        },
        "yaxis": {
            "title": {"text": y_col},
            "gridcolor": "#f1f5f9",
            "zeroline": False
        },
        "autosize": True
    }

    return {
        "success": True,
        "chart_type": chart_type_lower,
        "x_col": x_col,
        "y_col": y_col,
        "title": title,
        "plotly_spec": {
            "data": plotly_traces,
            "layout": layout
        }
    }
