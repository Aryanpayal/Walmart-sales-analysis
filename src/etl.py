import pandas as pd
import numpy as np

COLUMN_ALIASES = {
    "invoice_id": ["invoice_id", "invoice id", "invoice"],
    "branch": ["branch", "store", "store_id"],
    "city": ["city"],
    "customer_type": ["customer_type", "customer type", "membership"],
    "gender": ["gender"],
    "product_line": ["product_line", "product line", "category", "product_category"],
    "unit_price": ["unit_price", "unit price", "price"],
    "quantity": ["quantity", "qty", "units_sold"],
    "tax_5": ["tax_5", "tax 5%", "tax", "vat"],
    "total": ["total", "sales", "revenue", "total_sales"],
    "date": ["date", "order_date", "transaction_date"],
    "time": ["time", "order_time", "transaction_time"],
    "payment": ["payment", "payment_method"],
    "cogs": ["cogs", "cost", "cost_of_goods_sold"],
    "gross_margin_percentage": ["gross_margin_percentage", "gross margin percentage", "margin"],
    "gross_income": ["gross_income", "gross income", "profit", "gross_profit"],
    "rating": ["rating", "customer_rating"],
}

def standardize_columns(df):
    df = df.copy()
    normalized = {str(c).strip().lower().replace("-", "_"): c for c in df.columns}
    rename = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            key = alias.lower().replace(" ", "_")
            if key in normalized:
                rename[normalized[key]] = canonical
                break
    return df.rename(columns=rename)

def clean_sales_data(raw):
    df = standardize_columns(raw)
    required = ["branch", "product_line", "unit_price", "quantity", "date"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing) +
                         ". Required: branch, product_line, unit_price, quantity, date.")
    for c in ["unit_price", "quantity", "total", "tax_5", "cogs", "gross_income", "rating"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=False)
    if "time" not in df.columns:
        df["time"] = "12:00"
    df["time"] = df["time"].fillna("12:00").astype(str)
    df = df.drop_duplicates()
    df = df.dropna(subset=["date", "unit_price", "quantity", "branch", "product_line"])
    df = df[(df["unit_price"] >= 0) & (df["quantity"] > 0)]
    if "invoice_id" not in df.columns:
        df["invoice_id"] = ["INV" + str(i+1).zfill(6) for i in range(len(df))]
    if "city" not in df.columns: df["city"] = "Unknown"
    if "customer_type" not in df.columns: df["customer_type"] = "Unknown"
    if "gender" not in df.columns: df["gender"] = "Unknown"
    if "payment" not in df.columns: df["payment"] = "Unknown"
    calculated_sales = df["unit_price"] * df["quantity"]
    if "total" not in df.columns: df["total"] = calculated_sales
    else: df["total"] = df["total"].fillna(calculated_sales)
    if "cogs" not in df.columns: df["cogs"] = calculated_sales * 0.70
    else: df["cogs"] = df["cogs"].fillna(calculated_sales * 0.70)
    if "gross_income" not in df.columns: df["gross_income"] = df["total"] - df["cogs"]
    else: df["gross_income"] = df["gross_income"].fillna(df["total"] - df["cogs"])
    if "tax_5" not in df.columns: df["tax_5"] = df["total"] - calculated_sales
    if "rating" not in df.columns: df["rating"] = np.nan
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    df["day_name"] = df["date"].dt.day_name()
    df["day_of_week"] = df["date"].dt.dayofweek
    df["hour"] = pd.to_datetime(df["time"], errors="coerce").dt.hour.fillna(12).astype(int)
    df["time_of_day"] = pd.cut(df["hour"], bins=[-1, 11, 16, 23],
                               labels=["Morning", "Afternoon", "Evening"]).astype(str)
    df["profit_margin"] = np.where(df["total"] != 0, df["gross_income"] / df["total"] * 100, 0)
    return df.reset_index(drop=True)
