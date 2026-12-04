"""Load the call-center dashboard dataset from the repository's data directory."""

import csv
from datetime import date, timedelta
from pathlib import Path
from typing import Any


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CALL_REASONS = ["Not recorded"]
DAY_KEYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

ADDITIVE_KEYS = [
    "calls", "inbound", "outbound", "resolved", "handlingSeconds", "positive", "responses",
    "qualityPoints", "reviews", "slaAnswered", "abandoned", "complaints", "referrals",
    "referralsConverted", "fraudCalls", "attemptedFraud", "authenticationFailures",
    "complianceExceptions", "repeatContacts",
]
NESTED_KEYS = ["callsByHour", "channels", "complaintCategories", "referralsByProduct", "repeatReasons"]
MEAN_KEYS = ["speedToAnswer", "availability", "occupancy", "adherence", "afterCallWork"]


def _read_csv(filename: str, required_fields: set[str]) -> list[dict[str, str]]:
    path = DATA_DIR / filename
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing_fields = required_fields - set(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(f"{path} is missing required columns: {', '.join(sorted(missing_fields))}")
        return list(reader)


def _load_agents() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    source_agents = _read_csv("agents.csv", {"agent_id", "agent_name", "team_id", "team_name"})
    agents_by_id: dict[str, dict[str, Any]] = {}
    teams_by_id: dict[str, dict[str, Any]] = {}

    for row in source_agents:
        agent_id = row["agent_id"]
        team_id = row["team_id"]
        if agent_id in agents_by_id:
            raise ValueError(f"Duplicate agent_id in agents.csv: {agent_id}")

        agents_by_id[agent_id] = {"id": agent_id, "name": row["agent_name"], "team": team_id}
        teams_by_id.setdefault(
            team_id,
            {"id": team_id, "name": row["team_name"], "lead": "Not provided"},
        )

    return list(agents_by_id.values()), list(teams_by_id.values())


def _build_weeks(record_dates: list[date]) -> tuple[list[dict[str, Any]], dict[date, int]]:
    first_day = min(record_dates)
    last_day = max(record_dates)
    week_start = first_day - timedelta(days=first_day.weekday())
    weeks = []
    week_indexes = {}

    while week_start <= last_day:
        week_end = week_start + timedelta(days=6)
        start_label = f"{week_start:%b} {week_start.day}"
        if week_start.month == week_end.month:
            full_label = f"{start_label}–{week_end.day}"
        else:
            full_label = f"{start_label}–{week_end:%b} {week_end.day}"
        week_index = len(weeks)
        weeks.append({
            "label": start_label,
            "full": full_label,
            "start": week_start,
            "end": week_end,
        })
        for day_offset in range(7):
            week_indexes[week_start + timedelta(days=day_offset)] = week_index
        week_start += timedelta(days=7)

    return weeks, week_indexes


def _load_records(agents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    agents_by_id = {agent["id"]: agent for agent in agents}
    source_records = _read_csv(
        "performance.csv",
        {
            "date", "agent_id", "calls_handled", "first_contact_resolved", "handling_seconds",
            "csat_positive", "csat_responses", "quality_points", "quality_reviews",
        },
    )
    parsed_rows = [
        (date.fromisoformat(row["date"]), row)
        for row in source_records
    ]
    weeks, week_indexes = _build_weeks([day for day, _ in parsed_rows])
    records = []

    for record_date, row in parsed_rows:
        agent_id = row["agent_id"]
        if agent_id not in agents_by_id:
            raise ValueError(f"Unknown agent_id in performance.csv: {agent_id}")
        agent = agents_by_id[agent_id]
        calls = int(row["calls_handled"])
        record: dict[str, Any] = {
            **{key: 0 for key in ADDITIVE_KEYS},
            **{key: 0.0 for key in MEAN_KEYS},
            **{key: {} for key in NESTED_KEYS},
            "agentId": agent_id,
            "agent": agent["name"],
            "team": agent["team"],
            "week": week_indexes[record_date],
            "date": record_date,
            "callReason": CALL_REASONS[0],
            "calls": calls,
            "resolved": int(row["first_contact_resolved"]),
            "handlingSeconds": int(row["handling_seconds"]),
            "positive": int(row["csat_positive"]),
            "responses": int(row["csat_responses"]),
            "qualityPoints": int(row["quality_points"]),
            "reviews": int(row["quality_reviews"]),
            "callsByDay": {day: calls if index == record_date.weekday() else 0 for index, day in enumerate(DAY_KEYS)},
            "callsByReason": {CALL_REASONS[0]: calls} if calls else {},
        }
        records.append(record)

    return weeks, records


AGENTS, TEAMS = _load_agents()
WEEKS, RECORDS = _load_records(AGENTS)
