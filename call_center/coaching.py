"""Transparent coaching rules using fictional demo thresholds."""
from dataclasses import dataclass
from .metrics import Metrics, display

@dataclass(frozen=True)
class Priority:
    title: str
    evidence: str
    action: str
    urgent: bool = False

    @property
    def urgency(self) -> str:
        return 'Immediate coaching' if self.urgent else 'Coaching recommended'

@dataclass(frozen=True)
class Assessment:
    priorities: tuple[Priority, ...]
    insufficient: tuple[str, ...]
    status: str


def assess(metrics: Metrics) -> Assessment:
    checks = [
        ('Quality', metrics.quality is not None and metrics.reviews >= 3),
        ('Resolution', metrics.resolution is not None and metrics.calls >= 20),
        ('Satisfaction', metrics.satisfaction is not None and metrics.responses >= 5),
        ('Handling time', metrics.handling is not None and metrics.calls >= 20),
    ]
    sufficient = dict(checks)
    missing = tuple(name for name, ready in checks if not ready)
    priorities = []
    if sufficient['Quality'] and metrics.quality < 90:
        priorities.append(Priority('Accuracy & communication',
            f'Quality {display(metrics.quality)}/100 · Sample target ≥90 · {metrics.reviews} reviews',
            'Review a recent quality assessment together. Practice accurate answers and a clear call summary.', metrics.quality < 85))
    if sufficient['Resolution'] and metrics.resolution < 80:
        priorities.append(Priority('Issue resolution',
            f'Resolution {display(metrics.resolution, "%")} · Sample target ≥80% · {metrics.calls} calls',
            'Review repeat-contact scenarios. Practice diagnosis and confirm the issue is resolved before closing.', metrics.resolution < 75))
    if sufficient['Satisfaction'] and metrics.satisfaction < 85:
        priorities.append(Priority('Customer communication',
            f'Satisfaction {display(metrics.satisfaction, "%")} · Sample target ≥85% · {metrics.responses} responses',
            'Review available customer feedback. Practice listening, explaining the next step, and checking understanding.', metrics.satisfaction < 80))
    if (sufficient['Handling time'] and sufficient['Quality'] and sufficient['Resolution']
            and metrics.handling > 8 and metrics.quality >= 90 and metrics.resolution >= 80):
        priorities.append(Priority('Workflow efficiency',
            f'Handling time {display(metrics.handling)} min · Sample target ≤8 min · {metrics.calls} calls',
            'Review hold time and after-call work for avoidable steps while maintaining quality and resolution.', metrics.handling > 10))
    if priorities:
        status = f'{len(priorities[:3])} coaching priorities'
    elif missing:
        status = 'Not enough data for a complete coaching assessment'
    else:
        status = 'Maintain current performance'
    return Assessment(tuple(priorities[:3]), missing, status)
