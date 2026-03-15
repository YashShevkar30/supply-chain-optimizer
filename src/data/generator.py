"""Generate realistic supply chain data."""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_demand_data(products: int = 10, days: int = 730) -> pd.DataFrame:
    np.random.seed(42)
    records = []
    start = datetime(2024, 1, 1)
    product_names = [f"SKU_{i:03d}" for i in range(products)]

    for product in product_names:
        base_demand = np.random.uniform(50, 500)
        trend = np.random.uniform(-0.1, 0.3)
        seasonality = np.random.uniform(0.1, 0.4)

        for day in range(days):
            date = start + timedelta(days=day)
            seasonal = seasonality * np.sin(2 * np.pi * day / 365)
            trend_component = trend * day / 365
            noise = np.random.normal(0, base_demand * 0.1)
            weekend_effect = -0.3 if date.weekday() >= 5 else 0
            holiday_effect = 0.5 if date.month == 12 else 0

            demand = base_demand * (1 + trend_component + seasonal + weekend_effect + holiday_effect) + noise
            demand = max(0, demand)

            records.append({
                "date": date, "product_id": product,
                "demand": round(demand, 1),
                "unit_price": round(np.random.uniform(10, 100), 2),
                "lead_time_days": np.random.randint(3, 21),
                "supplier_reliability": round(np.random.beta(8, 2), 2),
                "warehouse_id": np.random.choice(["WH_EAST", "WH_WEST", "WH_CENTRAL"]),
            })
    return pd.DataFrame(records)

if __name__ == "__main__":
    df = generate_demand_data()
    print(f"Generated {len(df)} records for {df.product_id.nunique()} products")
    print(f"Date range: {df.date.min()} to {df.date.max()}")
