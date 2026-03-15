import pytest
from src.optimization.inventory import InventoryOptimizer
from src.data.generator import generate_demand_data

def test_safety_stock():
    opt = InventoryOptimizer(0.95)
    ss = opt.calculate_safety_stock(demand_std=10, lead_time_days=5)
    assert ss > 0

def test_eoq():
    opt = InventoryOptimizer()
    eoq = opt.economic_order_quantity(10000, 50, 5)
    assert eoq > 0

def test_optimize_product():
    opt = InventoryOptimizer()
    result = opt.optimize_product([100, 120, 90, 110, 95], lead_time=5, unit_cost=25)
    assert "safety_stock" in result
    assert "reorder_point" in result
    assert result["total_annual_cost"] > 0

def test_data_generator():
    df = generate_demand_data(3, 30)
    assert len(df) == 90
    assert df["demand"].min() >= 0
