from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.data_service import load_sales_df, aggregate_daily
from app.services.forecaster import run_all_models
from app.services.insights import generate_insights

router = APIRouter()

@router.get("/insights")
def insights(db: Session = Depends(get_db)):
    df = load_sales_df(db)
    products = df[["product_id", "product_name"]].drop_duplicates()

    forecasts = {}
    for _, row in products.iterrows():
        daily = aggregate_daily(df, product_id=row["product_id"])
        if len(daily) < 90:
            continue
        try:
            result = run_all_models(daily, horizon=30)
            forecasts[row["product_name"]] = {
                "historical_avg": daily["units_sold"].tail(30).mean(),
                "forecast_avg": sum(result["best_forecast"]) / 30,
            }
        except Exception:
            continue

    ins = generate_insights(df, forecasts)
    return {"insights": ins}