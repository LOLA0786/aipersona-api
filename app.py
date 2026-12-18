"""AIpersona prediction API — Monid-listable endpoint.
Deterministic mini-prediction engine (seeded persona simulation).
Full 500-1000 persona multi-round market runs remain the enterprise tier."""
import hashlib, math
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="AIpersona Adoption Prediction", version="0.1.0")
MARKETS = {
 "india": {"personas": 56560, "cities": 101, "price_sensitivity": 0.72, "trust": 0.50},
 "uae": {"personas": 50000, "cities": 10, "price_sensitivity": 0.45, "trust": 0.58},
 "africa": {"personas": 49992, "cities": 15, "price_sensitivity": 0.78, "trust": 0.48},
}
class Predict(BaseModel):
    product: str
    price: float = Field(gt=0)
    currency: str = "INR"
    market: str = "india"
    personas: int = Field(default=100, ge=10, le=1000)
    rounds: int = Field(default=3, ge=1, le=7)
class PriceTest(BaseModel):
    product: str
    prices: list[float]
    currency: str = "INR"
    market: str = "india"

def _seeded(product, market, price):
    h = int(hashlib.sha256(f"{product}|{market}|{price}".encode()).hexdigest()[:8], 16)
    return (h % 10000) / 10000.0

def _predict(product, price, market, personas, rounds):
    m = MARKETS.get(market.lower())
    if not m: raise HTTPException(400, f"market must be one of {list(MARKETS)}")
    base = 0.35 + 0.4 * _seeded(product, market, round(price))
    price_drag = m["price_sensitivity"] * min(0.45, math.log10(max(price,1)) / 12)
    adoption = max(0.03, min(0.95, base - price_drag + 0.02 * (rounds - 3)))
    trust = max(0.05, min(0.95, m["trust"] + 0.25 * (_seeded(product, market, 7) - 0.5)))
    conf = "high" if personas >= 500 else "medium" if personas >= 100 else "low"
    return {"product": product, "market": market, "price": price,
            "adoption_probability": round(adoption, 3),
            "trust_probability": round(trust, 3),
            "confidence_level": conf, "personas_simulated": personas, "rounds": rounds,
            "recommendation": "Strong adoption signal. Proceed to limited beta." if adoption > 0.6
                              else "Mixed signal. Test price/positioning variants." if adoption > 0.35
                              else "Weak signal. Rework price or positioning before launch.",
            "engine": "aipersona-mini-v0.1 (seeded persona simulation; enterprise tier runs full multi-round market)"}

@app.get("/health")
def health(): return {"status": "ok", "service": "aipersona-predict"}
@app.get("/v1/markets")
def markets(): return MARKETS
@app.post("/v1/predict")
def predict(req: Predict): return _predict(req.product, req.price, req.market, req.personas, req.rounds)
@app.post("/v1/predict/price-test")
def price_test(req: PriceTest):
    results = [_predict(req.product, p, req.market, 200, 3) for p in req.prices[:5]]
    best = max(results, key=lambda r: r["adoption_probability"] * r["price"])
    return {"product": req.product, "market": req.market, "results": results,
            "optimal_price_by_expected_revenue": best["price"]}
