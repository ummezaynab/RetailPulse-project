"""Loads data from SQL and runs analytics queries."""
import pandas as pd
from sqlalchemy.orm import Session
from app.models.schemas import Sale

def load_sales_df(db: Session) -> pd.DataFrame:
    """Load all sales into a pandas DataFrame."""
    query = db.query(Sale).statement
    df = pd.read_sql(query, db.bind)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["product_id", "date"]).reset_index(drop=True)
    return df

def aggregate_daily(df: pd.DataFrame, product_id: str = None, category: str = None) -> pd.DataFrame:
    """Aggregate sales to daily level for a product or category."""
    filt = df.copy()
    if product_id:
        filt = filt[filt["product_id"] == product_id]
    if category:
        filt = filt[filt["category"] == category]

    agg = (filt.groupby("date")
           .agg(units_sold=("units_sold", "sum"),
                revenue=("revenue", "sum"),
                price=("price", "mean"),
                inventory=("inventory", "mean"))
           .reset_index())
    agg = agg.sort_values("date").reset_index(drop=True)
    return agg

def overall_metrics(df: pd.DataFrame) -> dict:
    total_rev = float(df["revenue"].sum())
    total_units = int(df["units_sold"].sum())
    avg_price = float(df["price"].mean())
    n_products = int(df["product_id"].nunique())
    n_categories = int(df["category"].nunique())

    daily = df.groupby("date")["units_sold"].sum()
    avg_daily = float(daily.mean())

    top_cat = df.groupby("category")["units_sold"].sum().idxmax()

    return {
        "total_revenue": round(total_rev, 2),
        "total_units": total_units,
        "avg_price": round(avg_price, 2),
        "avg_daily_demand": round(avg_daily, 1),
        "n_products": n_products,
        "n_categories": n_categories,
        "top_category": top_cat,
    }

def category_performance(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("category")
            .agg(units=("units_sold", "sum"),
                 revenue=("revenue", "sum"),
                 avg_price=("price", "mean"))
            .sort_values("revenue", ascending=False)
            .reset_index())

def top_products(df: pd.DataFrame, n=10) -> pd.DataFrame:
    return (df.groupby(["product_id", "product_name", "category"])
            .agg(units=("units_sold", "sum"),
                 revenue=("revenue", "sum"))
            .sort_values("revenue", ascending=False)
            .head(n)
            .reset_index())