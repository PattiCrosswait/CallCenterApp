# Call Center App implementation plan

## Goal

Provide Raphael’s working independent build by December 1, 2026 using the original scope confirmed November 30. Retain the five metrics, team/date filters, agent detail, weekly trends and transparent coaching priorities. The current shared contract on origin/main at 07c6696 supplies acceptance tests AT01–AT10.

## Technical design

Python 3.13 with Streamlit 1.67.0, pandas 3.1.2 and Altair 6.3.0. CSV input passes validation before filtering or aggregation. All views call the same metric calculator and coaching rules. UI state clears an agent excluded by a new filter. Dates are inclusive. Weeks begin Monday and partial weeks contain only selected records.

Dataset version 1.0.0 uses seed 6062026, 20 agents in teams of 7/7/6, and 56 days from October 5 through November 29. The generated 1,120 records include zero-call weekends and a sparse agent. SHA-256 hashes allow both builds to verify identical input. Shared packaging contains only the CSVs, manifest and data guide.

The team view shows summary cards, a weekly chart, coaching counts and a sortable comparison table. Agent workspace shows one agent’s evidence, weekly values and prioritized advice. A teal/white interface is an initial UX choice for review. The local Streamlit server runs on loopback port 8501.

## Validation

Run calculation and coaching fixtures for exact thresholds, weighted aggregation, incomplete evidence and invalid data. Use Streamlit AppTest to exercise filtering, reset, missing end dates, weekend results and stale agent selection. Inspect the overview and agent workspace in a browser at narrow and desktop sizes. Partner scoring and usability evaluation remain separate from these automated checks.

## Risks and mitigations

| Risk | Likelihood | Impact | Mitigation | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| Coaching based on too little evidence | Medium | High | Enforce sample-size minima and show counts | Raphael | Automated checks pass |
| Incorrect team averages | Medium | High | Weighted sums and known-result fixtures | Raphael | Automated checks pass |
| Priority communicated only by color | Medium | Medium | Text explanations and tabular chart values | Raphael | Implemented, human evaluation pending |
| Real employee data added to demo | Low | High | Commit generated fictional CSVs | Raphael | Generated files verified |
| One build silently changes shared rules | Medium | Medium | Versioned spec and hash-identifiable dataset | Raphael and Patti | Dataset ready for partner use |
