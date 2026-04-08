# KPI Framework — Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---

## KPI 1

- **Name: Monthly Revenue **
- **Definition: Total revenue generated each month from all non‑cancelled orders**
- **Formula: sum(\text{revenue per order}) \text{ grouped by month of order_date.}**
- **Data Source (tables/columns): orders (orders_date , status), orders_items (quantity ), products (unit_price)**
- **Baseline Value: Value computed from monthly Revenue in kpi_results ["Monthly.Revenue"].iloc[-1]**
- **Interpretation:   Tracks overall sales performance over time; growth indicates improved demand or marketing effectiveness.**

---

## KPI 2

- **Name:Weekly Order Volume**
- **Definition: Number of unique orders placed each week**
- **Formula:  \[ \sum(\text{1 per order}) \text{ grouped by week of order_date.}\]**
- **Data Source (tables/columns):orders (order_id, order_date, status), order_items (order_id).**
- **Baseline Value:  Value from the latest week in kpi_results["Weekly Orders"].**
- **Interpretation:   Measures demand intensity on a weekly basis; helps plan staffing and delivery capacity.**

---

## KPI 3

- **Name:  Average Order Value (AOV)**
- **Definition: Average revenue per order across all completed orders**
- **Formula: \[ \frac{\sum(\text{revenue per order})}{\text{number of orders}} \]**
- **Data Source (tables/columns):order_items (quantity, unit_price), orders (order_id, status).**
- **Baseline Value:   Value stored in `kpi_results["Average Order Value"]**
- **Interpretation:   Indicates how much customers spend per transaction; higher AOV suggests effective upselling or higher‑value products.**

---

## KPI 4

- **Name:Revenue by City (Cohort KPI)**
- **Definition: Total revenue generated per customer city**
- **Formula: \[\sum(\text{revenue}) \text{ for each city.} \]**
- **Data Source (tables/columns):customers (city, customer_id), orders (order_id, customer_id), order_items (order_id, quantity), products (unit_price).**
- **Baseline Value:Table kpi_results["Revenue by City"] (sum of revenue per city).**
- **Interpretation:   Helps identify high‑value markets (e.g., Amman vs Irbid); supports targeting and expansion decisions.**

---

## KPI 5

- **Name: Top Selling Product Category**
- **Definition: Product category with the highest total quantity sold**
- **Formula: \[\arg\max_{\text{category}} \sum(\text{quantity}) \text{ per category}\]**
- **Data Source (tables/columns):order_items (product_id, quantity),products (product_id, category), orders(order_id, status).**
- **Baseline Value:Value from kpi_results["Top Product Category"].index[0] and its quantity.**
- **Interpretation: Identifies the most popular product category; helps guide inventory and promotional strategies.**
