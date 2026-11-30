# Shared Call Center App dataset

Version 1.0.0 contains 20 fictional agents, three teams (7 North, 7 Central, 6 South), and 56 calendar days from October 5 through November 29, 2026. Each agent has one record per day, including zero-call weekends. All names, measurements and performance profiles are generated.

Use the exact agents.csv and performance.csv in both builds. manifest.json records SHA-256 hashes so you can verify equality. Recreate the files with `python scripts/generate_data.py` using seed 6062026. The dashboard downloads these two CSVs, this guide and the manifest in one ZIP.

Columns in agents.csv are agent_id, agent_name, team_id and team_name. Daily measurements in performance.csv are date, agent_id, calls_handled, first_contact_resolved, handling_seconds, csat_positive, csat_responses, quality_points and quality_reviews. Handling seconds includes talk, hold and after-call work. Positive satisfaction responses represent ratings of 4 or 5 out of 5. Each quality review contributes up to 100 points. Every handled call is eligible for the demo resolution measure.

Compute ratios from summed numerators and denominators. A zero denominator displays N/A. Missing observations suppress the affected aggregate and coaching advice, rather than being counted as zero. A019 supplies a high-performing efficiency-coaching example. A020 intentionally has only 8 calls, 2 survey responses and 1 quality review across the full period to exercise insufficient-data behavior. Other agent profiles include quality, resolution and satisfaction priorities. Exact threshold and invalid-input cases are separate test fixtures.
