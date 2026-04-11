import os
import shutil
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine

# -------------------- CLEAN OUTPUT --------------------
def reset_output_folder():
    if os.path.exists("output"):
        shutil.rmtree("output")
    os.makedirs("output", exist_ok=True)


# -------------------- DB CONNECTION --------------------
def connect_db():
    return create_engine(
        "postgresql+psycopg://postgres:postgres@localhost:5432/amman_market"
    )


# -------------------- DATA EXTRACTION --------------------
def extract_data(engine):
    customers = pd.read_sql("SELECT * FROM customers", engine)
    products = pd.read_sql("SELECT * FROM products", engine)
    orders = pd.read_sql("SELECT * FROM orders", engine)
    order_items = pd.read_sql("SELECT * FROM order_items", engine)

    orders = orders[orders["status"] != "cancelled"]
    order_items = order_items[order_items["quantity"] <= 100]

    return {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items
    }


# -------------------- KPI CALCULATION --------------------
def compute_kpis(data_dict):

    customers = data_dict["customers"]
    products = data_dict["products"]
    orders = data_dict["orders"]
    order_items = data_dict["order_items"]

    df = order_items.merge(orders, on="order_id", how="left")
    df = df.merge(products, on="product_id", how="left")
    df = df.merge(customers, on="customer_id", how="left")

    # FIX IMPORTANT: datetime
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]

    kpis = {}

    # Monthly Revenue
    monthly = (
        df.groupby(df["order_date"].dt.to_period("M"))["revenue"]
        .sum()
        .reset_index()
    )
    monthly["order_date"] = monthly["order_date"].dt.to_timestamp()
    kpis["Monthly Revenue"] = monthly

    # Weekly Orders
    weekly = (
        df.groupby(df["order_date"].dt.to_period("W"))["order_id"]
        .nunique()
        .reset_index()
    )
    weekly["order_date"] = weekly["order_date"].dt.to_timestamp()
    kpis["Weekly Orders"] = weekly

    # Average Order Value
    aov = df.groupby("order_id")["revenue"].sum().mean()
    kpis["Average Order Value"] = float(aov)

    # Revenue by City
    revenue_city = df.groupby("city")["revenue"].sum().reset_index()
    kpis["Revenue by City"] = revenue_city

    # Top Product Category
    top_category = df.groupby("category")["quantity"].sum().sort_values(ascending=False)
    kpis["Top Product Category"] = top_category

    return kpis


# -------------------- STATISTICAL TESTS --------------------
def run_statistical_tests(data_dict):

    customers = data_dict["customers"]
    products = data_dict["products"]
    orders = data_dict["orders"]
    order_items = data_dict["order_items"]

    df = order_items.merge(orders, on="order_id", how="left")
    df = df.merge(products, on="product_id", how="left")

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]

    # ANOVA
    groups = [g["revenue"].dropna().values for _, g in df.groupby("category")]
    f_stat, p_value = stats.f_oneway(*groups)

    return {
        "ANOVA Revenue by Category": {
            "F-stat": float(f_stat),
            "p-value": float(p_value)
        }
    }


# -------------------- VISUALS --------------------
def create_visualizations(kpis):
    reset_output_folder()
    sns.set_style("whitegrid")

    # ---------------- 1. Monthly Revenue ----------------
    plt.figure(figsize=(8, 5))
    sns.lineplot(data=kpis["Monthly Revenue"], x="order_date", y="revenue", marker="o")
    plt.title("Monthly Revenue")
    plt.savefig("output/monthly_revenue.png")
    plt.close()

    # ---------------- 2. Weekly Orders ----------------
    plt.figure(figsize=(8, 5))
    sns.lineplot(data=kpis["Weekly Orders"], x="order_date", y="order_id", marker="o")
    plt.title("Weekly Orders")
    plt.savefig("output/weekly_orders.png")
    plt.close()

    # ---------------- 3. Average Order Value ----------------
    plt.figure(figsize=(5, 4))
    plt.bar(["AOV"], [kpis["Average Order Value"]])
    plt.title("Average Order Value")
    plt.ylabel("Revenue")
    plt.savefig("output/aov.png")
    plt.close()

    # ---------------- 4. Revenue by City ----------------
    plt.figure(figsize=(8, 5))
    sns.barplot(data=kpis["Revenue by City"], x="city", y="revenue")
    plt.title("Revenue by City")
    plt.xticks(rotation=45)
    plt.savefig("output/revenue_by_city.png")
    plt.close()

    # ---------------- 5. Top Product Category ----------------
    plt.figure(figsize=(8, 5))
    top_df = kpis["Top Product Category"].reset_index().head(5)
    sns.barplot(data=top_df, x="category", y="quantity")
    plt.title("Top Product Categories")
    plt.xticks(rotation=45)
    plt.savefig("output/top_category.png")
    plt.close()

    # ---------------- MULTI-CHART DASHBOARD ----------------
    fig, ax = plt.subplots(2, 2, figsize=(12, 10))

    sns.lineplot(data=kpis["Monthly Revenue"], x="order_date", y="revenue", ax=ax[0, 0])
    ax[0, 0].set_title("Monthly Revenue")

    sns.lineplot(data=kpis["Weekly Orders"], x="order_date", y="order_id", ax=ax[0, 1])
    ax[0, 1].set_title("Weekly Orders")

    sns.barplot(data=kpis["Revenue by City"], x="city", y="revenue", ax=ax[1, 0])
    ax[1, 0].set_title("Revenue by City")

    top_df = kpis["Top Product Category"].reset_index().head(5)
    sns.barplot(data=top_df, x="category", y="quantity", ax=ax[1, 1])
    ax[1, 1].set_title("Top Categories")

    plt.tight_layout()
    plt.savefig("output/dashboard.png")
    plt.close()


# -------------------- MAIN --------------------
def main():
    engine = connect_db()
    data = extract_data(engine)

    kpis = compute_kpis(data)
    stats_result = run_statistical_tests(data)

    create_visualizations(kpis)

    print("KPIs:", kpis.keys())
    print("Stats:", stats_result)


if __name__ == "__main__":
    main()