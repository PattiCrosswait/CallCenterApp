"""Weighted aggregates shared by summary cards, tables, and charts."""
from dataclasses import dataclass
import pandas as pd

@dataclass(frozen=True)
class Metrics:
    calls: int
    resolution: float | None
    satisfaction: float | None
    handling: float | None
    quality: float | None
    responses: int
    reviews: int


def calculate(rows: pd.DataFrame) -> Metrics:
    def ratio(numerator, denominator, factor=1):
        if rows.empty or rows[[numerator, denominator]].isna().any().any():
            return None
        total = rows[denominator].sum()
        return float(factor * rows[numerator].sum() / total) if total else None

    return Metrics(
        calls=int(rows.calls_handled.sum()),
        resolution=ratio('first_contact_resolved', 'calls_handled', 100),
        satisfaction=ratio('csat_positive', 'csat_responses', 100),
        handling=ratio('handling_seconds', 'calls_handled', 1 / 60),
        quality=ratio('quality_points', 'quality_reviews'),
        responses=int(rows.csat_responses.sum()),
        reviews=int(rows.quality_reviews.sum()),
    )


def weekly_metrics(rows: pd.DataFrame) -> pd.DataFrame:
    weekly = rows.assign(week=rows.date.dt.to_period('W-SUN').dt.start_time)
    results = []
    for week, group in weekly.groupby('week', sort=True):
        values = calculate(group)
        results.append({'Week': week, 'Calls handled': values.calls,
                        'Resolution (%)': values.resolution, 'Satisfaction (%)': values.satisfaction,
                        'Handling time (min)': values.handling, 'Quality score': values.quality,
                        'Survey responses': values.responses, 'Quality reviews': values.reviews})
    return pd.DataFrame(results)


def display(value: float | None, suffix='') -> str:
    return 'N/A' if value is None else f'{value:.1f}{suffix}'
