from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.data_service import load_sales_df, overall_metrics, category_performance, top_products

router = APIRouter()

@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    df = load_sales_df(db)
    metrics = overall_metrics(df)
    categories = category_performance(df).to_dict(orient="records")
    top_prods = top_products(df, 10).to_dict(orient="records")

    # Daily sales trend (last 90 days)
    daily = df.groupby("date").agg(
        units=("units_sold", "sum"),
        revenue=("revenue", "sum")).reset_index()
    daily = daily.tail(90)
    daily["date"] = daily["date"].astype(str)
    trend = daily.to_dict(orient="records")

    return {
        "metrics": metrics,
        "categories": categories,
        "top_products": top_prods,
        "sales_trend": trend,
    }