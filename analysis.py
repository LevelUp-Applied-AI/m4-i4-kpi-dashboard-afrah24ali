"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine

# ------------------------ 1️⃣ Connect to Database ------------------------
def connect_db():
    db_url = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/amman_market"
    )
    engine = create_engine(db_url)
    return engine

# ------------------------ 2️⃣ Extract Tables ------------------------
def extract_data(engine):
    tables = ["customers", "products", "orders", "order_items"]
    data_dict = {}
    for table in tables:
        df = pd.read_sql(f"SELECT * FROM {table}", engine)

        # Clean data
        if table == "orders":
            df = df[df["status"] != "cancelled"]  # استخدام "status" كما في schema
        if table == "order_items":
            df = df[df["quantity"] <= 100]        # remove suspicious quantities

        data_dict[table] = df
    return data_dict

# ------------------------ 3️⃣ Compute KPIs ------------------------
def compute_kpis(data_dict):
    customers = data_dict["customers"]
    products = data_dict["products"]
    orders = data_dict["orders"]
    order_items = data_dict["order_items"]

    # Merge tables
    df = order_items.merge(orders, on="order_id", how="left")
    df = df.merge(products, on="product_id", how="left")
    df = df.merge(customers, on="customer_id", how="left")

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]  # ← اسم العمود الصحيح هو "unit_price"

    kpis = {}

    # 1️⃣ Monthly Revenue
    monthly_revenue = (
        df.groupby(df["order_date"].dt.to_period("M"))["revenue"].sum()
        .reset_index()
    )
    monthly_revenue["order_date"] = monthly_revenue["order_date"].dt.to_timestamp()
    kpis["Monthly Revenue"] = monthly_revenue

    # 2️⃣ Weekly Orders
    weekly_orders = (
        df.groupby(df["order_date"].dt.to_period("W"))["order_id"].nunique()
        .reset_index()
    )
    weekly_orders["order_date"] = weekly_orders["order_date"].dt.to_timestamp()
    kpis["Weekly Orders"] = weekly_orders

    # 3️⃣ Average Order Value
    aov = df.groupby("order_id")["revenue"].sum().mean()
    kpis["Average Order Value"] = round(aov, 2)

    # 4️⃣ Revenue by City (Cohort KPI)
    revenue_by_city = df.groupby("city")["revenue"].sum().reset_index()
    kpis["Revenue by City"] = revenue_by_city

    # 5️⃣ Top Selling Product Category
    top_category = (
        df.groupby("category")["quantity"]
        .sum().sort_values(ascending=False)
        .head(1)
    )
    kpis["Top Product Category"] = top_category

    return kpis

# ------------------------ 4️⃣ Statistical Test ------------------------
def run_statistical_tests(data_dict):
    order_items = data_dict["order_items"]
    orders = data_dict["orders"]
    products = data_dict["products"]
    df = order_items.merge(orders, on="order_id", how="left")
    df = df.merge(products, on="product_id", how="left")
    df["revenue"] = df["quantity"] * df["unit_price"]  # نفس "unit_price" تمامًا

    # ANOVA: revenue by category
    groups = [group["revenue"].values for name, group in df.groupby("category")]
    f_stat, p_value = stats.f_oneway(*groups)
    interpretation = "Significant difference" if p_value < 0.05 else "No significant difference"

    return {
        "Revenue by Category ANOVA": {
            "F-stat": f_stat,
            "p-value": p_value,
            "Interpretation": interpretation
        }
    }

# ------------------------ 5️⃣ Visualizations ------------------------
def create_visualizations(kpi_results, stat_results):
    os.makedirs("output", exist_ok=True)
    sns.set_palette("colorblind")
    sns.set_style("whitegrid")

    # 1. Monthly Revenue
    df = kpi_results["Monthly Revenue"]
    plt.figure(figsize=(8, 5))
    sns.lineplot(x="order_date", y="revenue", data=df, marker="o")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue (JOD)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/monthly_revenue.png")
    plt.close()

    # 2. Weekly Orders
    df = kpi_results["Weekly Orders"]
    plt.figure(figsize=(8, 5))
    sns.lineplot(x="order_date", y="order_id", data=df, marker="o")
    plt.title("Weekly Order Count")
    plt.xlabel("Week")
    plt.ylabel("Number of Orders")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/weekly_orders.png")
    plt.close()

    # 3. Average Order Value
    aov = kpi_results["Average Order Value"]
    plt.figure(figsize=(5, 4))
    plt.bar(["Average Order Value"], [aov], color="orange")
    plt.ylabel("Revenue (JOD)")
    plt.title("Average Order Value")
    plt.tight_layout()
    plt.savefig("output/average_order_value.png")
    plt.close()

    # 4. Revenue by City
    df = kpi_results["Revenue by City"]
    plt.figure(figsize=(8, 5))
    sns.barplot(x="city", y="revenue", data=df)
    plt.title("Revenue by City")
    plt.xlabel("City")
    plt.ylabel("Revenue (JOD)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/revenue_by_city.png")
    plt.close()

    # 5. Top Product Category
    df = kpi_results["Top Product Category"].reset_index()
    plt.figure(figsize=(5, 4))
    sns.barplot(x="category", y="quantity", data=df, palette="viridis")
    plt.title("Top Selling Product Category")
    plt.xlabel("Category")
    plt.ylabel("Quantity Sold")
    plt.tight_layout()
    plt.savefig("output/top_category.png")
    plt.close()

# ------------------------ 6️⃣ Main Pipeline ------------------------
def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    engine = connect_db()
    data = extract_data(engine)
    kpis = compute_kpis(data)
    stats_results = run_statistical_tests(data)
    create_visualizations(kpis, stats_results)

    # Print KPI summary
    print("KPI Summary:")
    for k, v in kpis.items():
        print(f"\n{k}:")
        if isinstance(v, pd.DataFrame):
            print(v.head())
        else:
            print(v)

    print("\nStatistical Test Results:")
    print(stats_results)

if __name__ == "__main__":
    main()
