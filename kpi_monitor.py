import json
import pandas as pd
import plotly.graph_objects as go
from analysis import connect_db, extract_data, compute_kpis

def load_config():
    with open("config.json", "r") as f:
        return json.load(f)

def evaluate_kpi(value, target):
    if value >= target:
        return "🟢 Green"
    elif value >= target * 0.7:
        return "🟡 Yellow"
    else:
        return "🔴 Red"

def extract_scalar(kpi_value):
    if isinstance(kpi_value, pd.DataFrame):
        return kpi_value.select_dtypes(include="number").sum().sum()
    elif isinstance(kpi_value, pd.Series):
        return kpi_value.sum()
    else:
        return float(kpi_value)

def create_gauge(name, value, target):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": name},
        gauge={
            "axis": {"range": [0, target * 1.5]},
            "bar": {"color": "darkblue"},
            "steps": [
                {"range": [0, target * 0.7], "color": "red"},
                {"range": [target * 0.7, target], "color": "yellow"},
                {"range": [target, target * 1.5], "color": "green"},
            ],
        }
    ))
    return fig

def main():
    config = load_config()

    engine = connect_db()
    data = extract_data(engine)
    kpis = compute_kpis(data)

    results = {}

    html_parts = []

    for kpi_name, kpi_value in kpis.items():
        value = extract_scalar(kpi_value)
        target = config[kpi_name]["target"]

        status = evaluate_kpi(value, target)

        results[kpi_name] = {
            "value": value,
            "target": target,
            "status": status
        }

        print(f"{kpi_name}: {value:.2f} vs {target} → {status}")

        fig = create_gauge(kpi_name, value, target)
        html_parts.append(fig.to_html(full_html=False, include_plotlyjs="cdn"))

    with open("output/kpi_monitor.html", "w") as f:
        for part in html_parts:
            f.write(part)

    print("✅ KPI monitor saved to output/kpi_monitor.html")

if __name__ == "__main__":
    main()