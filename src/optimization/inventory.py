"""Inventory optimization with safety stock and reorder points."""
import numpy as np
from scipy import stats
from typing import Optional

class InventoryOptimizer:
    def __init__(self, service_level: float = 0.95):
        self.service_level = service_level
        self.z_score = stats.norm.ppf(service_level)

    def calculate_safety_stock(self, demand_std: float, lead_time_days: int, lead_time_std: float = 1.0) -> float:
        return self.z_score * np.sqrt(
            lead_time_days * demand_std**2 + demand_std**2 * lead_time_std**2
        )

    def calculate_reorder_point(self, avg_demand: float, lead_time: int, safety_stock: float) -> float:
        return avg_demand * lead_time + safety_stock

    def economic_order_quantity(self, annual_demand: float, ordering_cost: float, holding_cost: float) -> float:
        return np.sqrt(2 * annual_demand * ordering_cost / holding_cost)

    def optimize_product(self, demand_history: list[float], lead_time: int, unit_cost: float,
                         ordering_cost: float = 50, holding_pct: float = 0.25) -> dict:
        demands = np.array(demand_history)
        avg_demand = float(np.mean(demands))
        std_demand = float(np.std(demands))
        annual_demand = avg_demand * 365

        safety_stock = self.calculate_safety_stock(std_demand, lead_time)
        reorder_point = self.calculate_reorder_point(avg_demand, lead_time, safety_stock)
        holding_cost = unit_cost * holding_pct
        eoq = self.economic_order_quantity(annual_demand, ordering_cost, holding_cost)

        annual_ordering = (annual_demand / eoq) * ordering_cost
        annual_holding = (eoq / 2 + safety_stock) * holding_cost
        total_cost = annual_ordering + annual_holding

        return {
            "avg_daily_demand": round(avg_demand, 1),
            "demand_std": round(std_demand, 1),
            "safety_stock": round(float(safety_stock), 0),
            "reorder_point": round(float(reorder_point), 0),
            "eoq": round(float(eoq), 0),
            "annual_holding_cost": round(float(annual_holding), 2),
            "annual_ordering_cost": round(float(annual_ordering), 2),
            "total_annual_cost": round(float(total_cost), 2),
            "service_level": self.service_level,
        }
