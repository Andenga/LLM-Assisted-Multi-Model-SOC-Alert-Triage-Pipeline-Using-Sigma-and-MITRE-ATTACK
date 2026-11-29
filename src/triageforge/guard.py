def sanitize(value, max_len=1500):
    value = ''.join(ch for ch in str(value) if ch.isprintable() or ch in '\n\t')
    return value[:max_len]

def _squash(s):
    return ' '.join(str(s).split())      # collapse whitespace

def validate(verdict, alert_text, valid_ids):
    problems = []
    if verdict.technique_id and verdict.technique_id not in valid_ids:
        problems.append('invalid_technique_id')
    haystack = _squash(alert_text)
    for e in verdict.evidence:
        if _squash(e) not in haystack:
            problems.append('evidence_not_in_alert')
            break
    return problems
