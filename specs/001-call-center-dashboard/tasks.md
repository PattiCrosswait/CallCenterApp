# Call Center App implementation tasks

- [x] Generate reproducible 20-agent, three-team, eight-week sample CSVs and manifest.
- [x] Validate identities, dates, duplicates, counts and numerator bounds.
- [x] Implement weighted metrics and Monday-based weekly aggregation.
- [x] Implement deterministic coaching with minimum sample sizes and quality safeguards.
- [x] Build team overview, filters, reset, comparisons and charts.
- [x] Build agent workspace with metrics, evidence and coaching priorities.
- [x] Package the exact sample dataset for download.
- [x] Exercise AT01–AT10 with automated calculation and real-entrypoint UI checks.
- [x] Inspect overview and agent workspace in the browser.
- [ ] Iterate on UX from Raphael’s feedback.
- [ ] Have both partners use the shared dataset, cross-test and record bake-off scores.


## React / Vite conversion
- [x] Preserve CSV bytes and downloadable dataset bundle.
- [x] Port validation, aggregation, weekly grouping, coaching, and queue rules.
- [x] Rebuild Summary, Team overview, and Agent workspace with filters and responsive styling.
- [x] Add Node tests with original-Python comparison fixtures (11 tests pass).
- [x] Build production static assets successfully.
- [x] Browser-check all tabs, team filters/reset, weekend dates, coaching colors, show-all queue, agent navigation, metric selector, weekly table, column sorting, and ZIP download.
- [x] Check narrow layout at 390px with no page overflow.
- [x] Add Vercel configuration and deployment instructions.
