"""Deterministic sample data for the Northstar member-care dashboard."""

from datetime import date, timedelta
from math import floor
from typing import Any, Sequence


TEAMS = [
    {"id": "harbor", "name": "Harbor Team", "lead": "Sofia Ramirez", "color": "teal"},
    {"id": "grove", "name": "Grove Team", "lead": "Andre Brooks", "color": "violet"},
    {"id": "summit", "name": "Summit Team", "lead": "Mei Tanaka", "color": "amber"},
]

CALL_REASONS = ["Balances", "Transfers", "Cards", "Loans", "Fraud", "Online banking"]

AGENTS = [
    {"name": "Avery Brooks", "team": "harbor", "resolution": 87, "satisfaction": 91, "quality": 94, "handle": 7.5},
    {"name": "Jordan Ellis", "team": "harbor", "resolution": 83, "satisfaction": 88, "quality": 91, "handle": 7.9},
    {"name": "Riley Morgan", "team": "harbor", "resolution": 78, "satisfaction": 83, "quality": 88, "handle": 8.5},
    {"name": "Cameron Price", "team": "harbor", "resolution": 85, "satisfaction": 90, "quality": 93, "handle": 7.7},
    {"name": "Taylor Nguyen", "team": "harbor", "resolution": 81, "satisfaction": 86, "quality": 90, "handle": 8.0},
    {"name": "Elliot James", "team": "harbor", "resolution": 73, "satisfaction": 79, "quality": 85, "handle": 9.1},
    {"name": "Quinn Patel", "team": "harbor", "resolution": 89, "satisfaction": 93, "quality": 96, "handle": 7.3},
    {"name": "Skyler Reed", "team": "grove", "resolution": 84, "satisfaction": 88, "quality": 92, "handle": 7.8},
    {"name": "Drew Foster", "team": "grove", "resolution": 76, "satisfaction": 82, "quality": 87, "handle": 8.7},
    {"name": "Emerson Cole", "team": "grove", "resolution": 86, "satisfaction": 92, "quality": 94, "handle": 7.6},
    {"name": "Logan Kim", "team": "grove", "resolution": 80, "satisfaction": 85, "quality": 89, "handle": 8.2},
    {"name": "Sage Bennett", "team": "grove", "resolution": 88, "satisfaction": 90, "quality": 95, "handle": 7.4},
    {"name": "Reese Okafor", "team": "grove", "resolution": 72, "satisfaction": 78, "quality": 84, "handle": 9.3},
    {"name": "Finley Park", "team": "grove", "resolution": 82, "satisfaction": 87, "quality": 91, "handle": 8.0},
    {"name": "Rowan Silva", "team": "summit", "resolution": 85, "satisfaction": 91, "quality": 93, "handle": 7.7},
    {"name": "Harper Diaz", "team": "summit", "resolution": 79, "satisfaction": 84, "quality": 89, "handle": 8.3},
    {"name": "Micah Turner", "team": "summit", "resolution": 90, "satisfaction": 94, "quality": 97, "handle": 7.2},
    {"name": "Dakota Shah", "team": "summit", "resolution": 77, "satisfaction": 81, "quality": 86, "handle": 8.9},
    {"name": "Parker Wells", "team": "summit", "resolution": 83, "satisfaction": 89, "quality": 92, "handle": 7.9},
    {"name": "Amari Johnson", "team": "summit", "resolution": 87, "satisfaction": 92, "quality": 95, "handle": 7.5},
]

WEEKS = [
    {"label": "Oct 5", "full": "Oct 5–11", "start": date(2026, 10, 5), "end": date(2026, 10, 11)},
    {"label": "Oct 12", "full": "Oct 12–18", "start": date(2026, 10, 12), "end": date(2026, 10, 18)},
    {"label": "Oct 19", "full": "Oct 19–25", "start": date(2026, 10, 19), "end": date(2026, 10, 25)},
    {"label": "Oct 26", "full": "Oct 26–Nov 1", "start": date(2026, 10, 26), "end": date(2026, 11, 1)},
    {"label": "Nov 2", "full": "Nov 2–8", "start": date(2026, 11, 2), "end": date(2026, 11, 8)},
    {"label": "Nov 9", "full": "Nov 9–15", "start": date(2026, 11, 9), "end": date(2026, 11, 15)},
    {"label": "Nov 16", "full": "Nov 16–22", "start": date(2026, 11, 16), "end": date(2026, 11, 22)},
    {"label": "Nov 23", "full": "Nov 23–29", "start": date(2026, 11, 23), "end": date(2026, 11, 29)},
]

DAY_KEYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_WEIGHTS = [0.16, 0.16, 0.17, 0.16, 0.14, 0.12, 0.09]
HOUR_KEYS = ["08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00"]
HOUR_WEIGHTS = [0.045, 0.075, 0.105, 0.12, 0.13, 0.14, 0.12, 0.11, 0.09, 0.065]

ADDITIVE_KEYS = [
    "calls", "inbound", "outbound", "resolved", "handlingSeconds", "positive", "responses",
    "qualityPoints", "reviews", "slaAnswered", "abandoned", "complaints", "referrals",
    "referralsConverted", "fraudCalls", "attemptedFraud", "authenticationFailures",
    "complianceExceptions", "repeatContacts",
]
NESTED_KEYS = ["callsByHour", "channels", "complaintCategories", "referralsByProduct", "repeatReasons"]
MEAN_KEYS = ["speedToAnswer", "availability", "occupancy", "adherence", "afterCallWork"]


def _round(value: float) -> int:
    return floor(value + 0.5)


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return min(maximum, max(minimum, value))


def _jitter(agent_index: int, week_index: int, salt: int, spread: float) -> float:
    return (agent_index * 7 + week_index * 11 + salt * 13) % (spread * 2 + 1) - spread


def _distribute(total: int, keys: Sequence[str], weights: Sequence[float], offset: int) -> dict[str, int]:
    values = [floor(total * weight) for weight in weights]
    remainder = total - sum(values)
    for index in range(remainder):
        values[(offset + index) % len(values)] += 1
    return dict(zip(keys, values))


def _split_integer(total: int, keys: Sequence[str], weights: Sequence[float], offset: int) -> list[int]:
    raw = [total * weight for weight in weights]
    values = [floor(value) for value in raw]
    start_index = offset % len(keys)
    remainder_order = sorted(
        range(len(keys)),
        key=lambda index: (-(raw[index] - values[index]), (index - start_index) % len(keys)),
    )
    remainder = total - sum(values)
    index = 0
    while remainder > 0:
        values[remainder_order[index % len(remainder_order)]] += 1
        remainder -= 1
        index += 1

    removal_index = len(remainder_order) - 1
    while remainder < 0:
        index = remainder_order[removal_index]
        if values[index] > 0:
            values[index] -= 1
            remainder += 1
        removal_index = (removal_index - 1) % len(remainder_order)
    return values


def _split_object(
    values: dict[str, int], weights: Sequence[float], offset: int, part_index: int
) -> dict[str, int]:
    return {
        key: _split_integer(count, CALL_REASONS, weights, offset)[part_index]
        for key, count in values.items()
    }


def _weekly_record(agent: dict[str, Any], agent_index: int, week_index: int) -> dict[str, Any]:
    calls = 68 + ((agent_index * 13 + week_index * 9) % 38)
    resolved_rate = _clamp(agent["resolution"] + _jitter(agent_index, week_index, 1, 3), 60, 98)
    satisfaction_rate = _clamp(agent["satisfaction"] + _jitter(agent_index, week_index, 2, 3), 60, 99)
    quality_rate = _clamp(agent["quality"] + _jitter(agent_index, week_index, 3, 2), 65, 99)
    responses = _round(calls * (0.13 + ((agent_index + week_index) % 4) * 0.01))
    reviews = 4 + ((agent_index + week_index) % 5)
    outbound = _round(calls * (0.06 + ((agent_index + week_index * 2) % 5) * 0.01))
    speed_to_answer = 17 + ((agent_index * 9 + week_index * 7) % 37)
    sla_rate = _clamp(95 - speed_to_answer * 0.45 + _jitter(agent_index, week_index, 4, 2), 65, 96)
    complaints = (agent_index * 3 + week_index * 2) % 4
    referrals = _round(calls * (0.045 + ((agent_index + week_index) % 4) * 0.008))
    fraud_calls = (agent_index + week_index * 2) % 6

    return {
        "agentId": f"A{agent_index + 101:03}",
        "agent": agent["name"],
        "team": agent["team"],
        "week": week_index,
        "calls": calls,
        "inbound": calls - outbound,
        "outbound": outbound,
        "callsByDay": _distribute(calls, DAY_KEYS, DAY_WEIGHTS, agent_index + week_index),
        "callsByHour": _distribute(calls, HOUR_KEYS, HOUR_WEIGHTS, agent_index + week_index),
        "channels": _distribute(calls, ["Phone", "Scheduled callback", "Secure chat"], [0.74, 0.17, 0.09], agent_index + week_index),
        "resolved": _round(calls * resolved_rate / 100),
        "handlingSeconds": _round(calls * (agent["handle"] + _jitter(agent_index, week_index, 5, 0.4)) * 60),
        "positive": _round(responses * satisfaction_rate / 100),
        "responses": responses,
        "qualityPoints": _round(reviews * quality_rate),
        "reviews": reviews,
        "speedToAnswer": speed_to_answer,
        "slaAnswered": _round(calls * sla_rate / 100),
        "abandoned": max(0, _round(calls * (0.025 + ((agent_index + week_index) % 4) * 0.008))),
        "availability": _clamp(95 + _jitter(agent_index, week_index, 6, 3), 84, 100),
        "occupancy": _clamp(82 + ((agent_index * 3 + week_index * 5) % 15), 70, 98),
        "adherence": _clamp(93 + _jitter(agent_index, week_index, 7, 5), 78, 100),
        "afterCallWork": 1.7 + ((agent_index * 2 + week_index) % 14) / 10,
        "complaints": complaints,
        "complaintCategories": {
            "Card services": (agent_index + week_index) % 2 if complaints > 0 else 0,
            "Online banking": 1 if complaints > 1 else 0,
            "Account servicing": 1 if complaints > 2 else 0,
        },
        "referrals": referrals,
        "referralsConverted": _round(referrals * (0.24 + ((agent_index + week_index) % 5) * 0.07)),
        "referralsByProduct": _distribute(
            referrals, ["Loans", "Credit cards", "Deposits", "Insurance"], [0.36, 0.28, 0.24, 0.12], agent_index + week_index
        ),
        "fraudCalls": fraud_calls,
        "attemptedFraud": _round(fraud_calls * (0.15 + ((agent_index + week_index) % 3) * 0.08)),
        "authenticationFailures": (agent_index * 2 + week_index) % 5,
        "complianceExceptions": 1 if (agent_index + week_index * 3) % 3 == 0 else 0,
        "repeatContacts": _round(calls * (0.045 + ((agent_index + week_index) % 5) * 0.008)),
        "repeatReasons": {
            "Pending follow-up": (agent_index + week_index) % 3,
            "Issue not resolved": (agent_index * 2 + week_index) % 3,
            "Member clarification": (agent_index + week_index * 2) % 4,
        },
    }


def create_records() -> list[dict[str, Any]]:
    """Build exact daily/call-reason slices from deterministic weekly samples."""
    records: list[dict[str, Any]] = []
    reason_weights = [0.22, 0.16, 0.19, 0.12, 0.11, 0.20]

    for agent_index, agent in enumerate(AGENTS):
        for week_index, week in enumerate(WEEKS):
            source = _weekly_record(agent, agent_index, week_index)
            weekly_calls = source["calls"]
            day_counts = source["callsByDay"]
            day_weights = [day_counts[day] / weekly_calls for day in DAY_KEYS]
            record_index = agent_index * len(WEEKS) + week_index

            for day_index, day in enumerate(DAY_KEYS):
                daily_calls = day_counts[day]
                if daily_calls == 0:
                    continue
                day_start = week["start"] + timedelta(days=day_index)
                daily: dict[str, Any] = {
                    key: daily_calls if key == "calls" else _split_integer(
                        source[key], DAY_KEYS, day_weights, record_index
                    )[day_index]
                    for key in ADDITIVE_KEYS
                }
                daily["callsByDay"] = {name: daily_calls if name == day else 0 for name in DAY_KEYS}
                for key in NESTED_KEYS:
                    daily[key] = {
                        name: _split_integer(count, DAY_KEYS, day_weights, record_index)[day_index]
                        for name, count in source[key].items()
                    }

                calls_by_reason = _distribute(daily_calls, CALL_REASONS, reason_weights, record_index + day_index)
                counts = list(calls_by_reason.values())
                actual_weights = [count / daily_calls for count in counts]

                for reason_index, reason in enumerate(CALL_REASONS):
                    reason_calls = counts[reason_index]
                    if reason_calls == 0:
                        continue
                    row: dict[str, Any] = {
                        "agentId": source["agentId"],
                        "agent": source["agent"],
                        "team": source["team"],
                        "week": week_index,
                        "date": day_start,
                        "callReason": reason,
                    }
                    for key in ADDITIVE_KEYS:
                        row[key] = reason_calls if key == "calls" else _split_integer(
                            daily[key], CALL_REASONS, actual_weights, record_index + day_index
                        )[reason_index]
                    row["callsByDay"] = _split_object(
                        daily["callsByDay"], actual_weights, record_index + day_index, reason_index
                    )
                    for key in NESTED_KEYS:
                        row[key] = _split_object(
                            daily[key], actual_weights, record_index + day_index, reason_index
                        )
                    for key in MEAN_KEYS:
                        row[key] = source[key]
                    row["callsByReason"] = {reason: reason_calls}
                    records.append(row)

    return records


RECORDS = create_records()
