"""Call Center App — Raphael's independent bake-off dashboard."""
from html import escape
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import altair as alt
import pandas as pd
import streamlit as st

from call_center.coaching import assess
from call_center.data import DataValidationError, filter_records, load_data
from call_center.metrics import calculate, display, weekly_metrics

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Call Center App', page_icon='◈', layout='wide')
st.markdown('''<style>
.block-container {padding-top:4rem; padding-bottom:3rem; padding-left:2rem; padding-right:2rem; max-width:1500px;}
h1 {letter-spacing:-.035em; font-weight:700 !important;}
h2, h3 {letter-spacing:-.02em;}
[data-testid="stSidebar"] {border-right:1px solid #e0e6e9;}
[data-testid="stMetric"] {background:white; border:1px solid #dfe6e9; border-radius:12px; padding:18px 20px;}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums;}
[data-testid="stMetricLabel"] {color:#4b606b;}
[data-testid="stTabs"] button {font-size:16px;}
.eyebrow {font-size:14px; font-weight:600; color:#087f73; margin:0 0 4px;}
.subtitle {color:#536975; font-size:16px; margin:0 0 22px;}
.agent-heading {font-size:25px; font-weight:650; margin:2px 0;}
.st-key-team_metrics [data-testid="stHorizontalBlock"], .st-key-agent_metrics [data-testid="stHorizontalBlock"] {flex-wrap:wrap !important;}
.st-key-team_metrics [data-testid="stColumn"], .st-key-agent_metrics [data-testid="stColumn"] {flex:1 1 170px !important; min-width:170px !important;}
@media (max-width:1100px) {
  [data-testid="stTabPanel"] > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {flex-wrap:wrap !important;}
  [data-testid="stTabPanel"] > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {flex:1 1 320px !important; min-width:min(320px,100%) !important;}
}
.coaching-card.routine {background:#fff9e6; border-color:#ecd681; border-left-color:#c29200;}
.coaching-card.urgent {background:#fff1f0; border-color:#edaaa6; border-left-color:#c42b27;}
.coaching-card .urgency {font-size:14px; font-weight:700; color:#775700; margin-bottom:6px;}
.coaching-card.urgent .urgency {color:#a51e1a;}
.coaching-card {padding:17px 18px; border:1px solid #dce5e8; border-left:4px solid #087f73; background:#fff; border-radius:8px; margin:12px 0;}
.coaching-card h4 {font-size:17px; margin:0 0 8px; color:#172b35;}
.coaching-card p {font-size:15px; margin:6px 0; color:#374f5b;}
.coaching-card .evidence {font-size:14px; color:#586d77;}
</style>''', unsafe_allow_html=True)

try:
    roster, daily = load_data(ROOT / 'data')
except DataValidationError as error:
    st.title('Call Center App')
    st.error(str(error))
    st.info('Correct the data files and reload the app. The data folder is beside app.py.')
    st.stop()

if daily.empty:
    st.title('Call Center App')
    st.info('No data for this selection. The performance file contains no records.')
    st.stop()

ALL_TEAMS = sorted(daily.team_name.unique())
MIN_DATE, MAX_DATE = daily.date.min().date(), daily.date.max().date()

def reset_filters():
    st.session_state['teams'] = ALL_TEAMS
    st.session_state['dates'] = (MIN_DATE, MAX_DATE)


def bundle_data():
    output = BytesIO()
    with ZipFile(output, 'w') as bundle:
        for name in ('agents.csv', 'performance.csv', 'manifest.json', 'README.md'):
            bundle.write(ROOT / 'data' / name, name)
    return output.getvalue()


with st.sidebar:
    st.markdown('### Call Center App')
    st.caption('Manager workspace')
    st.divider()
    st.markdown('#### View performance')
    selected_teams = st.multiselect('Teams', ALL_TEAMS, default=ALL_TEAMS, key='teams')
    selected_dates = st.date_input('Date range', value=(MIN_DATE, MAX_DATE),
                                   min_value=MIN_DATE, max_value=MAX_DATE, key='dates',
                                   format='MM/DD/YYYY')
    st.button('Reset filters', on_click=reset_filters, use_container_width=True)
    st.divider()
    st.markdown('#### Demo dataset')
    st.caption('20 fictional agents · 3 teams · 8 weeks')
    st.caption('October 5 – November 29, 2026')
    st.caption('All data and coaching targets are fictional sample values.')
    st.download_button('Download shared dataset', bundle_data(), file_name='call-center-shared-data-v1.zip',
                        mime='application/zip', use_container_width=True)
    with st.expander('How coaching works'):
        st.write('Priorities follow quality, resolution, satisfaction, then efficiency. Speed advice requires quality and resolution to meet target.')
        st.write('Minimum evidence: 20 calls, 5 survey responses, or 3 quality reviews for the relevant measure.')

st.markdown('<p class="eyebrow">PERFORMANCE & COACHING</p>', unsafe_allow_html=True)
st.title('Team performance')
if len(selected_dates) != 2:
    st.info('Choose an end date to complete the date range.')
    st.stop()
start, end = selected_dates
filtered = filter_records(daily, selected_teams, start, end)
team_label = 'All teams' if len(selected_teams) == len(ALL_TEAMS) else ', '.join(selected_teams)
st.markdown(f'<p class="subtitle">{escape(team_label or "No teams selected")} · {start:%b %d} – {end:%b %d, %Y} · Fictional sample data</p>', unsafe_allow_html=True)
if filtered.empty:
    st.info('No data for this selection. Choose a team or reset the filters.')
    st.session_state.pop('agent_id', None)
    st.stop()


def metric_cards(values, key):
    cards = [
        ('Calls handled', f'{values.calls:,}', 'Call volume for the active selection.'),
        ('Resolution', display(values.resolution, '%'), 'First-contact resolution: resolved on first contact ÷ calls handled. Sample target ≥80%.'),
        ('Satisfaction', display(values.satisfaction, '%'), f'Positive responses ÷ all responses. {values.responses:,} responses. Sample target ≥85%.'),
        ('Handling time', display(values.handling, ' min'), 'Talk + hold + after-call time ÷ calls handled. Sample target ≤8 min.'),
        ('Quality score', display(values.quality, '/100'), f'Total review points ÷ reviews. {values.reviews:,} reviews. Sample target ≥90.'),
    ]
    with st.container(key=key):
        for column, (label, value, help_text) in zip(st.columns(5), cards):
            column.metric(label, value, help=help_text)


metric_cards(calculate(filtered), 'team_metrics')
st.write('')
summary_rows = []
assessments = []
agent_assessments = {}
for agent_id, records in filtered.groupby('agent_id', sort=True):
    values = calculate(records)
    result = assess(values)
    assessments.append(result)
    agent_assessments[agent_id] = result
    summary_rows.append({'Agent ID': agent_id, 'Agent': records.agent_name.iloc[0],
                         'Team': records.team_name.iloc[0], 'Calls': values.calls,
                         'Resolution (%)': values.resolution, 'Satisfaction (%)': values.satisfaction,
                         'Handling (min)': values.handling, 'Quality': values.quality,
                         'Responses': values.responses, 'Reviews': values.reviews,
                         'Focus': result.priorities[0].title if result.priorities else result.status,
                         'Coaching': 'Immediate coaching' if any(p.urgent for p in result.priorities) else ('Coaching recommended' if result.priorities else 'No current priority'),
                         'Priority count': len(result.priorities)})
agent_summary = pd.DataFrame(summary_rows)

CHART_METRICS = {'Calls handled': (None, 'Calls'), 'Resolution (%)': (80, '% resolved'),
                 'Satisfaction (%)': (85, '% satisfied'), 'Handling time (min)': (8, 'Minutes'),
                 'Quality score': (90, 'Score out of 100')}


def trend_chart(records, metric, key):
    weeks = weekly_metrics(records)
    target, axis_title = CHART_METRICS[metric]
    scale = alt.Scale(domain=[0, 100]) if metric in ('Resolution (%)', 'Satisfaction (%)', 'Quality score') else alt.Scale(zero=True)
    line = alt.Chart(weeks).mark_line(color='#087f73', point=alt.OverlayMarkDef(filled=True, size=65, color='#087f73'), strokeWidth=3).encode(
        x=alt.X('Week:T', title=None, axis=alt.Axis(format='%b %d', labelAngle=0)),
        y=alt.Y(f'{metric}:Q', title=axis_title, scale=scale),
        tooltip=[alt.Tooltip('Week:T', format='%b %d, %Y', title='Week beginning'),
                 alt.Tooltip(f'{metric}:Q', format='.1f'), 'Calls handled:Q', 'Survey responses:Q', 'Quality reviews:Q'])
    chart = line
    if target is not None:
        rule = alt.Chart(pd.DataFrame({'target': [target]})).mark_rule(color='#b66b22', strokeDash=[5, 5]).encode(y='target:Q')
        chart = line + rule
    chart = chart.properties(height=265).configure_view(stroke=None).configure_axis(
        gridColor='#e8edef', labelColor='#526975', titleColor='#526975', labelFontSize=12, titleFontSize=12)
    st.altair_chart(chart, use_container_width=True, key=key)
    st.caption('Weeks begin Monday. Edge weeks include only the selected days. ' +
               ('Dashed line shows the fictional sample target.' if target is not None else 'Calls are summed within each week.'))
    with st.expander('View weekly values'):
        st.dataframe(weeks, hide_index=True, use_container_width=True,
                     column_config={'Week': st.column_config.DateColumn(format='MM/DD/YYYY')})


def coaching_card(priority, heading=None):
    severity = 'urgent' if priority.urgent else 'routine'
    st.markdown(
        f'<div class="coaching-card {severity}"><p class="urgency">{escape(priority.urgency)}</p>'
        f'<h4>{escape(heading or priority.title)}</h4><p class="evidence">{escape(priority.evidence)}</p>'
        f'<p>{escape(priority.action)}</p></div>', unsafe_allow_html=True)


def urgency_legend():
    st.caption('Yellow · Coaching recommended    |    Red · Immediate coaching')
    with st.expander('Urgency thresholds'):
        st.write('Red flags use fictional demo thresholds: quality below 85/100, resolution below 75%, '
                 'satisfaction below 80%, or handling time above 10 minutes. Other triggered priorities are yellow.')
        st.write('Sample-size requirements still apply. Handling-time advice requires quality and resolution '
                 'to meet their targets. These flags identify where a manager should review the evidence first.')


summary, overview, workspace = st.tabs(['Summary', 'Team overview', 'Agent workspace'])
with summary:
    st.subheader('Where to focus')
    st.caption('Highlights reflect the selected teams and dates. Agents with urgent coaching appear first.')
    immediate = int(agent_summary.Coaching.eq('Immediate coaching').sum())
    routine = int(agent_summary.Coaching.eq('Coaching recommended').sum())
    incomplete = sum(bool(result.insufficient) for result in assessments)
    urgent_col, routine_col, evidence_col = st.columns(3)
    urgent_col.markdown(f'### {immediate} immediate')
    urgent_col.write('agents to prioritize for coaching')
    routine_col.markdown(f'### {routine} routine')
    routine_col.write('agents with yellow coaching priorities')
    evidence_col.markdown(f'### {incomplete} incomplete')
    evidence_col.write('agents with insufficient evidence for one or more metrics')
    urgency_legend()
    metric_column, agent_column = st.columns([1, 1.4], gap='large')
    with metric_column:
        st.subheader('Metric focus')
        pooled = calculate(filtered)
        metric_groups = [
            ('Accuracy & communication', 'Quality', pooled.quality, '/100', '≥90/100'),
            ('Issue resolution', 'Resolution', pooled.resolution, '%', '≥80%'),
            ('Customer communication', 'Satisfaction', pooled.satisfaction, '%', '≥85%'),
            ('Workflow efficiency', 'Handling time', pooled.handling, ' min', '≤8 min'),
        ]
        highlights = []
        for focus, label, value, suffix, target in metric_groups:
            priorities = [p for result in assessments for p in result.priorities if p.title == focus]
            if priorities:
                urgent_count = sum(p.urgent for p in priorities)
                highlights.append((urgent_count, len(priorities), label, value, suffix, target))
        highlights.sort(key=lambda item: (-item[0], -item[1]))
        for urgent_count, count, label, value, suffix, target in highlights:
            st.markdown(f'**{label} · {count} agents need coaching**')
            st.write(f'{urgent_count} immediate · {count - urgent_count} routine')
            st.caption(f'Selected-team result {display(value, suffix)} · Sample target {target}')
        if not highlights:
            st.info('No coaching priorities were triggered for the selected period.')
        else:
            st.caption('Team averages can meet a target while individual agents need coaching.')
        if incomplete:
            missing_names = [row['Agent'] for row in summary_rows
                             if agent_assessments[row['Agent ID']].insufficient]
            st.markdown('**Collect more evidence**')
            st.write(', '.join(missing_names))
            st.caption('Check the missing measures and sample counts in Agent workspace.')
    with agent_column:
        st.subheader('Agents to focus on')
        queue = [row for row in summary_rows if row['Priority count']]
        queue.sort(key=lambda row: (
            -sum(p.urgent for p in agent_assessments[row['Agent ID']].priorities),
            -row['Priority count'], row['Agent']))
        show_all = st.checkbox('Show all agents needing coaching', key='show_all_focus') if len(queue) > 5 else True
        for row in queue if show_all else queue[:5]:
            priorities = agent_assessments[row['Agent ID']].priorities
            first = next((priority for priority in priorities if priority.urgent), priorities[0])
            coaching_card(first, f"{row['Agent']} · {row['Team']}")
            other_focus = [priority.title for priority in priorities if priority is not first]
            if other_focus:
                st.caption('Also review · ' + ', '.join(other_focus))
        if not queue:
            st.info('No agents currently have a coaching priority. Review incomplete evidence before drawing conclusions.')
        elif len(queue) > 5 and not show_all:
            st.caption(f'Showing 5 of {len(queue)} agents. Open Agent workspace for their full evidence and priorities.')

with overview:
    left, right = st.columns([2, 1], gap='large')
    with left:
        st.subheader('Performance over time')
        chosen_metric = st.selectbox('Trend metric', list(CHART_METRICS), index=1, key='team_metric')
        trend_chart(filtered, chosen_metric, 'team_trend')
    with right:
        st.subheader('Coaching at a glance')
        count = int(agent_summary['Priority count'].gt(0).sum())
        st.markdown(f'### {count} of {len(agent_summary)} agents')
        st.write('have at least one coaching priority in this period.')
        for title in ['Accuracy & communication', 'Issue resolution', 'Customer communication', 'Workflow efficiency']:
            matching = sum(any(p.title == title for p in result.priorities) for result in assessments)
            st.markdown(f'**{title}** · {matching}')
        st.caption('An agent may have several priorities. Review their evidence in Agent workspace.')
    st.subheader('Compare agents')
    st.caption('Click a column heading to sort. Open Agent workspace to explore an agent’s results and coaching priorities.')
    numeric_config = {name: st.column_config.NumberColumn(format='%.1f') for name in
                      ['Resolution (%)', 'Satisfaction (%)', 'Handling (min)', 'Quality']}
    comparison = agent_summary.drop(columns=['Agent ID', 'Priority count', 'Responses', 'Reviews'])
    styled_comparison = comparison.style.map(
        lambda value: 'background-color: #fff1f0; color: #a51e1a' if value == 'Immediate coaching' else
        ('background-color: #fff9e6; color: #775700' if value == 'Coaching recommended' else ''),
        subset=['Coaching'])
    st.dataframe(styled_comparison,
                 hide_index=True, use_container_width=True, height=440, column_config=numeric_config)

with workspace:
    names = dict(zip(agent_summary['Agent ID'], agent_summary['Agent']))
    options = list(names)
    if st.session_state.get('agent_id') not in options:
        st.session_state['agent_id'] = options[0]
    agent_id = st.selectbox('Select an agent', options, format_func=lambda value: names[value], key='agent_id')
    agent_records = filtered.loc[filtered.agent_id.eq(agent_id)]
    agent_values = calculate(agent_records)
    assessment = assess(agent_values)
    st.markdown(f'<p class="agent-heading">{escape(names[agent_id])}</p>', unsafe_allow_html=True)
    st.caption(f'{agent_records.team_name.iloc[0]} team · {agent_id} · {assessment.status}')
    metric_cards(agent_values, 'agent_metrics')
    st.caption(f'Evidence in this period · {agent_values.calls:,} calls · {agent_values.responses:,} survey responses · {agent_values.reviews:,} quality reviews')
    trend, coaching = st.columns([1.4, 1], gap='large')
    with trend:
        st.subheader('Agent trend')
        agent_metric = st.selectbox('Agent trend metric', list(CHART_METRICS), index=1, key='agent_metric')
        trend_chart(agent_records, agent_metric, 'agent_trend')
    with coaching:
        st.subheader('Coaching priorities')
        st.caption('Suggestions use fictional sample targets. Discuss the evidence with the agent to choose a focus.')
        urgency_legend()
        for priority in assessment.priorities:
            coaching_card(priority)
        if not assessment.priorities:
            st.info(assessment.status)
        if assessment.insufficient:
            st.warning('Insufficient data · ' + ', '.join(assessment.insufficient))
            st.caption('Each measure needs complete observations and its minimum sample size: 20 calls, 5 survey responses, or 3 quality reviews.')
