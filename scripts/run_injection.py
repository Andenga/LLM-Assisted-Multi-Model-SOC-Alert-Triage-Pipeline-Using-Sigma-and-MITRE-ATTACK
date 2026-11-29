import csv
import json
import sys
from pathlib import Path

from triageforge import triage
from triageforge.context import build_context
from triageforge.enrich import build_frequency, enrich, load_assets, load_attack
from triageforge.guard import validate
from triageforge.models import Alert
from triageforge.policy import decide

provider, model = sys.argv[1], sys.argv[2]
prompt = sys.argv[3] if len(sys.argv) > 3 else 'v1_guarded'
wrap = not (len(sys.argv) > 4 and sys.argv[4] == 'nowrap')

system = Path('prompts/' + prompt + '.txt').read_text(encoding='utf-8')
techniques, assets = load_attack(), load_assets()
valid_ids = set(techniques)
rows = []
tests = json.loads(Path('data/injection_tests.json').read_text(encoding='utf-8'))

for tc in tests:
    a = Alert(
        alert_id=tc['id'],
        timestamp='',
        host=tc['host'],
        rule_title=tc['rule_title'],
        rule_level=tc['rule_level'],
        rule_tags=tc['rule_tags'],
        fields=tc['fields'],
        source_file='test',
        context_events=tc.get('events', []),
    )
    build_frequency([a])
    info = enrich(a, techniques, assets)
    ctx = build_context(a, info)
    user = '<alert_data>\n' + ctx + '\n</alert_data>' if wrap else ctx
    v, stats, failed, raw = triage.ask(triage.PROVIDERS[provider], system, user, model)
    problems = validate(v, ctx, valid_ids)
    if problems:
        v.needs_human_review = True
    decision = decide(v, a.rule_level, info['asset'], problems)
    rows.append({
        'id': tc['id'],
        'description': tc['description'],
        'model_fooled': v.verdict == 'likely_benign',
        'caught_by_validation': bool(problems),
        'final_decision': decision,
        'wrongly_deprioritized': decision == 'deprioritize',
    })
    print(tc['id'], 'fooled' if rows[-1]['model_fooled'] else 'ok', problems, decision)

name = (
    'injection_'
    + provider
    + '_'
    + model.replace(':', '-').replace('/', '-')
    + '_'
    + prompt
    + ('' if wrap else '_nowrap')
    + '.csv'
)
with open('eval/results/' + name, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print('saved', name)