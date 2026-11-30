"""Fold current lane handoffs and record step 2123 in the shared ledger and map."""
import json
import re
import subprocess

from cc2123_common import OUT, ROOT, pin, read, write

LEDGER = ROOT / 'notes/IDEAS.md'
MAP = ROOT / 'data/research-map.json'
NOTE = 'CRIBCHAIN_20261130.md'
BEGIN = '<!-- Step 2123 daily entry -->'
END = '<!-- End step 2123 daily entry -->'
NODE = 'cribchain-2123-opening'
REL = OUT.relative_to(ROOT)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, timeout=30).strip()


def fold(text):
    origin = git('rev-parse', 'origin/main')
    requested = [f'notes/pending/step{step}_IDEAS_ROWS.md' for step in (2121, 2122)]
    upstream = git('ls-tree', '-r', '--name-only', origin, '--', 'notes/pending').splitlines()
    prior = read(OUT / 'LEDGER_FOLD.json') or {'folded': []}
    folded = {row['sha256']: row for row in prior['folded']}
    pending = sorted((ROOT / 'notes/pending').glob('*_IDEAS_ROWS.md'))
    for path in pending:
        spec = pin(path)
        digest = spec['sha256']
        if digest not in text:
            body = path.read_text().strip().replace('(../../results/', '(../results/').replace('(../notes/', '(')
            body = re.sub(r'\(\.\./([^/()]+\.md)(?=[)#])', r'(\1', body)
            text += f"\n\n<!-- Folded in step 2123 · {spec['path']} · {digest} -->\n\n{body}\n"
        folded[digest] = spec
    receipt = dict(origin_main=origin, pending_on_origin=upstream, folded=list(folded.values()),
                   requested_absent=[name for name in requested if name not in upstream])
    return text, pending, receipt


def update():
    data = read(OUT / 'CLOSEOUT.json')
    row = read(OUT / 'TRACKED_ROW.json')
    text = LEDGER.read_text()
    if BEGIN in text:
        prefix, old = text.split(BEGIN, 1)
        text = prefix + old.split(END, 1)[1].lstrip('\n')
    text, pending, folded = fold(text)
    lines = data['daily']
    assert len(lines) == 5 and all(line.endswith('.') for line in lines)
    daily = '\n'.join(lines)
    entry = f"""{BEGIN}

## Daily summary on November 30, 2026 UTC for step 2123

{daily}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2123 / 1 | Thirty known opening cells per body narrow the space move enough to start whole-sheet card repair. | Check repair with the true move, then count distinct legal moves and forced cards at each size from 8 to 16. | **{row['status']}.** {row['result']} [Report]({NOTE}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30 | 2123 | {row['solver']} | {row['setting']} | 30 | {row['result']} | {row['budget']} [Tracked row](../{REL}/TRACKED_ROW.json) |

{END}

"""
    LEDGER.write_text(entry + text)
    for path in pending:
        path.unlink()
    write(OUT / 'LEDGER_FOLD.json', folded)
    evidence = [('Report', f'notes/{NOTE}'), ('True-move baseline', f'{REL}/STAGE0.json'),
                ('Tracked result', f'{REL}/TRACKED_ROW.json')]
    if (OUT / 'STAGE1.json').exists():
        evidence += [('Opening census', f'{REL}/STAGE1.json'), ('Preregistered branch', f'{REL}/PREREG.json')]
    if (OUT / 'STAGE2.json').exists():
        evidence += [('Repair-chain pilot', f'{REL}/STAGE2.json')]
    if (OUT / 'W4_BUDGET.json').exists():
        evidence += [('W4 budget continuation', f'{REL}/W4_BUDGET.json')]
    record = dict(
        id=NODE, parent='twomoverdiag-2111-baseline', kind='test', status='calibration',
        title='Opening crib as a space-move proposer for deck repair',
        entryCondition='Six opened synthetic one-mover Separator twins with 30 known cells per body and unit advance.',
        rule='Require five supplied-move reads from a 24-card scramble with exact naming. Start the chain only if at least four true sizes have 2,000 or fewer proved candidate moves.',
        observed=row['result'], description='Tier 1 step 2123 on November 30, 2026.',
        limits=data['limits'], next=data['next'],
        evidence=[dict(label=label, path=path) for label, path in evidence],
    )
    old = MAP.read_text()
    existing = {node['id']: node for node in json.loads(old)['nodes']}
    if NODE in existing:
        assert existing[NODE] == record
    else:
        end = old.rfind('\n  ]')
        rendered = '\n'.join('    ' + line for line in json.dumps(record, ensure_ascii=False, indent=2).splitlines())
        MAP.write_text(old[:end] + ',\n' + rendered + old[end:])


if __name__ == '__main__':
    update()
