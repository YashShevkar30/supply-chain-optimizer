"""Multi-model demand forecasting engine."""
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

class DemandForecaster:
    def __init__(self):
        self.model = GradientBoostingRegressor(n_estimators=200, max_depth=5, random_state=42)
        self._fitted = False

    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["day_of_week"] = df["date"].dt.dayofweek
        df["month"] = df["date"].dt.month
        df["day_of_year"] = df["date"].dt.dayofyear
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
        df["is_december"] = (df["month"] == 12).astype(int)
        df["quarter"] = df["date"].dt.quarter

        for lag in [1, 7, 14, 30]:
            df[f"demand_lag_{lag}"] = df.groupby("product_id")["demand"].shift(lag)
        df["rolling_mean_7"] = df.groupby("product_id")["demand"].transform(lambda x: x.rolling(7).mean())
        df["rolling_std_7"] = df.groupby("product_id")["demand"].transform(lambda x: x.rolling(7).std())
        df["rolling_mean_30"] = df.groupby("product_id")["demand"].transform(lambda x: x.rolling(30).mean())
        return df.dropna()

    def train(self, df: pd.DataFrame) -> dict:
        df = self.prepare_features(df)
        feature_cols = [c for c in df.columns if c not in ["date", "product_id", "demand", "warehouse_id"]]
        X, y = df[feature_cols].values, df["demand"].values

        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]

        self.model.fit(X_train, y_train)
        self._fitted = True
        preds = self.model.predict(X_test)

        return {
            "mae": round(float(mean_absolute_error(y_test, preds)), 2),
            "rmse": round(float(np.sqrt(mean_squared_error(y_test, preds))), 2),
            "mape": round(float(np.mean(np.abs((y_test - preds) / (y_test + 1e-8))) * 100), 2),
            "samples": len(y_test),
        }

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        df = self.prepare_features(df)
        feature_cols = [c for c in df.columns if c not in ["date", "product_id", "demand", "warehouse_id"]]
        return self.model.predict(df[feature_cols].values)
