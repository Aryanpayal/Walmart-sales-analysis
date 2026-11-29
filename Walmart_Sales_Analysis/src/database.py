import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
load_dotenv()

def get_engine():
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        url = "sqlite:///walmart_sales.db"
    return create_engine(url, future=True)

def save_dataframe(df, table_name="sales"):
    engine = get_engine()
    df.to_sql(table_name, engine, if_exists="replace", index=False)
    return len(df)

def read_sales():
    engine = get_engine()
    try:
        import pandas as pd
        return pd.read_sql("SELECT * FROM sales", engine)
    except Exception:
        return None

def database_summary():
    engine = get_engine()
    with engine.connect() as conn:
        count = conn.execute(text("SELECT COUNT(*) FROM sales")).scalar()
    return count
