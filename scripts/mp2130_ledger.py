"""Record the compact result and fold pending lanes into the shared ledger."""
import json
import re
import subprocess

from mp2130_run import OUT, ROOT, pin, read, write

NOTE = 'MOVEPROPOSE_20261130.md'
NODE = 'movepropose-2130'
BEGIN = '<!-- Step 2130 daily entry -->'
END = '<!-- End step 2130 daily entry -->'
REL = OUT.relative_to(ROOT)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, timeout=30).strip()


def update():
    ledger = ROOT/'notes/IDEAS.md'
    data, row = read(OUT/'CLOSEOUT.json'), read(OUT/'TRACKED_ROW.json')
    text = re.sub(re.escape(BEGIN)+r'.*?'+re.escape(END)+r'\n*', '', ledger.read_text(), flags=re.S)
    origin = git('rev-parse', 'origin/main')
    upstream = git('ls-tree', '-r', '--name-only', origin, '--', 'notes/pending').splitlines()
    requested = [f'notes/pending/step{step}_IDEAS_ROWS.md' for step in (2127, 2129)]
    pending = sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    prior = read(OUT/'LEDGER_FOLD.json') or {'folded': []}
    folded = {entry['sha256']: entry for entry in prior['folded']}
    for path in pending:
        spec = pin(path)
        digest = spec['sha256']
        if digest not in text:
            body = path.read_text().strip().replace('(../../results/', '(../results/').replace('(../notes/', '(')
            body = re.sub(r'\(\.\./([^/()]+\.md)(?=[)#])', r'(\1', body)
            text += f"\n\n<!-- Folded in step 2130 · {spec['path']} · {digest} -->\n\n{body}\n"
        folded[digest] = spec
    assert len(data['daily']) == 5 and all(line.endswith('.') for line in data['daily'])
    daily = '\n'.join(data['daily'])
    entry = f'''{BEGIN}

## Daily summary on November 30, 2026 UTC for step 2130

{daily}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2130 / 1 | Sharing what the opening proves across move sizes or using body glyphs to guide proposals may recover more space moves. | Replay five misses at the true size, then apply the preregistered branch and its development bar. | **UNCLEAR.** {row['result']} [Report]({NOTE}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30 | 2130 | {row['solver']} | {row['setting']} | 30 | {row['result']} | {row['budget']} [Tracked row](../{REL}/TRACKED_ROW.json) |

{END}

'''
    ledger.write_text(entry + text)
    for path in pending:
        path.unlink()
    write(OUT/'LEDGER_FOLD.json', dict(origin_main=origin, pending_on_origin=upstream,
          requested_absent=[path for path in requested if path not in upstream], folded=list(folded.values())))
    evidence = [dict(label='Report', path=f'notes/{NOTE}')]
    for label, name in [('Tracked result','TRACKED_ROW.json'), ('Frozen replay','STAGE0.json'),
                        ('Branch rules','PREREG.json'), ('True-size diagnosis','STAGE1.json'),
                        ('Development panel','STAGE2.json'), ('Fresh pilot','STAGE3.json')]:
        if (OUT/name).is_file():
            evidence.append(dict(label=label, path=f'{REL}/{name}'))
    record = dict(id=NODE, parent='cribchain-2123-opening', kind='test', status='calibration',
                  title='Diagnose missing space-move proposals after a 30-cell crib',
                  entryCondition='Synthetic one-mover Separator sheets, 30 known opening cells per body, sizes 8–16.',
                  rule='Require seven of ten opened reads, at least two old misses rescued, and no old read lost before new sheets. The new bar is three of four with exact replay and controls.',
                  observed=row['result'], description='Tier 1 step 2130 on November 30, 2026.',
                  limits=data['limits'], next=data['next'], evidence=evidence)
    path = ROOT/'data/research-map.json'
    old = path.read_text()
    existing = {node['id']: node for node in json.loads(old)['nodes']}
    if NODE in existing:
        assert existing[NODE] == record
    else:
        end = old.rfind('\n  ],')
        rendered = '\n'.join('    '+line for line in json.dumps(record, ensure_ascii=False, indent=2).splitlines())
        path.write_text(old[:end] + ',\n' + rendered + old[end:])


if __name__ == '__main__':
    update()
