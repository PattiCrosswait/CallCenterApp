"""Local Streamlit dashboard for fictional call-center performance data."""

from __future__ import annotations

import csv
from datetime import date, timedelta
from io import StringIO
from typing import Any

import pandas as pd
import streamlit as st

from dashboard.analytics import (
    COACHING_ADVICE,
    TARGETS,
    aggregate,
    coachable_reasons,
    coaching_priority,
    insufficient_data_note,
    metric_is_sufficient,
    sum_nested,
)
from dashboard.data import AGENTS, CALL_REASONS, RECORDS, TEAMS, WEEKS
from dashboard.reports import REPORTS


MIN_DATE = WEEKS[0]["start"]
MAX_DATE = WEEKS[-1]["end"]
TEAM_BY_ID = {team["id"]: team for team in TEAMS}
METRIC_OPTIONS = {
    "Calls handled": ("calls", "number"),
    "First-call resolution": ("resolution", "percent"),
    "Member satisfaction": ("satisfaction", "percent"),
    "Quality assurance": ("quality", "percent"),
    "Average handle time": ("handling_time", "minutes"),
}


def filter_records(
    records: list[dict[str, Any]],
    team_id: str,
    employee_name: str,
    start_date: date,
    end_date: date,
    call_reason: str,
) -> list[dict[str, Any]]:
    return [
        row for row in records
        if (team_id == "all" or row["team"] == team_id)
        and (employee_name == "All employees" or row["agent"] == employee_name)
        and (call_reason == "All reasons" or row["callReason"] == call_reason)
        and start_date <= row["date"] <= end_date
    ]


def agent_stats(
    rows: list[dict[str, Any]],
    team_id: str,
    employee_name: str,
) -> list[dict[str, Any]]:
    selected_agents = [
        agent for agent in AGENTS
        if (team_id == "all" or agent["team"] == team_id)
        and (employee_name == "All employees" or agent["name"] == employee_name)
    ]
    return [
        {
            **agent,
            **aggregate([row for row in rows if row["agent"] == agent["name"]]),
        }
        for agent in selected_agents
    ]


def _format_percent(value: float) -> str:
    return f"{value:.1f}%"


def _formatted_metric(key: str, stats: dict[str, Any]) -> str:
    if not metric_is_sufficient(key, stats):
        return "Insufficient data"
    if key in {"resolution", "satisfaction", "quality", "sla", "occupancy"}:
        return _format_percent(stats[key])
    if key == "handling_time":
        return f"{stats[key]:.1f} min"
    if key == "speedToAnswer":
        return f"{stats[key]:.0f} sec"
    return f"{stats.get(key, 0):,.0f}"


def _selected_date_range() -> tuple[date, date]:
    picked = st.sidebar.date_input(
        "Date range",
        value=(MIN_DATE, MAX_DATE),
        min_value=MIN_DATE,
        max_value=MAX_DATE,
        format="MM/DD/YYYY",
    )
    if isinstance(picked, tuple):
        start = picked[0] if picked else MIN_DATE
        end = picked[-1] if len(picked) > 1 else start
    else:
        start = end = picked
    if start > end:
        start, end = end, start
    return start, end


def _week_rows(rows: list[dict[str, Any]], start_date: date, end_date: date) -> list[dict[str, Any]]:
    result = []
    for index, week in enumerate(WEEKS):
        if week["end"] < start_date or week["start"] > end_date:
            continue
        weekly = [row for row in rows if row["week"] == index]
        stats = aggregate(weekly)
        partial = start_date > week["start"] or end_date < week["end"]
        result.append({
            "Week": f"{week['full']}{' · partial' if partial else ''}",
            "stats": stats,
        })
    return result


def _render_trend(rows: list[dict[str, Any]], start_date: date, end_date: date) -> None:
    label = st.selectbox("Trend measure", list(METRIC_OPTIONS))
    key, fmt = METRIC_OPTIONS[label]
    points = []
    for point in _week_rows(rows, start_date, end_date):
        stats = point["stats"]
        value = stats[key] if metric_is_sufficient(key, stats) else None
        points.append({"Week": point["Week"], label: value})

    totals = aggregate(rows)
    st.metric(label, _formatted_metric(key, totals))
    if any(point[label] is not None for point in points):
        chart = pd.DataFrame(points).set_index("Week")
        st.line_chart(chart, y=label, height=280)
    else:
        st.info("There is not enough data in this selection to plot the trend.")
    if fmt == "percent" and key in TARGETS:
        st.caption(f"Target: {TARGETS[key]:.0f}%")
    elif key == "handling_time":
        st.caption(f"Target: ≤{TARGETS[key]:.1f} minutes")


def _render_coaching(rows: list[dict[str, Any]], team_id: str, employee_name: str) -> None:
    needs = []
    for agent in agent_stats(rows, team_id, employee_name):
        reasons = coachable_reasons(agent)
        if reasons:
            needs.append({
                "agent": agent,
                "reasons": reasons,
                "priority": coaching_priority(reasons),
            })
    needs.sort(key=lambda item: (
        item["priority"] != "urgent",
        -len(item["reasons"]),
        item["agent"]["quality"],
    ))

    urgent_count = sum(item["priority"] == "urgent" for item in needs)
    routine_count = len(needs) - urgent_count
    st.caption(f"🔴 {urgent_count} urgent · 🟡 {routine_count} routine")
    st.caption(
        "Urgent: a core metric 10+ points under target, 2+ core misses of 5+ points, "
        "or handle time 2+ minutes over target. Other qualifying misses are routine."
    )
    if not needs:
        st.success("Everyone is on track for this selection. Keep the good work going.")
        return

    for item in needs:
        agent = item["agent"]
        team = TEAM_BY_ID[agent["team"]]["name"]
        heading = f"{'🔴 URGENT' if item['priority'] == 'urgent' else '🟡 ROUTINE'} · {agent['name']} · {team}"
        panel = st.error if item["priority"] == "urgent" else st.warning
        with st.container(border=True):
            panel(heading)
            for reason in item["reasons"]:
                unit = "min" if reason["key"] == "handling_time" else "%"
                st.markdown(
                    f"**{reason['title']}: {reason['value']:.1f}{unit}** "
                    f"(target {reason['target']:.1f}{unit})"
                )
                st.write(COACHING_ADVICE[reason["key"]])


def _report_value(report: dict[str, str], totals: dict[str, Any]) -> str:
    key = report["key"]
    if key in {"sla", "satisfaction", "quality", "resolution"}:
        return _formatted_metric(key, totals)
    if key == "calls":
        return f"{totals['calls']:,} calls"
    if key == "occupancy":
        return _formatted_metric(key, totals)
    if key == "referrals":
        return f"{totals['referrals']:,} referrals"
    return "—"


def _report_details(
    title: str,
    rows: list[dict[str, Any]],
    totals: dict[str, Any],
    selected_agents: list[dict[str, Any]],
    start_date: date,
    end_date: date,
    team_id: str,
    employee_name: str,
    call_reason: str,
) -> pd.DataFrame:
    if title == "Calls by day, hour & channel":
        hours = sum_nested(rows, "callsByHour")
        return pd.DataFrame(
            [{"Breakdown": f"Channel · {name}", "Calls": count} for name, count in sum_nested(rows, "channels").items()]
            + [{"Breakdown": f"Call reason · {name}", "Calls": count} for name, count in totals["callsByReason"].items()]
            + [{"Breakdown": f"Day · {name}", "Calls": count} for name, count in sum_nested(rows, "callsByDay").items()]
            + ([{"Breakdown": f"Peak hour · {max(hours, key=hours.get)}", "Calls": max(hours.values())}] if hours else [])
        )
    if title == "Availability, occupancy & adherence":
        return pd.DataFrame([
            {
                "Employee": agent["name"],
                "Availability": _format_percent(agent["availability"]),
                "Occupancy": _format_percent(agent["occupancy"]),
                "Schedule adherence": _format_percent(agent["adherence"]),
            }
            for agent in selected_agents
        ])
    if title == "Product referrals & conversions":
        products = sum_nested(rows, "referralsByProduct")
        return pd.DataFrame(
            [{"Measure": f"Product · {name}", "Value": str(count)} for name, count in products.items()]
            + [
                {"Measure": "Total referrals", "Value": str(totals["referrals"])},
                {"Measure": "Converted to an opening", "Value": str(totals["referralsConverted"])},
                {"Measure": "Conversion rate", "Value": _formatted_metric("conversion", totals)},
            ]
        )
    if title == "Targets vs. prior period":
        day_count = (end_date - start_date).days + 1
        previous_start = start_date - timedelta(days=day_count)
        previous_end = start_date - timedelta(days=1)
        previous_rows = (
            filter_records(RECORDS, team_id, employee_name, previous_start, previous_end, call_reason)
            if previous_start >= MIN_DATE
            else []
        )
        previous = aggregate(previous_rows)
        metrics = [
            ("First-call resolution", "resolution", "80%"),
            ("Member satisfaction", "satisfaction", "85%"),
            ("Quality assurance", "quality", "90%"),
            ("Average handle time", "handling_time", "≤8.1 min"),
        ]
        comparison = []
        for label, key, target in metrics:
            current_value = _formatted_metric(key, totals)
            prior_value = _formatted_metric(key, previous) if previous_rows else "Not available"
            comparison.append({"Measure": label, "Target": target, "Current": current_value, "Prior period": prior_value})
        return pd.DataFrame(comparison)
    if title in {"Calls answered within 30 seconds", "Member satisfaction scores", "Quality-assurance review results"}:
        key = {"Calls answered within 30 seconds": "sla",
               "Member satisfaction scores": "satisfaction",
               "Quality-assurance review results": "quality"}[title]
        rows_by_week = []
        for point in _week_rows(rows, start_date, end_date):
            stats = point["stats"]
            rows_by_week.append({
                "Week": point["Week"],
                "Observations": {
                    "sla": stats["calls"],
                    "satisfaction": stats["responses"],
                    "quality": stats["reviews"],
                }[key],
                "Result": _formatted_metric(key, stats),
            })
        return pd.DataFrame(rows_by_week)
    return pd.DataFrame()


def _csv_export(rows: list[dict[str, Any]]) -> str:
    output = StringIO()
    fields = ["date", "team", "agent", "callReason", "calls", "resolved", "responses", "positive", "reviews", "qualityPoints"]
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def main() -> None:
    st.set_page_config(page_title="Northstar | Member Care", page_icon="✦", layout="wide")
    st.title("Northstar · Member Care")
    st.caption("A manager view of team performance, member outcomes, and coaching opportunities. Fictional sample data.")

    with st.sidebar:
        st.header("Dashboard filters")
        team_labels = ["All teams"] + [team["name"] for team in TEAMS]
        team_label = st.selectbox("Team", team_labels)
        team_id = "all" if team_label == "All teams" else next(
            team["id"] for team in TEAMS if team["name"] == team_label
        )
        available_agents = [
            agent["name"] for agent in AGENTS
            if team_id == "all" or agent["team"] == team_id
        ]
        employee_name = st.selectbox("Employee", ["All employees"] + available_agents)
        start_date, end_date = _selected_date_range()
        call_reason = st.selectbox("Call reason", ["All reasons"] + CALL_REASONS)
        st.divider()
        st.caption("20 agents · 3 teams · 8 weeks")

    st.session_state["team_id"] = team_id
    st.session_state["employee_name"] = employee_name
    st.session_state["call_reason"] = call_reason
    rows = filter_records(RECORDS, team_id, employee_name, start_date, end_date, call_reason)
    totals = aggregate(rows)
    selected_agents = agent_stats(rows, team_id, employee_name)

    st.caption(f"Selected period: {start_date:%b %d, %Y} – {end_date:%b %d, %Y}")
    metric_columns = st.columns(4)
    kpis = [
        ("Calls handled", "calls", f"{totals['calls']:,}"),
        ("First-call resolution", "resolution", _formatted_metric("resolution", totals)),
        ("Member satisfaction", "satisfaction", _formatted_metric("satisfaction", totals)),
        ("Quality assurance", "quality", _formatted_metric("quality", totals)),
    ]
    for column, (label, key, value) in zip(metric_columns, kpis):
        with column:
            column.metric(label, value)
            if value == "Insufficient data":
                column.caption(insufficient_data_note(key, totals))

    overview_tab, team_tab, coaching_tab, report_tab = st.tabs(
        ["Overview", "Team performance", "Coaching", "Reports"]
    )
    with overview_tab:
        chart_column, reason_column = st.columns([1.7, 1])
        with chart_column:
            st.subheader("Performance over time")
            _render_trend(rows, start_date, end_date)
        with reason_column:
            st.subheader("Calls by reason")
            reason_totals = totals["callsByReason"]
            if reason_totals:
                reason_chart = pd.DataFrame(
                    [{"Call reason": name, "Calls": count} for name, count in reason_totals.items()]
                ).set_index("Call reason")
                st.bar_chart(reason_chart, y="Calls", height=280)
            else:
                st.info("No calls match the selected filters.")
        st.download_button(
            "Download filtered calls (CSV)",
            data=_csv_export(rows),
            file_name="northstar-filtered-calls.csv",
            mime="text/csv",
        )

    with team_tab:
        st.subheader("Team scorecard")
        visible_teams = [team for team in TEAMS if team_id == "all" or team["id"] == team_id]
        columns = st.columns(max(1, len(visible_teams)))
        for column, team in zip(columns, visible_teams):
            team_rows = [row for row in rows if row["team"] == team["id"]]
            stats = aggregate(team_rows)
            team_agents = [agent for agent in selected_agents if agent["team"] == team["id"]]
            with column:
                st.markdown(f"### {team['name']}")
                st.caption(f"Led by {team['lead']} · {len(team_agents)} agents")
                st.metric("Calls", f"{stats['calls']:,}")
                st.metric("Resolution", _formatted_metric("resolution", stats))
                st.metric("Satisfaction", _formatted_metric("satisfaction", stats))
                st.metric("QA quality", _formatted_metric("quality", stats))
                if stats["calls"]:
                    st.caption("Averages are weighted by calls or observations.")
                else:
                    st.caption("No calls match the selected filters.")

        st.subheader("Employee scorecard")
        employee_table = [
            {
                "Employee": agent["name"],
                "Team": TEAM_BY_ID[agent["team"]]["name"],
                "Calls": agent["calls"],
                "Resolution": _formatted_metric("resolution", agent),
                "Satisfaction": _formatted_metric("satisfaction", agent),
                "Quality": _formatted_metric("quality", agent),
                "Handle time": _formatted_metric("handling_time", agent),
            }
            for agent in selected_agents
        ]
        st.dataframe(pd.DataFrame(employee_table), hide_index=True, width="stretch")

    with coaching_tab:
        st.subheader("Coaching opportunities")
        _render_coaching(rows, team_id, employee_name)

    with report_tab:
        st.subheader("Sample reports")
        st.caption(f"{len(REPORTS)} reports · one per reporting category")
        cards = st.columns(3)
        for index, report in enumerate(REPORTS):
            with cards[index % len(cards)]:
                with st.container(border=True):
                    st.caption(report["category"])
                    st.markdown(f"**{report['title']}**")
                    st.caption(report["description"])
                    st.write(_report_value(report, totals))

        selected_title = st.selectbox("Report details", [report["title"] for report in REPORTS])
        report = next(report for report in REPORTS if report["title"] == selected_title)
        st.markdown(f"#### {report['title']}")
        st.caption(f"{report['category']} · {report['description']}")
        details = _report_details(
            selected_title,
            rows,
            totals,
            selected_agents,
            start_date,
            end_date,
            team_id,
            employee_name,
            call_reason,
        )
        if not details.empty:
            st.dataframe(details, hide_index=True, width="stretch")
        else:
            st.info("No detail is available for this selection.")


if __name__ == "__main__":
    main()
