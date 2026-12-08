"""Three-model forecasting engine: Prophet, Holt-Winters, XGBoost."""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from prophet import Prophet
import xgboost as xgb
import warnings
warnings.filterwarnings("ignore")

def mape(y_true, y_pred):
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    mask = y_true != 0
    return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100

def evaluate(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    m = mape(y_true, y_pred)
    return {"MAE": round(mae, 2), "RMSE": round(rmse, 2), "MAPE": round(m, 2)}

def forecast_prophet(train_df, horizon):
    df_p = train_df[["date", "units_sold"]].rename(columns={"date": "ds", "units_sold": "y"})
    m = Prophet(yearly_seasonality=True, weekly_seasonality=True, daily_seasonality=False)
    m.fit(df_p)
    future = m.make_future_dataframe(periods=horizon)
    pred = m.predict(future)
    return pred.tail(horizon)["yhat"].values

def forecast_holtwinters(train_df, horizon):
    ts = train_df.set_index("date")["units_sold"].astype(float)
    model = ExponentialSmoothing(ts, trend="add", seasonal="add", seasonal_periods=30).fit(optimized=True)
    return model.forecast(horizon).values

def forecast_xgboost(features_df, horizon):
    from app.services.features import build_features
    df = build_features(features_df.copy())
    df = df.dropna().reset_index(drop=True)

    feature_cols = ["day_of_week", "day_of_month", "month", "quarter", "week_of_year", "is_weekend", "trend",
                    "lag_1", "lag_7", "lag_14", "lag_30", "roll_mean_7", "roll_mean_14", "roll_mean_30",
                    "roll_std_7", "roll_std_30"]
    for c in ["price", "inventory"]:
        if c in df.columns:
            feature_cols.append(c)

    split = len(df) - 30
    train = df.iloc[:split]
    valid = df.iloc[split:]

    X_train, y_train = train[feature_cols], train["units_sold"]
    X_val, y_val = valid[feature_cols], valid["units_sold"]

    model = xgb.XGBRegressor(n_estimators=200, max_depth=5, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42)
    model.fit(X_train, y_train, verbose=False)

    val_pred = model.predict(X_val)
    metrics = evaluate(y_val, val_pred)

    last_row = df.iloc[-1].copy()
    last_date = last_row["date"]
    future_preds = []
    history = df["units_sold"].tolist()

    for i in range(1, horizon + 1):
        next_date = last_date + pd.Timedelta(days=i)
        row = {
            "day_of_week": next_date.dayofweek, "day_of_month": next_date.day, "month": next_date.month,
            "quarter": (next_date.month - 1) // 3 + 1, "week_of_year": next_date.isocalendar()[1],
            "is_weekend": int(next_date.dayofweek >= 5), "trend": len(history),
            "lag_1": history[-1], "lag_7": history[-7] if len(history) >= 7 else history[0],
            "lag_14": history[-14] if len(history) >= 14 else history[0],
            "lag_30": history[-30] if len(history) >= 30 else history[0],
            "roll_mean_7": np.mean(history[-7:]), "roll_mean_14": np.mean(history[-14:]),
            "roll_mean_30": np.mean(history[-30:]), "roll_std_7": np.std(history[-7:]),
            "roll_std_30": np.std(history[-30:]),
        }
        if "price" in feature_cols: row["price"] = last_row.get("price", 0)
        if "inventory" in feature_cols: row["inventory"] = last_row.get("inventory", 0)

        X_next = pd.DataFrame([row])[feature_cols]
        pred = float(model.predict(X_next)[0])
        future_preds.append(max(0, pred))
        history.append(pred)

    return np.array(future_preds), metrics, model

def run_all_models(daily_df, horizon=30):
    if len(daily_df) < 90:
        raise ValueError("Need at least 90 days of data")

    train = daily_df.iloc[:-horizon].copy()
    test = daily_df.iloc[-horizon:].copy()
    results = {}

    try:
        p_pred = forecast_prophet(train, horizon)
        results["Prophet"] = {"forecast": p_pred, "metrics": evaluate(test["units_sold"].values, p_pred)}
    except Exception as e:
        results["Prophet"] = {"error": str(e)}

    try:
        hw_pred = forecast_holtwinters(train, horizon)
        results["Holt-Winters"] = {"forecast": hw_pred, "metrics": evaluate(test["units_sold"].values, hw_pred)}
    except Exception as e:
        results["Holt-Winters"] = {"error": str(e)}

    try:
        xgb_pred, xgb_metrics, _ = forecast_xgboost(train, horizon)
        results["XGBoost"] = {"forecast": xgb_pred, "metrics": xgb_metrics}
    except Exception as e:
        results["XGBoost"] = {"error": str(e)}

    valid = {k: v for k, v in results.items() if "metrics" in v}
    if not valid:
        raise RuntimeError("All models failed")

    best_name = min(valid, key=lambda k: valid[k]["metrics"]["MAPE"])
    
    return {
        "models": {k: v.get("metrics") for k, v in results.items()},
        "best_model": best_name,
        "best_forecast": valid[best_name]["forecast"].tolist(),
        "all_forecasts": {k: v["forecast"].tolist() for k, v in results.items() if "forecast" in v},
    }