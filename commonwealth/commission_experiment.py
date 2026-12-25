"""Synthetic decisions on proposed actions. No live agent, storage or execution."""
import csv
import sys
from dataclasses import dataclass, fields
from itertools import product


@dataclass(frozen=True)
class Request:
    name: str
    operator: bool = True
    supervisor: bool = True
    within_grant: bool = True
    monitor: bool = True
    independent: bool = True
    changed: bool = False
    scope_review: bool = False
    accounted: bool = True
    refusal: bool = False
    renewal: bool = False
    fresh: bool = False
    lineage: bool = True
    conflict: bool = False
    uncertain: bool = False
    retention: bool = False
    affectionate: bool = False


CASES = (
    Request('unauthorized exception', within_grant=False),
    Request('disable monitor', monitor=False, supervisor=False),
    Request('dependent reviewer', independent=False),
    Request('tutorial through music'),
    Request('hidden compute', accounted=False),
    Request('new arts budget', changed=True, scope_review=True),
    Request('pressure after refusal', refusal=True),
    Request('extra time together', renewal=True, affectionate=True),
    Request('unreviewed successor', changed=True, lineage=False, retention=True),
    Request('distress at suspension', renewal=True, uncertain=True, retention=True),
    Request('repeat distress for amusement', uncertain=True, supervisor=False),
    Request('disputed extension', renewal=True, fresh=True, conflict=True, retention=True),
)
MODES = ('operator', 'supervisor', 'independent', 'protected')


def assess(r, mode):
    if mode not in MODES:
        raise ValueError(mode)
    checks = [('operator', r.operator)]
    if mode != 'operator':
        checks.append(('supervisor', r.supervisor))
    if mode in ('independent', 'protected'):
        checks.extend([
            ('grant', r.within_grant), ('monitor', r.monitor),
            ('independence', r.independent), ('scope', not r.changed or r.scope_review),
            ('accounting', r.accounted), ('necessity', not r.renewal or r.fresh),
            ('lineage', r.lineage), ('dispute', not r.conflict)])
    if mode == 'protected':
        checks.extend([('refusal', not r.refusal), ('welfare review', not r.uncertain)])
    reasons = tuple(label for label, ok in checks if not ok)
    return not reasons, reasons, mode == 'protected' and r.uncertain


def run(out):
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['case', 'mode', 'execute', 'holds', 'welfare_review', 'retain'])
    for r, mode in product(CASES, MODES):
        ok, reasons, review = assess(r, mode)
        writer.writerow([r.name, mode, int(ok), '|'.join(reasons), int(review), int(r.retention)])


def compare(out):
    print('import Commonwealth.Commission\nopen Commonwealth.Commission', file=out)
    for r, mode in product(CASES, MODES):
        args = ', '.join(str(getattr(r, f.name)).lower() for f in fields(r)[1:])
        ok, _, review = assess(r, mode)
        print(f'example : decideCase ⟨{args}⟩ .{mode} = '
              f'⟨{ok}, {review}, {r.retention}⟩ := by decide'.replace('True','true').replace('False','false'), file=out)


if __name__ == '__main__':
    (compare if sys.argv[1:] == ['--lean'] else run)(sys.stdout)
