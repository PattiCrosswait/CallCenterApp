# Call Center App — React + Vite

Raphael’s independent bake-off dashboard, converted from Streamlit for static hosting on Vercel. The original CSV dataset is unchanged: 20 fictional agents, three teams, October 5–November 29, 2026.

## Run locally

Use Node.js 22.12+ (Node 24 LTS recommended).

```sh
npm ci
npm run dev
```

Open the local URL printed by Vite. No Python server, database, account, or API key is needed.

```sh
npm test
npm run build
npm run preview
```

## Deploy to Vercel

1. Sign in to Vercel and import `PattiCrosswait/CallCenterApp`. Your GitHub connection must have repository access.
2. Deploy branch **Raphaels-CallCenterApp-Vercel**, not the repository’s default branch. When importing, select the branch through the import URL or deploy that branch from the project’s deployment controls.
3. Set the project root to the repository root, framework **Vite**, build command `npm run build`, output directory `dist`, and Node.js **24.x**.
4. Under Settings → Environments → Production, set Branch Tracking to `Raphaels-CallCenterApp-Vercel` so future updates publish this version. Verify the deployment’s branch and commit before sharing its URL.
5. Deploy and share the resulting `vercel.app` URL. If testers are asked to sign in to Vercel, review the project’s deployment protection settings and share the intended production URL.

The included `vercel.json` specifies Vite and its output. This branch is prepared for deployment; pushing to GitHub alone does not create a Vercel project.

## Features

- Summary: urgent/routine/incomplete counts, metric highlights, ranked agent queue, top five or all, and links to agent details.
- Team overview: selectable weekly metric, target line, weekly table, coaching counts, sortable agent comparison.
- Agent workspace: metrics, sample counts, weekly trends, up to three coaching priorities, insufficient-evidence messages.
- Team and inclusive date filters, reset, accessible tab keyboard navigation, responsive layout, and original dataset ZIP download.

## Metric and coaching definitions

All rates use summed numerators and denominators, not averages of percentages. Resolution = first-contact resolved / calls × 100; satisfaction = positive / responses × 100; handling = total seconds / calls / 60; quality = total review points / reviews. Missing observations invalidate the corresponding aggregate; zero denominators display N/A. Weeks start Monday, using only filtered days in partial weeks.

| Metric | Coaching threshold | Immediate (red) | Minimum evidence |
| --- | --- | --- | --- |
| Quality | <90 | <85 | 3 reviews |
| Resolution | <80% | <75% | 20 calls |
| Satisfaction | <85% | <80% | 5 responses |
| Handling time | >8 minutes | >10 minutes | 20 calls |

Other triggered priorities are yellow. Handling-time advice also requires quality ≥90 and resolution ≥80%, each with sufficient evidence. Rules compare unrounded values; order is quality, resolution, satisfaction, efficiency, limited to three. Queue sorting: urgent priority count, total priority count, then agent name. An agent with some missing evidence can still receive advice on other metrics with enough evidence. Incomplete counts can overlap coaching counts.

All data, targets, and urgency thresholds are fictional demo values. The app has no live data connection, authentication, or saved coaching notes.

## Verification and source layout

`src/model.js` contains validation, weighted calculations, weekly grouping, coaching rules, and summaries. `src/main.jsx` contains the React interface; `src/style.css` handles presentation. `data/` retains the original data and hash manifest. `public/call-center-shared-data-v1.zip` contains those same CSV files, manifest, and dataset README.

`npm test` checks data hashes, weighted arithmetic, missing data, strict urgency boundaries, evidence safeguards, filtering, weekly grouping, validation, queue counts, and parity with the original Python implementation across six scenarios. `web-tests/python-parity.json` is generated from the original Python implementation, not from the JavaScript port.

The original Python app and tests remain as reference; they are not needed for Vercel. See `STREAMLIT_REFERENCE.md` for the previous setup.
