import os
import pandas as pd
import plotly.express as px
from analysis import connect_db, extract_data, compute_kpis

def create_dashboard():
    # 1. Load data
    engine = connect_db()
    data = extract_data(engine)
    kpis = compute_kpis(data)

    # 2. Create figures

    # Monthly Revenue
    fig1 = px.line(
        kpis["Monthly Revenue"],
        x="order_date",
        y="revenue",
        title="📈 Monthly Revenue Trend"
    )

    # Weekly Orders
    fig2 = px.line(
        kpis["Weekly Orders"],
        x="order_date",
        y="order_id",
        title="📊 Weekly Orders"
    )

    # Revenue by City
    fig3 = px.bar(
        kpis["Revenue by City"],
        x="city",
        y="revenue",
        title="🏙️ Revenue by City"
    )

    # Top Category
    top_cat = kpis["Top Product Category"].reset_index()
    fig4 = px.bar(
        top_cat,
        x="category",
        y="quantity",
        title="🏆 Top Product Category"
    )

    # AOV
    aov = kpis["Average Order Value"]
    fig5 = px.bar(
        x=["AOV"],
        y=[aov],
        title="💰 Average Order Value"
    )

    # 3. Save as HTML dashboard
    os.makedirs("output", exist_ok=True)

    with open("output/dashboard.html", "w") as f:
        f.write(fig1.to_html(full_html=False, include_plotlyjs="cdn"))
        f.write(fig2.to_html(full_html=False, include_plotlyjs=False))
        f.write(fig3.to_html(full_html=False, include_plotlyjs=False))
        f.write(fig4.to_html(full_html=False, include_plotlyjs=False))
        f.write(fig5.to_html(full_html=False, include_plotlyjs=False))

    print("✅ Dashboard saved to output/dashboard.html")

    

if __name__ == "__main__":
    create_dashboard()