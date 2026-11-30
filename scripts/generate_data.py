"""Recreate the exact shared bake-off dataset using only the standard library."""
import csv
import hashlib
import json
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 6062026
START = date(2026, 10, 5)
DEST = Path(__file__).resolve().parents[1] / 'data'


def generate(destination=DEST):
    destination.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    names = ['Alex Rivera', 'Jordan Lee', 'Morgan Blake', 'Taylor Reed', 'Casey Ellis',
             'Sam Parker', 'Avery Quinn', 'Riley Chen', 'Jamie Brooks', 'Drew Morgan',
             'Cameron Wells', 'Quinn Hayes', 'Skyler James', 'Reese Lane', 'Rowan Davis',
             'Charlie Kim', 'Emerson Cole', 'Finley Ross', 'Dakota Bell', 'Sage Avery']
    agents, performance = [], []
    for index, name in enumerate(names):
        team = 0 if index < 7 else (1 if index < 14 else 2)
        agent_id = f'A{index + 1:03d}'
        agents.append({'agent_id': agent_id, 'agent_name': name,
                       'team_id': f'T{team + 1}', 'team_name': ['North', 'Central', 'South'][team]})
        # Profiles intentionally exercise coaching rules, not a ranking of real people.
        profile = index % 5
        base_quality = [84, 93, 94, 95, 96][profile]
        resolution = [.72, .74, .90, .91, .94][profile]
        satisfaction = [.77, .91, .73, .95, .96][profile]
        minutes = [8.9, 7.8, 7.2, 9.5, 6.8][profile]
        for day in range(56):
            current = START + timedelta(days=day)
            calls = rng.randint(24, 52) if current.weekday() < 5 else 0
            if index == 19:
                calls = 2 if day in (45, 46, 47, 48) else 0
            drift = day / 56 * .03
            resolved = sum(rng.random() < min(.99, resolution + drift) for _ in range(calls))
            responses = min(calls, rng.randint(2, 8)) if calls else 0
            if index == 19:
                responses = 1 if day in (46, 48) else 0
            positive = sum(rng.random() < satisfaction for _ in range(responses))
            reviews = 1 if calls and current.weekday() in (1, 3) else 0
            if index == 19:
                reviews = 1 if day == 46 else 0
            quality = round(max(0, min(100, base_quality + day / 56 * 2 + rng.uniform(-4, 4)))) * reviews
            handling = round(calls * max(1, minutes + rng.uniform(-.7, .7) - day / 56 * .4) * 60)
            performance.append({'date': current.isoformat(), 'agent_id': agent_id,
                                'calls_handled': calls, 'first_contact_resolved': resolved,
                                'handling_seconds': handling, 'csat_positive': positive,
                                'csat_responses': responses, 'quality_points': quality, 'quality_reviews': reviews})
    for filename, rows in [('agents.csv', agents), ('performance.csv', performance)]:
        with (destination / filename).open('w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    manifest = {'dataset_version': '1.0.0', 'seed': SEED, 'start': START.isoformat(),
                'end': (START + timedelta(days=55)).isoformat(), 'agents': 20, 'teams': 3,
                'days': 56, 'performance_rows': len(performance),
                'sha256': {name: hashlib.sha256((destination / name).read_bytes()).hexdigest()
                           for name in ('agents.csv', 'performance.csv')}}
    (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Generated {len(agents)} agents and {len(performance)} daily records in {destination}')

if __name__ == '__main__':
    generate()
