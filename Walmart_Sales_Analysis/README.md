# Walmart Sales Analysis – End-to-End Data Pipeline + What-If Business Simulator

## Project contents
- `app.py`: Streamlit dashboard with overview, business analysis, simulator and data explorer.
- `src/etl.py`: column standardization, cleaning, validation and feature engineering.
- `src/database.py`: saves processed data to SQLite by default or MySQL when configured.
- `src/analytics.py`: KPI and aggregation functions.
- `src/simulator.py`: scenario calculation engine.
- `data/walmart_sales_sample.csv`: illustrative sample dataset for testing.
- `sql/`: database schema and business analysis queries.

## 1. Requirements
Install Python 3.10 or newer. Open a terminal in this project folder.

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
```

## 2. Run the project
```bash
streamlit run app.py
```
The dashboard opens in your browser. It loads the included sample CSV automatically. Use the sidebar to upload your own CSV and click **Load / Process Dataset**.

## 3. Use MySQL (optional)
Create a database in MySQL:
```sql
CREATE DATABASE walmart_sales;
```
Copy `.env.example` to `.env` and set:
```env
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost:3306/walmart_sales
```
Restart Streamlit. The ETL button writes the cleaned data to the `sales` table. SQLite is the default so the project runs without MySQL installation.

## 4. Expected CSV columns
Minimum required: `branch`, `product_line`, `unit_price`, `quantity`, `date`.
Recommended: `invoice_id`, `city`, `customer_type`, `gender`, `tax_5`, `total`, `time`, `payment`, `cogs`, `gross_income`, `rating`.
The ETL module recognizes common alternative column names such as `Branch`, `Product line`, `Unit price`, `Invoice ID`.

## 5. Dashboard features
- Revenue, gross profit, transactions, units sold and profit margin KPIs.
- Monthly revenue, category, branch and time-of-day charts.
- Filters for branch, category and customer type.
- Business breakdown by city, payment, gender and weekday.
- CSV download and processed-data explorer.
- What-If simulator for selling price, demand, discount and cost assumptions.

## 6. Important academic note
The included CSV is synthetic demonstration data generated for testing. Replace it with the authentic dataset supplied/selected by your group before submitting results. The simulator is a transparent assumption-based scenario tool; do not describe its outputs as guaranteed predictions.

## 7. Suggested project report chapters
1. Introduction and problem statement
2. Objectives and scope
3. Literature / existing system
4. Proposed system and architecture
5. Dataset description
6. Methodology: ETL, cleaning, transformation and storage
7. SQL analysis and EDA
8. Dashboard implementation
9. What-If Business Simulator methodology
10. Results, limitations and future scope
11. Conclusion and references
