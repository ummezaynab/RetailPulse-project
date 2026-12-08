"""Generate 2 years of realistic skincare retail data."""
import random
import numpy as np
import pandas as pd
from datetime import date, timedelta
from sqlalchemy import create_engine
import os

random.seed(42)
np.random.seed(42)

# ---------- Product catalog ----------
CATALOG = {
    "Face Wash": [
        ("Gentle Foam Wash", "Lumière", 450),
        ("Charcoal Deep Clean", "DermaCo", 520),
        ("Hydrating Gel Wash", "PureSkin", 380),
    ],
    "Moisturizers": [
        ("Hydra Boost Cream", "Lumière", 890),
        ("Lightweight Gel", "DermaCo", 650),
        ("Night Repair Cream", "GlowLab", 1200),
    ],
    "Serums": [
        ("Vitamin C Serum", "GlowLab", 1450),
        ("Hyaluronic Acid", "PureSkin", 1100),
        ("Niacinamide 10%", "DermaCo", 980),
    ],
    "Sunscreens": [
        ("SPF 50 Matte", "Lumière", 720),
        ("SPF 30 Daily", "PureSkin", 550),
        ("Mineral Sunscreen", "GlowLab", 890),
    ],
    "Cleansers": [
        ("Micellar Water", "PureSkin", 420),
        ("Oil Cleanser", "Lumière", 680),
        ("Foaming Cleanser", "DermaCo", 490),
    ],
    "Toners": [
        ("Hydrating Toner", "GlowLab", 560),
        ("Exfoliating Toner", "PureSkin", 640),
        ("Calming Toner", "Lumière", 520),
    ],
    "Face Masks": [
        ("Clay Mask", "DermaCo", 780),
        ("Sheet Mask Pack", "GlowLab", 450),
        ("Sleeping Mask", "Lumière", 920),
    ],
}

REGIONS = ["North", "South", "East", "West"]
STORES = [f"STORE_{i:02d}" for i in range(1, 11)]

# ---------- Build product list ----------
products = []
pid = 1
for cat, items in CATALOG.items():
    for name, brand, price in items:
        products.append({
            "product_id": f"P{pid:03d}",
            "product_name": name,
            "category": cat,
            "brand": brand,
            "base_price": price,
        })
        pid += 1

# ---------- Date range: 2 years ----------
start = date(2024, 1, 1)
end = date(2025, 12, 31)
days = (end - start).days + 1

rows = []
sale_id = 1

for d in range(days):
    current = start + timedelta(days=d)
    month = current.month
    dow = current.weekday()
    is_weekend = dow >= 5

    for p in products:
        base = random.randint(8, 25)

        # Seasonality
        if p["category"] == "Sunscreens":
            seasonal = 1.6 if 4 <= month <= 8 else 0.7
        elif p["category"] == "Moisturizers":
            seasonal = 1.3 if month in [11, 12, 1, 2] else 0.9
        elif p["category"] == "Face Masks":
            seasonal = 1.2 if month in [10, 11, 12] else 1.0
        else:
            seasonal = 1.0

        weekend_factor = 1.25 if is_weekend else 1.0

        # Trend: Serums growing, Toners declining
        days_elapsed = d
        if p["category"] == "Serums":
            trend = 1 + (days_elapsed / 730) * 0.25
        elif p["category"] == "Toners":
            trend = 1 - (days_elapsed / 730) * 0.15
        else:
            trend = 1 + (days_elapsed / 730) * 0.05

        promo = 1 if random.random() < 0.08 else 0
        promo_boost = 1.35 if promo else 1.0
        discount = round(random.uniform(10, 25), 1) if promo else 0.0

        noise = np.random.normal(1.0, 0.15)

        for store in STORES:
            region = random.choice(REGIONS)
            store_factor = random.uniform(0.6, 1.4)
            units = max(0, int(base * seasonal * weekend_factor * trend * promo_boost * noise * store_factor))
            if units == 0 and random.random() > 0.3:
                continue

            price = p["base_price"] * (1 - discount / 100)
            revenue = round(units * price, 2)
            inventory = random.randint(3000, 15000)

            rows.append({
                "sale_id": sale_id,
                "date": current,
                "product_id": p["product_id"],
                "product_name": p["product_name"],
                "category": p["category"],
                "brand": p["brand"],
                "store_id": store,
                "region": region,
                "units_sold": units,
                "revenue": revenue,
                "price": round(price, 2),
                "discount": discount,
                "promotion": promo,
                "inventory": inventory,
            })
            sale_id += 1

# ---------- Save to SQLite ----------
df = pd.DataFrame(rows)
db_path = os.path.join(os.path.dirname(__file__), "data", "retailpulse.db")
engine = create_engine(f"sqlite:///{db_path}")

from app.models.schemas import Base, Sale
Base.metadata.create_all(engine)

df.to_sql("sales", engine, if_exists="replace", index=False)

print(f"✅ Generated {len(df):,} rows")
print(f" Date range: {df['date'].min()} to {df['date'].max()}")
print(f"🛍️  Products: {df['product_id'].nunique()}")
print(f" Categories: {df['category'].nunique()}")
print(f"💾 Saved to: {db_path}")