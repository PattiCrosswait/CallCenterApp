# Call Center App dashboard

**Feature** 001 · **Status** Original scope confirmed by Raphael on November 30, 2026

A call center manager can compare team and agent performance, investigate a weekly trend, and choose a coaching focus using fictional data. The [bake-off contract](../../Documents/Call%20Center%20App%20Contract.docx) defines the shared tests and scoring. The [reporting and governance document](../../Documents/Call%20Center%20Spec.docx) records additional credit union reporting ideas for discussion.

## Manager workflows

1. **Review performance (P1).** Open the dashboard on the shared dataset of 20 fictional agents, three teams and eight weeks. See calls handled, first-contact resolution, customer satisfaction, average handling time and quality review score.
2. **Compare agents (P1).** Choose a team and an inclusive date range. Every summary, comparison row, trend and coaching suggestion reflects that selection.
3. **Select a coaching priority (P1).** Open an agent to see the measured value, fictional target and reason for each suggestion. Insufficient observations suppress the corresponding advice.
4. **Inspect a trend (P2).** Review weekly results for an individual agent and reconcile them to the selected period.

## Calculation and coaching rules

Compute rates from summed numerators and denominators. Display rates, quality and minutes to one decimal place and apply thresholds before rounding. Zero denominators display N/A.

| Measure | Calculation | Coaching condition |
| --- | --- | --- |
| Calls handled | Sum of handled calls | Context only |
| Quality | Total quality points / review count | Below 90 out of 100 with at least 3 reviews |
| Resolution | Resolved on first contact / calls handled | Below 80% with at least 20 calls |
| Satisfaction | Positive ratings / responses | Below 85% with at least 5 responses |
| Handling time | Total handling seconds / calls handled / 60 | Above 8 minutes with at least 20 calls, and sufficient evidence that quality and resolution meet target |

Show up to three priorities in table order, starting with quality. With sufficient data and no triggers, show “Maintain current performance.” With incomplete evidence and no triggers, explain that the assessment is incomplete.

## Acceptance and boundaries

Use contract tests AT01 through AT10 for both builds. Include weighted aggregation, exact-target values, insufficient observations, invalid rows, empty results and changing teams while viewing an agent. For example, 8 of 10 and 45 of 90 calls resolved together yield 53.0%. A manager should be able to filter, compare, inspect a trend and explain one coaching suggestion.

Use the same generated CSVs for both builds. Login, live integrations, real employee data and saved coaching notes are outside this first version. The original scope is confirmed for this build. Dataset version 1.0.0 covers October 5 through November 29, 2026, with team sizes 7, 7 and 6. The manifest records file hashes for partner verification.


## Manager summary and coaching urgency

Added at Raphael’s request on November 30, 2026. Summary sits alongside Team overview and Agent workspace and uses the same active team/date filters. It shows counts of agents needing immediate or routine coaching, incomplete evidence, metric focus counts, and an agent queue ordered by number of urgent issues, then total priorities, then name. A manager can expand the queue beyond its first five agents.

Routine priorities are yellow. Immediate priorities are red with a text label. Initial fictional urgency thresholds are quality below 85/100, resolution below 75%, satisfaction below 80%, and handling time above 10 minutes. Exact urgency thresholds remain routine. Existing target triggers, sample-size requirements and handling-time safeguards still apply. Raphael can revise these urgency settings after UX review.


## React / Vercel conversion — December 6, 2026

The separate `Raphaels-CallCenterApp-Vercel` branch provides the same dashboard in React and Vite. CSV bytes, metric formulas, evidence requirements, priority ordering, urgency thresholds, weekly boundaries, and queue ranking remain unchanged. The dashboard runs in the browser with no backend. Dataset download must contain the unchanged source files. All three views, inclusive filters, reset, comparison sorting, metric help, weekly tables, and incomplete-data states remain available. Agent names and Summary cards additionally link directly to Agent workspace. Date-range validation and keyboard tab navigation are required. Static build output is `dist/`; Vercel uses the repository root.

Acceptance: dataset SHA256 hashes match the original manifest; JavaScript metrics and coaching match Python across whole-period, team-only, partial-week, weekend-only, empty-team, and single-day scenarios; production build succeeds; browser review confirms filters, three tabs, coaching colors, and narrow layout.
