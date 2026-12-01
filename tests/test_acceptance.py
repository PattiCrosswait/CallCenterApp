from datetime import date
from pathlib import Path
import hashlib
import json

import pandas as pd
import pytest

from call_center.coaching import assess
from call_center.data import DataValidationError, load_data, validate_data, filter_records
from call_center.metrics import calculate, weekly_metrics
from scripts.generate_data import generate

ROOT = Path(__file__).resolve().parents[1]


def fixture(**updates):
    row = dict(date='2026-10-05', agent_id='A001', calls_handled=100,
               first_contact_resolved=80, handling_seconds=48000, csat_positive=17,
               csat_responses=20, quality_points=270, quality_reviews=3)
    row.update(updates)
    return pd.DataFrame([row])


def roster():
    return pd.DataFrame([dict(agent_id='A001', agent_name='Example Agent', team_id='T1', team_name='North')])


def test_at01_shared_dataset_and_reproducibility(tmp_path):
    agents, rows = load_data(ROOT / 'data')
    assert len(agents) == 20
    assert agents.groupby('team_name').size().sort_values().tolist() == [6, 7, 7]
    assert len(rows) == 1120
    assert rows.date.nunique() == 56
    assert rows.date.min().date() == date(2026, 10, 5)
    assert rows.date.max().date() == date(2026, 11, 29)
    generate(tmp_path)
    manifest = json.loads((ROOT / 'data/manifest.json').read_text())
    for filename, expected in manifest['sha256'].items():
        assert hashlib.sha256((tmp_path / filename).read_bytes()).hexdigest() == expected
        assert (ROOT / 'data' / filename).read_bytes() == (tmp_path / filename).read_bytes()


def test_at02_exact_calculations():
    values = calculate(validate_data(roster(), fixture()))
    assert (values.calls, values.resolution, values.handling, values.satisfaction, values.quality) == (100, 80, 8, 85, 90)


def test_at03_weighted_aggregation():
    rows = pd.concat([fixture(calls_handled=10, first_contact_resolved=8, handling_seconds=4800),
                      fixture(date='2026-10-06', calls_handled=90, first_contact_resolved=45, handling_seconds=43200)])
    assert calculate(validate_data(roster(), rows)).resolution == 53


def test_at04_filters_are_inclusive():
    _, rows = load_data(ROOT / 'data')
    selected = filter_records(rows, ['North'], date(2026, 10, 5), date(2026, 10, 6))
    assert len(selected) == 14
    assert set(selected.team_name) == {'North'}
    assert selected.date.nunique() == 2
    assert filter_records(rows, [], date(2026, 10, 5), date(2026, 11, 29)).empty


def test_at05_weekly_counts_reconcile():
    _, rows = load_data(ROOT / 'data')
    selected = filter_records(rows[rows.agent_id.eq('A001')], ['North'], date(2026, 10, 7), date(2026, 11, 4))
    weeks = weekly_metrics(selected)
    values = calculate(selected)
    assert weeks['Calls handled'].sum() == values.calls
    assert weeks['Survey responses'].sum() == values.responses
    assert weeks['Quality reviews'].sum() == values.reviews
    weighted = (weeks['Resolution (%)'] * weeks['Calls handled']).sum() / values.calls
    assert weighted == pytest.approx(values.resolution)


def test_at06_coaching_order_and_no_speed_advice():
    values = calculate(fixture(quality_points=240, first_contact_resolved=70, csat_positive=15, handling_seconds=60000))
    result = assess(values)
    assert [p.title for p in result.priorities] == ['Accuracy & communication', 'Issue resolution', 'Customer communication']
    assert all('Sample target' in p.evidence for p in result.priorities)


def test_at07_exact_boundaries_and_efficiency():
    assert assess(calculate(fixture())).status == 'Maintain current performance'
    result = assess(calculate(fixture(handling_seconds=48600)))
    assert [p.title for p in result.priorities] == ['Workflow efficiency']
    # Classification must use unrounded values even if the rendered value rounds to target.
    assert assess(calculate(fixture(quality_points=269.99))).priorities[0].title == 'Accuracy & communication'


def test_at08_insufficient_and_zero_denominators():
    low = fixture(calls_handled=19, first_contact_resolved=1, handling_seconds=11400,
                  csat_positive=0, csat_responses=4, quality_points=10, quality_reviews=2)
    result = assess(calculate(low))
    assert not result.priorities
    assert len(result.insufficient) == 4
    zero = fixture(calls_handled=0, first_contact_resolved=0, handling_seconds=0,
                   csat_positive=0, csat_responses=0, quality_points=0, quality_reviews=0)
    values = calculate(zero)
    assert all(getattr(values, name) is None for name in ['resolution', 'satisfaction', 'handling', 'quality'])
    assert not assess(values).priorities


@pytest.mark.parametrize('updates', [
    {'agent_id': 'UNKNOWN'}, {'calls_handled': -1}, {'first_contact_resolved': 101},
    {'csat_positive': 21}, {'quality_points': 301}, {'quality_reviews': 0},
    {'calls_handled': None}, {'handling_seconds': float('inf')}, {'calls_handled': 1.5},
    {'date': '2026-02-30'}, {'date': '2026-1-5'}, {'csat_responses': None}, {'quality_points': 'oops'}])
def test_at09_invalid_rows(updates):
    with pytest.raises(DataValidationError):
        validate_data(roster(), fixture(**updates))


def test_at09_duplicate_rows():
    with pytest.raises(DataValidationError, match='Duplicate'):
        validate_data(roster(), pd.concat([fixture(), fixture()]))


def test_missing_measurements_do_not_become_zero():
    rows = pd.concat([fixture(), fixture(date='2026-10-06', quality_points=None, quality_reviews=None)])
    values = calculate(validate_data(roster(), rows))
    assert values.quality is None
    result = assess(values)
    assert 'Quality' in result.insufficient
    assert 'Workflow efficiency' not in [p.title for p in result.priorities]


def test_partial_evidence_still_allows_other_priorities():
    values = calculate(fixture(csat_positive=0, csat_responses=1, quality_points=240))
    result = assess(values)
    assert result.priorities[0].title == 'Accuracy & communication'
    assert result.insufficient == ('Satisfaction',)


@pytest.mark.parametrize('updates,title,urgent', [
    ({'quality_points': 255}, 'Accuracy & communication', False),
    ({'quality_points': 254.99}, 'Accuracy & communication', True),
    ({'first_contact_resolved': 75}, 'Issue resolution', False),
    ({'first_contact_resolved': 74}, 'Issue resolution', True),
    ({'csat_positive': 16}, 'Customer communication', False),
    ({'csat_positive': 15}, 'Customer communication', True),
    ({'handling_seconds': 60000}, 'Workflow efficiency', False),
    ({'handling_seconds': 60001}, 'Workflow efficiency', True),
])
def test_urgency_thresholds(updates, title, urgent):
    result = assess(calculate(fixture(**updates)))
    priority = next(priority for priority in result.priorities if priority.title == title)
    assert priority.urgent is urgent
    assert priority.urgency == ('Immediate coaching' if urgent else 'Coaching recommended')
