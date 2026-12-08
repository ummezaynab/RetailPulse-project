from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
import pandas as pd
from app.database import get_db
from app.services.data_service import load_sales_df, aggregate_daily
from app.services.forecaster import run_all_models

router = APIRouter()

@router.get("/forecast")
def forecast(category: str = None,
             product_id: str = None,
             horizon: int = Query(30, ge=7, le=90),
             db: Session = Depends(get_db)):
    df = load_sales_df(db)
    daily = aggregate_daily(df, product_id=product_id, category=category)

    if len(daily) < 90:
        return {"error": "Not enough data for forecasting"}

    result = run_all_models(daily, horizon=horizon)

    # Historical series for chart
    hist = daily[["date", "units_sold"]].tail(90).copy()
    hist["date"] = hist["date"].astype(str)

    # Future dates
    last_date = daily["date"].max()
    future_dates = [(last_date + pd.Timedelta(days=i+1)).strftime("%Y-%m-%d")
                    for i in range(horizon)]

    return {
        "historical": hist.to_dict(orient="records"),
        "future_dates": future_dates,
        "best_model": result["best_model"],
        "best_forecast": result["best_forecast"],
        "all_forecasts": result["all_forecasts"],
        "model_metrics": result["models"],
        "horizon": horizon,
        "total_forecast": round(sum(result["best_forecast"]), 0),
        "historical_avg": round(daily["units_sold"].tail(30).mean(), 1),
    }