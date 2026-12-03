"""Aggregation and coaching rules shared by the dashboard and its tests."""

from collections import defaultdict
from typing import Any, Iterable

from src.call_center_contract import (
    HANDLING_TARGET_MINUTES,
    QUALITY_TARGET,
    RESOLUTION_TARGET,
    SATISFACTION_TARGET,
)


SUM_FIELDS = (
    "calls", "inbound", "outbound", "resolved", "handlingSeconds", "positive", "responses",
    "qualityPoints", "reviews", "slaAnswered", "abandoned", "complaints", "referrals",
    "referralsConverted", "fraudCalls", "attemptedFraud", "authenticationFailures",
    "complianceExceptions", "repeatContacts",
)

COACHING_ADVICE = {
    "quality": "Review sampled calls for required steps, accurate information, and disclosures.",
    "resolution": "Practice focused discovery and troubleshooting; confirm the issue is resolved before closing.",
    "satisfaction": "Rehearse empathy, ownership, and a clear recap of the member's next steps.",
    "handling_time": "Streamline call flow and after-call notes without rushing the member or skipping steps.",
}

TARGETS = {
    "resolution": RESOLUTION_TARGET,
    "satisfaction": SATISFACTION_TARGET,
    "quality": QUALITY_TARGET,
    "handling_time": HANDLING_TARGET_MINUTES,
}


def sum_nested(rows: Iterable[dict[str, Any]], key: str) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    for row in rows:
        for label, value in row.get(key, {}).items():
            totals[label] += value
    return dict(totals)


def aggregate(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    rows = list(rows)
    totals = {key: sum(row.get(key, 0) for row in rows) for key in SUM_FIELDS}
    calls = totals["calls"]
    responses = totals["responses"]
    reviews = totals["reviews"]
    totals.update({
        "handling_time": totals["handlingSeconds"] / calls / 60 if calls else 0.0,
        "resolution": totals["resolved"] / calls * 100 if calls else 0.0,
        "satisfaction": totals["positive"] / responses * 100 if responses else 0.0,
        "quality": totals["qualityPoints"] / reviews if reviews else 0.0,
        "sla": totals["slaAnswered"] / calls * 100 if calls else 0.0,
        "speedToAnswer": _weighted_mean(rows, "speedToAnswer", "calls"),
        "availability": _weighted_mean(rows, "availability", "calls"),
        "occupancy": _weighted_mean(rows, "occupancy", "calls"),
        "adherence": _weighted_mean(rows, "adherence", "calls"),
        "afterCallWork": _weighted_mean(rows, "afterCallWork", "calls"),
        "callsPerAgent": calls / len({row["agentId"] for row in rows}) if rows else 0.0,
        "conversion": totals["referralsConverted"] / totals["referrals"] * 100 if totals["referrals"] else 0.0,
        "callsByReason": sum_nested(rows, "callsByReason"),
    })
    return totals


def _weighted_mean(rows: list[dict[str, Any]], key: str, weight_key: str) -> float:
    weight = sum(row[weight_key] for row in rows)
    if not weight:
        return 0.0
    return sum(row[key] * row[weight_key] for row in rows) / weight


def metric_is_sufficient(key: str, stats: dict[str, Any]) -> bool:
    if key == "resolution":
        return stats["calls"] >= 20
    if key == "satisfaction":
        return stats["responses"] >= 5
    if key == "quality":
        return stats["reviews"] >= 3
    if key in {"handling_time", "sla", "speedToAnswer"}:
        return stats["calls"] > 0
    if key == "conversion":
        return stats["referrals"] > 0
    return True


def insufficient_data_note(key: str, stats: dict[str, Any]) -> str:
    if key == "resolution":
        return f"Insufficient data · {stats['calls']}/20 calls"
    if key == "satisfaction":
        return f"Insufficient data · {stats['responses']}/5 surveys"
    if key == "quality":
        return f"Insufficient data · {stats['reviews']}/3 reviews"
    if key in {"handling_time", "sla", "speedToAnswer"}:
        return "Insufficient data · no calls"
    if key == "conversion":
        return "Insufficient data · no referrals"
    return "Insufficient data"


def coachable_reasons(agent: dict[str, Any]) -> list[dict[str, Any]]:
    reasons = []
    if agent["calls"] < 20:
        return reasons

    if agent["reviews"] >= 3 and agent["quality"] < QUALITY_TARGET:
        reasons.append({"key": "quality", "title": "Quality", "value": agent["quality"], "target": QUALITY_TARGET})
    if agent["resolution"] < RESOLUTION_TARGET:
        reasons.append({
            "key": "resolution",
            "title": "First-call resolution",
            "value": agent["resolution"],
            "target": RESOLUTION_TARGET,
        })
    if agent["responses"] >= 5 and agent["satisfaction"] < SATISFACTION_TARGET:
        reasons.append({
            "key": "satisfaction",
            "title": "Member satisfaction",
            "value": agent["satisfaction"],
            "target": SATISFACTION_TARGET,
        })
    if not any(reason["key"] in {"quality", "resolution"} for reason in reasons):
        if agent["handling_time"] > HANDLING_TARGET_MINUTES:
            reasons.append({
                "key": "handling_time",
                "title": "Handle time",
                "value": agent["handling_time"],
                "target": HANDLING_TARGET_MINUTES,
            })
    return reasons


def coaching_priority(reasons: list[dict[str, Any]]) -> str:
    core = [reason for reason in reasons if reason["key"] in {"quality", "resolution", "satisfaction"}]
    severe_core = any(reason["target"] - reason["value"] >= 10 for reason in core)
    repeated_core = sum(reason["target"] - reason["value"] >= 5 for reason in core) >= 2
    severe_handle_time = any(
        reason["key"] == "handling_time" and reason["value"] - reason["target"] >= 2
        for reason in reasons
    )
    return "urgent" if severe_core or repeated_core or severe_handle_time else "routine"
