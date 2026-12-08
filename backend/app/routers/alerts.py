from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.data_service import load_sales_df, aggregate_daily
from app.services.forecaster import run_all_models
from app.services.insights import generate_alerts

router = APIRouter()

@router.get("/alerts")
def alerts(db: Session = Depends(get_db)):
    df = load_sales_df(db)
    products = df[["product_id", "product_name", "category"]].drop_duplicates()

    forecasts = {}
    inventory = {}

    for _, row in products.iterrows():
        pid = row["product_id"]
        daily = aggregate_daily(df, product_id=pid)
        if len(daily) < 90:
            continue
        try:
            result = run_all_models(daily, horizon=30)
            hist_avg = daily["units_sold"].tail(30).mean()
            fc_avg = sum(result["best_forecast"]) / 30
            forecasts[row["product_name"]] = {
                "historical_avg": hist_avg,
                "forecast_avg": fc_avg,
                "category": row["category"],
            }
            inv = daily["inventory"].iloc[-1] if "inventory" in daily.columns else None
            if inv:
                inventory[row["product_name"]] = int(inv)
        except Exception:
            continue

    alert_list = generate_alerts(forecasts, inventory)
    return {"alerts": alert_list, "total": len(alert_list)}