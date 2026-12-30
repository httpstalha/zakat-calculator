"""FastAPI application exposing the zakat calculator."""
from __future__ import annotations

from decimal import Decimal

from fastapi import FastAPI, HTTPException, Query

from .analytics import breakdown_percentages
from .calculator import DISCLAIMER, calculate_zakat
from .livestock import cattle_zakat, sheep_goat_zakat
from .messages import roman_urdu_summary
from .models import MetalRates
from .nisab import nisab_report
from .planner import plan_instalments
from .schemas import CalculateIn, PlanIn, UshrIn
from .ushr import calculate_ushr

app = FastAPI(title="Zakat Calculator", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "disclaimer": DISCLAIMER}


@app.get("/nisab")
def nisab(
    gold_rate_per_gram: Decimal = Query(gt=0),
    silver_rate_per_gram: Decimal = Query(gt=0),
) -> dict:
    try:
        return nisab_report(MetalRates(gold_rate_per_gram, silver_rate_per_gram))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/calculate")
def calculate(payload: CalculateIn) -> dict:
    try:
        result = calculate_zakat(payload.to_input())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        **result.to_dict(),
        "breakdown_percentages": breakdown_percentages(result),
        "roman_urdu_summary": roman_urdu_summary(result),
    }


@app.post("/ushr")
def ushr(payload: UshrIn) -> dict:
    try:
        return calculate_ushr(
            payload.produce_kg,
            irrigation=payload.irrigation,
            price_per_kg=payload.price_per_kg,
            produce_value_pkr=payload.produce_value_pkr,
            threshold_kg=payload.threshold_kg,
        ).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/plan")
def plan(payload: PlanIn) -> dict:
    try:
        return plan_instalments(
            payload.total_due, months=payload.months, already_paid=payload.already_paid
        ).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/livestock")
def livestock(sheep_goats: int = Query(default=0, ge=0), cattle: int = Query(default=0, ge=0)) -> dict:
    return {
        "sheep_goats": sheep_goat_zakat(sheep_goats).to_dict(),
        "cattle": cattle_zakat(cattle).to_dict(),
    }
