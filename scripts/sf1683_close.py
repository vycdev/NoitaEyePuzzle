"""Record retained practice artifacts and fold lane 1's pending ledger rows."""

import re

from fm1577_common import GIB, ROOT, read, replay
from gp1581_runtime import pin
from sf1683_run import LANE3, OUT, WORK, checkpoint, verify

LEDGER = ROOT/'notes/IDEAS.md'
TITLE = '## Step 1683 · SMOOTHFINISH31'


def fold(summary=None):
    original = LEDGER.read_text()
    pending = sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    sections, receipts = [], []
    for path in pending:
        spec = pin(path)
        marker = f"<!-- FOLDED1683 {spec['path']} {spec['sha256']} -->"
        if marker not in original:
            body = re.sub(r'(?<=\]\()\.\./', '', path.read_text()).strip()
            sections.append(f'{marker}\n{body}')
        receipts.append(spec)
    if summary is not None and TITLE not in original:
        original = f'{summary.strip()}\n\n{original.lstrip()}'
    if sections:
        # Preserve the latest daily summary at the top.
        next_section = original.find('\n## Daily summary', original.find('## Daily summary')+1)
        if next_section < 0:
            next_section = len(original)
        original = (original[:next_section].rstrip() + '\n\n' + '\n\n'.join(sections)
                    + '\n\n' + original[next_section:].lstrip())
    if pending or summary is not None:
        temp = WORK/'tmp/IDEAS.md'
        temp.write_text(original)
        temp.replace(LEDGER)
        for path in pending:
            path.unlink()
    return receipts


def retain():
    files = [p for p in sorted(WORK.rglob('*')) if not p.is_symlink() and p.is_file()]
    removed = []
    for path in files:
        if path.stat().st_size > GIB and path.is_relative_to(WORK/'tmp'):
            removed.append(pin(path))
            path.unlink()
    kept = [pin(path) for path in files if path.exists() and path.name != '.gitignore']
    runs = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    launched = [row for row in runs if row['launched']]
    assert all(row['reaped'] for row in launched)
    checkpoint('RETENTION', 'RECORDED', retained=kept, removed=removed,
               retained_bytes=sum(row['bytes'] for row in kept),
               max_workers=1, launched_reaped_children=len(launched),
               peak_child_rss_bytes=max(row['peak_rss_bytes'] for row in launched),
               worker_awake_seconds=sum(row['awake_seconds'] for row in launched),
               worker_cpu_seconds=sum(row['cpu_seconds'] for row in launched),
               least_free_bytes_before_child=min(row['free_bytes'] for row in launched),
               reproduction='Use the exact allowlisted inputs, scripts, solver versions and seeds in FREEZE.json. Run scripts/sf1683_run.py with ~/eyeloop/venv/bin/python -B from the repository root, after creating empty ignored task tmp/cache/outputs/logs directories and recording a fresh START.json on the awake clock. The original Stage 0 case uses random.Random(168300) and the frozen 899-letter cuts. Use the same opened pilot order; compare pass counts as proposal time is hardware dependent.')


def pilot_equivalence():
    """Check that unused move rows can keep their proposed values in a full key."""
    pilot = read(OUT/'STAGE2.json')
    if 'cases' not in pilot:
        return
    plan = read(OUT/'FREEZE.json')
    dev = read(ROOT/'results/rung800_1676_20261123/DEV_INPUTS.json')['inputs']
    fallback = read(ROOT/'results/fallback770_1660_20261123/BENCH_PROTOCOL.json')['inputs']
    results = {}
    for tag, row in pilot['cases'].items():
        spec = fallback['trial-en0']['packet'] if tag == 'en0-770' else dev[tag[:3]]['packet']
        full_path = LANE3/spec['path']
        truth_path = plan['pilot']['cases'][tag]['planted']['path']
        packet_pin = verify(full_path, spec)
        packet, truth = read(full_path), read(truth_path)
        proposed = read(WORK/'outputs'/f'{tag}-proposal.json')['key']
        used = {x for body in truth['plaintext'] for x in body[:-1]}
        substituted = [t if x in used else p for x, (t, p) in
                       enumerate(zip(truth['T'], proposed['T'], strict=True))]
        distance = sum(t != p for t, p in zip(substituted, proposed['T'], strict=True))
        assert distance == row['errors_used_rows']
        assert replay(packet, truth | dict(T=substituted), 'W4') == 9
        results[tag] = dict(verified_messages=9, equivalent_key_distance=distance,
                            full_packet=packet_pin)
    checkpoint('PILOT_EQUIVALENCE', 'PASS', cases=results)
