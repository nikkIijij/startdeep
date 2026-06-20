"""AI-based flood risk score calculator."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskScoreResult:
    score: int
    risk_level: str
    recommendations: list[str]
    factors: dict[str, str]


DISTANCE_WEIGHTS = {
    "very_close": 30,   # < 500m from river
    "close": 20,        # 500m - 2km
    "moderate": 10,     # 2km - 5km
    "far": 0,           # > 5km
}

RAINFALL_WEIGHTS = {
    "heavy": 30,
    "moderate": 20,
    "light": 10,
    "none": 0,
}

DRAINAGE_WEIGHTS = {
    "poor": 25,
    "average": 12,
    "good": 0,
}

ELEVATION_WEIGHTS = {
    "low_lying": 15,
    "flat": 8,
    "elevated": 0,
}


def calculate_risk_score(
    area_name: str,
    distance_from_river: str,
    rainfall_level: str,
    drainage_condition: str,
    elevation: str = "flat",
) -> RiskScoreResult:
    score = 0
    factors: dict[str, str] = {}

    dist_score = DISTANCE_WEIGHTS.get(distance_from_river, 10)
    score += dist_score
    factors["Distance from river"] = f"+{dist_score} ({distance_from_river.replace('_', ' ')})"

    rain_score = RAINFALL_WEIGHTS.get(rainfall_level, 10)
    score += rain_score
    factors["Recent rainfall"] = f"+{rain_score} ({rainfall_level})"

    drain_score = DRAINAGE_WEIGHTS.get(drainage_condition, 12)
    score += drain_score
    factors["Drainage condition"] = f"+{drain_score} ({drainage_condition})"

    elev_score = ELEVATION_WEIGHTS.get(elevation, 8)
    score += elev_score
    factors["Terrain elevation"] = f"+{elev_score} ({elevation.replace('_', ' ')})"

    score = min(score, 100)

    if score >= 70:
        risk_level = "High"
        recommendations = [
            "Prepare emergency kit immediately",
            "Monitor weather alerts every few hours",
            "Identify evacuation routes to higher ground",
            "Secure important documents in waterproof bags",
            "Move livestock and valuables to safe locations",
            "Stay in contact with local disaster management authorities",
        ]
    elif score >= 40:
        risk_level = "Moderate"
        recommendations = [
            "Review your family emergency plan",
            "Store drinking water and essential supplies",
            "Check drainage around your home",
            "Save emergency contact numbers",
            "Monitor IMD weather updates regularly",
        ]
    else:
        risk_level = "Low"
        recommendations = [
            "Stay aware of seasonal flood forecasts",
            "Keep basic emergency supplies ready",
            "Know your nearest safe shelter location",
            "Sign up for local weather alert services",
        ]

    if rainfall_level in ("heavy", "moderate"):
        recommendations.insert(0, "Avoid travel through low-lying areas near water bodies")

    return RiskScoreResult(
        score=score,
        risk_level=risk_level,
        recommendations=recommendations,
        factors=factors,
    )
