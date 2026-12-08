"""Generate demand alerts and business insights from forecasts."""
import numpy as np

def classify_demand(historical_avg, forecast_avg):
    if historical_avg == 0:
        return "NORMAL", 0
    pct = ((forecast_avg - historical_avg) / historical_avg) * 100
    if pct > 20: return "HIGH", round(pct, 1)
    if pct > 5: return "INCREASING", round(pct, 1)
    if pct < -15: return "DECLINING", round(pct, 1)
    return "NORMAL", round(pct, 1)

def inventory_risk(current_inventory, forecast_demand):
    if forecast_demand == 0: return "HEALTHY"
    coverage = current_inventory / forecast_demand
    if coverage < 0.5: return "STOCKOUT_RISK"
    if coverage > 2.5: return "OVERSTOCK_RISK"
    return "HEALTHY"

def generate_alerts(product_forecasts: dict, inventory: dict = None) -> list:
    alerts = []
    for name, info in product_forecasts.items():
        status, pct = classify_demand(info["historical_avg"], info["forecast_avg"])
        alert = {
            "product": name, "category": info["category"], "status": status, "change_pct": pct,
            "historical_avg": round(info["historical_avg"], 1), "forecast_avg": round(info["forecast_avg"], 1),
        }
        if inventory and name in inventory:
            risk = inventory_risk(inventory[name], info["forecast_avg"] * 30)
            alert["inventory_risk"] = risk
            if risk == "STOCKOUT_RISK": alert["status"] = "STOCKOUT_RISK"
        alerts.append(alert)

    priority = {"STOCKOUT_RISK": 0, "HIGH": 1, "DECLINING": 2, "INCREASING": 3, "NORMAL": 4, "OVERSTOCK_RISK": 5}
    alerts.sort(key=lambda a: priority.get(a["status"], 99))
    return alerts

def generate_insights(df, forecasts: dict) -> list:
    insights = []
    cat_sales = df.groupby("category")["units_sold"].sum().sort_values(ascending=False)
    top_cat = cat_sales.index[0]
    insights.append({"type": "PRODUCT", "icon": "🏆", "text": f"**{top_cat}** is currently the strongest-performing skincare category with {int(cat_sales.iloc[0]):,} units sold."})

    growing = [(n, i) for n, i in forecasts.items() if i["forecast_avg"] > i["historical_avg"] * 1.1]
    if growing:
        names = ", ".join([n for n, _ in growing[:3]])
        insights.append({"type": "DEMAND", "icon": "📈", "text": f"Products showing rising demand: **{names}**. Consider increasing stock levels."})

    declining = [(n, i) for n, i in forecasts.items() if i["forecast_avg"] < i["historical_avg"] * 0.85]
    if declining:
        names = ", ".join([n for n, _ in declining[:3]])
        insights.append({"type": "DECLINE", "icon": "📉", "text": f"Products showing declining demand: **{names}**. Review pricing or promotion strategy."})

    if "promotion" in df.columns:
        promo_sales = df[df["promotion"] == 1]["units_sold"].mean()
        normal_sales = df[df["promotion"] == 0]["units_sold"].mean()
        if promo_sales > normal_sales * 1.1:
            lift = ((promo_sales - normal_sales) / normal_sales) * 100
            insights.append({"type": "PROMOTION", "icon": "🎯", "text": f"Promotional periods drive **{lift:.0f}%** higher sales. Consider expanding promo calendar."})

    return insights