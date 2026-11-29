import pandas as pd

def kpis(df):
    return {
        "revenue": float(df["total"].sum()),
        "profit": float(df["gross_income"].sum()),
        "orders": int(df["invoice_id"].nunique()),
        "units": int(df["quantity"].sum()),
        "avg_order": float(df.groupby("invoice_id")["total"].sum().mean()) if len(df) else 0,
        "margin": float(df["gross_income"].sum()/df["total"].sum()*100) if df["total"].sum() else 0
    }

def group_sales(df, column):
    return df.groupby(column, dropna=False).agg(
        revenue=("total","sum"), profit=("gross_income","sum"),
        units=("quantity","sum"), transactions=("invoice_id","nunique")
    ).reset_index().sort_values("revenue", ascending=False)

def monthly_sales(df):
    out = df.groupby(df["date"].dt.to_period("M")).agg(
        revenue=("total","sum"), profit=("gross_income","sum")
    ).reset_index()
    out["month"] = out["date"].astype(str)
    return out
