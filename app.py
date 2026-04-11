import dash
from dash import dcc, html, Input, Output
import plotly.express as px
from analysis import connect_db, extract_data, compute_kpis

app = dash.Dash(__name__)

# Load data once
engine = connect_db()
data = extract_data(engine)
kpis = compute_kpis(data)

monthly = kpis["Monthly Revenue"]
weekly = kpis["Weekly Orders"]
city = kpis["Revenue by City"]

app.layout = html.Div([
    html.H1("📊 Amman Digital Market Dashboard"),

    dcc.Dropdown(
        id="city-filter",
        options=[{"label": c, "value": c} for c in city["city"]],
        value=None,
        placeholder="Select City"
    ),

    dcc.Graph(id="monthly-chart"),
    dcc.Graph(id="weekly-chart"),
    dcc.Graph(id="city-chart")
])

@app.callback(
    Output("monthly-chart", "figure"),
    Output("weekly-chart", "figure"),
    Output("city-chart", "figure"),
    Input("city-filter", "value")
)
def update_charts(selected_city):
    fig1 = px.line(monthly, x="order_date", y="revenue", title="Monthly Revenue")
    fig2 = px.line(weekly, x="order_date", y="order_id", title="Weekly Orders")

    if selected_city:
        filtered = city[city["city"] == selected_city]
    else:
        filtered = city

    fig3 = px.bar(filtered, x="city", y="revenue", title="Revenue by City")

    return fig1, fig2, fig3

if __name__ == "__main__":
    app.run(debug=True)