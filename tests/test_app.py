from pathlib import Path
from datetime import date
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def start():
    app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=30).run()
    assert not app.exception
    return app


def test_dashboard_entrypoint_and_team_switch_at10():
    app = start()
    assert len(app.metric) == 10
    assert len(app.selectbox(key='agent_id').options) == 20
    assert len(app.dataframe[1].value) == 20
    app.selectbox(key='agent_id').set_value('A001').run()
    app.multiselect(key='teams').set_value(['South']).run()
    assert not app.exception
    assert app.selectbox(key='agent_id').value in ['A015', 'A016', 'A017', 'A018', 'A019', 'A020']
    assert len(app.selectbox(key='agent_id').options) == 6
    assert len(app.dataframe[1].value) == 6
    app.selectbox(key='agent_id').set_value('A020').run()
    assert app.warning
    assert 'Insufficient data' in app.warning[0].value


def test_empty_selection_and_reset():
    app = start()
    app.multiselect(key='teams').set_value([]).run()
    assert not app.exception
    assert any('No data for this selection' in element.value for element in app.info)
    assert len(app.metric) == 0
    app.button[0].click().run()
    assert len(app.selectbox(key='agent_id').options) == 20
    assert not app.exception


def test_zero_call_weekend_and_incomplete_range():
    app = start()
    app.date_input(key='dates').set_value((date(2026, 10, 10), date(2026, 10, 11))).run()
    assert not app.exception
    assert app.metric[0].value == '0'
    assert app.metric[1].value == 'N/A'
    app.date_input(key='dates').set_value((date(2026, 10, 12),)).run()
    assert not app.exception
    assert any('Choose an end date' in element.value for element in app.info)
