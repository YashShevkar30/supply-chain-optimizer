"""FastAPI supply chain API."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.optimization.inventory import InventoryOptimizer
from pydantic import BaseModel

app = FastAPI(title="Supply Chain Optimizer API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

optimizer = InventoryOptimizer()

class OptimizeRequest(BaseModel):
    demand_history: list[float]
    lead_time_days: int
    unit_cost: float
    service_level: float = 0.95

@app.post("/api/v1/optimize")
async def optimize(req: OptimizeRequest):
    opt = InventoryOptimizer(req.service_level)
    return opt.optimize_product(req.demand_history, req.lead_time_days, req.unit_cost)

@app.get("/health")
async def health():
    return {"status": "healthy"}
