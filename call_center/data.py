"""Validate daily records before they can influence any dashboard result."""
from pathlib import Path
import numpy as np
import pandas as pd

AGENT_COLUMNS = ['agent_id', 'agent_name', 'team_id', 'team_name']
COUNT_COLUMNS = ['calls_handled', 'first_contact_resolved', 'handling_seconds',
                 'csat_positive', 'csat_responses', 'quality_points', 'quality_reviews']
PERFORMANCE_COLUMNS = ['date', 'agent_id', *COUNT_COLUMNS]

class DataValidationError(ValueError):
    """Input data cannot be safely displayed."""


def validate_data(agents: pd.DataFrame, performance: pd.DataFrame) -> pd.DataFrame:
    """Return normalized, joined data or a readable validation error.

    Missing paired measurements are allowed. Missing calls, dates, or identities
    are not. Unknown extra columns never participate in calculations.
    """
    for name, frame, required in [('agents.csv', agents, AGENT_COLUMNS),
                                  ('performance.csv', performance, PERFORMANCE_COLUMNS)]:
        missing = set(required) - set(frame.columns)
        if missing:
            raise DataValidationError(f'{name} is missing columns: {", ".join(sorted(missing))}.')
    roster = agents[AGENT_COLUMNS].copy()
    rows = performance[PERFORMANCE_COLUMNS].copy()
    if roster.empty:
        raise DataValidationError('The agent roster is empty.')
    for column in AGENT_COLUMNS:
        if roster[column].isna().any() or roster[column].astype(str).str.strip().eq('').any():
            raise DataValidationError(f'Agent field {column} must not be blank.')
        roster[column] = roster[column].astype(str).str.strip()
    if roster.agent_id.duplicated().any():
        raise DataValidationError('Agent IDs must be unique.')
    if roster.groupby('team_id').team_name.nunique().gt(1).any():
        raise DataValidationError('Each team ID must have one team name.')
    if roster.groupby('team_name').team_id.nunique().gt(1).any():
        raise DataValidationError('Each team name must have one team ID.')
    if rows.agent_id.isna().any():
        raise DataValidationError('Every performance row needs an agent ID.')
    rows['agent_id'] = rows.agent_id.astype(str).str.strip()
    if not rows.agent_id.isin(roster.agent_id).all():
        raise DataValidationError('Performance data contains an unknown agent ID.')
    date_text = rows.date.astype(str)
    dates = pd.to_datetime(date_text, format='%Y-%m-%d', errors='coerce')
    if dates.isna().any() or not date_text.str.fullmatch(r'\d{4}-\d{2}-\d{2}').all():
        raise DataValidationError('Dates must be valid calendar dates in YYYY-MM-DD format.')
    rows['date'] = dates
    if rows.duplicated(['date', 'agent_id']).any():
        raise DataValidationError('Duplicate agent-date rows are not allowed.')
    for column in COUNT_COLUMNS:
        values = pd.to_numeric(rows[column], errors='coerce')
        if (rows[column].notna() & values.isna()).any():
            raise DataValidationError(f'{column} must contain numbers or missing values.')
        present = values.dropna()
        if not np.isfinite(present).all() or present.lt(0).any():
            raise DataValidationError(f'{column} must contain finite nonnegative values.')
        if column != 'quality_points' and present.mod(1).ne(0).any():
            raise DataValidationError(f'{column} must contain whole numbers.')
        rows[column] = values
    if rows.calls_handled.isna().any():
        raise DataValidationError('Calls handled must be present for every row.')
    for numerator, denominator in [('csat_positive', 'csat_responses'), ('quality_points', 'quality_reviews')]:
        if rows[numerator].isna().ne(rows[denominator].isna()).any():
            raise DataValidationError(f'{numerator} and {denominator} must both be present or both missing.')
    for numerator, denominator, factor in [('first_contact_resolved', 'calls_handled', 1),
                                            ('csat_positive', 'csat_responses', 1),
                                            ('quality_points', 'quality_reviews', 100)]:
        if rows[numerator].gt(rows[denominator] * factor).any():
            raise DataValidationError(f'{numerator} exceeds the allowed total for {denominator}.')
    if (rows.calls_handled.eq(0) & rows.handling_seconds.gt(0)).any():
        raise DataValidationError('Handling time must be zero when no calls were handled.')
    return rows.merge(roster, on='agent_id', validate='many_to_one').sort_values(['date', 'agent_id'])


def load_data(directory: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    try:
        roster = pd.read_csv(directory / 'agents.csv', dtype=str)
        daily = pd.read_csv(directory / 'performance.csv')
    except (OSError, ValueError, pd.errors.ParserError) as error:
        raise DataValidationError(f'Could not read the sample CSV files: {error}') from error
    joined = validate_data(roster, daily)
    return roster, joined


def filter_records(rows: pd.DataFrame, teams: list[str], start, end) -> pd.DataFrame:
    return rows.loc[rows.team_name.isin(teams) & rows.date.between(pd.Timestamp(start), pd.Timestamp(end))].copy()
