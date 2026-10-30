"""Step 669 legality gate. No target input; no statistical main after an illegal crossing."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import datetime as dt
import difflib
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parents[1]
ORIGIN = pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
P644 = pathlib.Path('results/r63_held_out_card_20261030')
P632 = pathlib.Path('results/action_strength_dose_v2_20261030')
G = D / 'generated'
START = dt.datetime.fromisoformat('2026-10-30T11:01:24+00:00')
PIN644 = '488f9e97ab8b4ed2f1e65f5eef6cbf2ae2c4a211'
PIN632 = 'de963cb0d08b17e727aa3a446e2dbabb42aa6bcc'
CAP, RESERVE = 10800, 1500


def save(p, obj):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + '\n')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(p):
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=sha(b))


def clock(stage, delivery=False):
    now = dt.datetime.now(dt.timezone.utc)
    used = (now - START).total_seconds()
    q = dict(stage=stage, utc=now.isoformat(), charged_awake_seconds=used,
             remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(q) + '\n')
    print(json.dumps(q), flush=True)
    assert used < CAP - (0 if delivery else RESERVE), 'time cap'


def gitbytes(commit, path):
    return subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)


def trial(base, residue):
    return base + (residue-base) % 9


def prepare():
    clock('authentication_before')
    assert not G.exists(), 'use initially empty owned storage'
    G.mkdir()
    factory = G/'factory'
    factory.mkdir()
    # The exact inherited closure comes from the completed 644 authentication,
    # not a recursive filesystem inventory or any running-step output.
    a = json.loads((ORIGIN/P644/'AUTHENTICATION.json').read_text())
    inherited = []
    for r in a['code']:
        path = pathlib.Path(r['path'])
        relative = path.relative_to(P632)
        if not (str(relative).startswith('reused611/vendor/') and
                (path.suffix == '.cjs' or path.name == 'PROTOCOL.json') or
                str(relative) in ('reused611/constructions599.cjs',
                                  'reused611/machines599.cjs')):
            continue
        old = (ORIGIN/path).read_bytes()
        assert len(old) == r['bytes'] and sha(old) == r['sha256']
        assert old == gitbytes(PIN632, path)
        source = P644/relative
        b = (ORIGIN/source).read_bytes()
        assert b == old == gitbytes(PIN644, source), str(source)
        dest = factory/relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b)
        inherited.append(dict(source=str(source), bytes=len(b), sha256=sha(b),
                              matches_632_and_644=True, owned=str(dest.relative_to(D))))
    for name in ('worker621.cjs',):
        source = P644/name
        b = (ORIGIN/source).read_bytes()
        assert b == gitbytes(PIN644, source)
        (factory/name).write_bytes(b)
        inherited.append(dict(source=str(source), bytes=len(b), sha256=sha(b),
                              matches_644=True, owned=str((factory/name).relative_to(D))))
    protocol_path = P644/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json'
    books = json.loads((ORIGIN/protocol_path).read_text())['source']['books']
    copied = []
    for r in books:
        source = ORIGIN/P632/'generated/public'/r['path']
        b = source.read_bytes()
        assert len(b) == r['bytes'] and sha(b) == r['sha256'], str(source)
        auth = next(x for x in a['generated'] if x['path'] == str(source.relative_to(ORIGIN)))
        assert auth['sha256'] == r['sha256'] and auth['bytes'] == r['bytes']
        dest = factory/'public'/r['path']
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b)
        copied.append({**r, 'source': str(source.relative_to(ORIGIN)),
                       'owned': str(dest.relative_to(D)), 'auth644_match': True})
    # Freeze everything needed to decide whether main is legal before drawing
    # excluded diagnostic sources or keys. No outcomes determine quotas.
    plan = dict(
        step=669, start_utc=START.isoformat(), cap_seconds=CAP,
        delivery_reserve_seconds=RESERVE, namespace=669100000,
        main_sources=[dict(row=i, language='en' if i<4 else 'fi', book=books[b]['book'],
                           seed=trial(669200000+i*100, b), book_index=b)
                      for i, b in enumerate((0, 1, 2, 0, 3, 4, 5, 6))],
        main_key_seeds=list(range(669300000, 669300032)),
        main_key_domain='Must be one common actual key under unchanged source-conditional law; no extension, truncation or remapping',
        diagnostic_sources=[dict(row=i, seed=trial(669110000+i*100, i), book_index=i)
                            for i in range(9)],
        diagnostic_keys=[dict(column=i, seed=669120000+i, A=27 if i<2 else 30)
                         for i in range(4)],
        diagnostics_excluded_from_main=True,
        source_law='632/644 TB3/A+BE3 unchanged; source-only editedSource export',
        source_edit_namespace=669100000, arm_order=['K0', 'R_6_3'],
        crossing_gate='All eight source rows must have the same legal key domain under the unchanged laws. Any deterministic incompatibility stops main.',
        source_admissibility='Original source opening-tree rejection, at most100000 edit attempts; no output statistic',
        key_admissibility='Unchanged TC109 cap10000 and RA12 cap100000 per action; no output statistic',
        J5=dict(passages=18, extras=13, closures=69, noncommuting=119,
                triangle_agreements=25, closure_unknown_fails=True, triangle_conflicts_fail=True),
        C5='J5 and45<=S2<=95 and actual occupancy1..4<=6/144 and5..8>=8/144; max_offsets report-only',
        E8='sum(lag1..8)/S2; null when S2=0; retain missingness, complete rectangles only',
        scope='No R/J/M, depth, source tuning, winner, weights, Eye access or recovery credit',
        main_only_after='All controls and excluded full-path pilot, then doubled remaining forecast plus1500s reserve within cap',
        on_illegal='Stop stage1; do not run instruments, full-path pilot, main or statistical validation',
        scientific_fields=['kind','d','deck','read','S','actions','guard','spare','output_class_F'],
        pairing='Exactly the same core object/deck per K0/R pair; exact key object reused across all admitted source probes',
    )
    save(D/'PROTOCOL.json', plan)
    save(D/'AUTHENTICATION.json', dict(status='PASS', commit632=PIN632, commit644=PIN644,
                                     implementation=inherited, books=copied,
                                     no_spent_packets_or_scores_read=True))
    changes = []
    for relative, before, after in (
        ('worker621.cjs', '644000000', '669100000'),
        ('reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs',
         'module.exports={packet,forks};', 'module.exports={packet,forks,editedSource};'),
    ):
        p = factory/relative
        old = p.read_text()
        assert old.count(before) == 1
        new = old.replace(before, after)
        p.write_text(new)
        changes.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                       fromfile='644/'+relative, tofile='669/'+relative))
    (D/'FACTORY_ADAPTER.patch').write_text(''.join(changes))
    shutil.copyfile(D/'probe669.cjs', factory/'probe669.cjs')
    save(factory/'PLAN.json', plan)
    save(D/'FREEZE.json', dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                             diagnostic_draws=0, files=[pin(p) for p in
                             [D/'PROTOCOL.json', D/'AUTHENTICATION.json', D/'probe669.cjs',
                              D/'run669.py', D/'validate669.py', factory/'worker621.cjs',
                              factory/'reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs']]))
    clock('authentication_and_gate_freeze_checkpoint')


def probe():
    clock('excluded_legality_probe_before')
    for r in json.loads((D/'FREEZE.json').read_text())['files']:
        assert pin(ROOT/r['path']) == r
    factory = G/'factory'
    e = os.environ.copy()
    e.update(PYTHONDONTWRITEBYTECODE='1', EDIT_NAMESPACE='669100000',
             NOITA_DATA_ROOT=str(factory/'public'), TMPDIR=str(G/'tmp'),
             XDG_CACHE_HOME=str(G/'cache'))
    for p in ('tmp', 'cache'):
        (G/p).mkdir(exist_ok=True)
    subprocess.run(['nice', '-n', '10', 'node', '--single-threaded', '--v8-pool-size=1',
                    str(factory/'probe669.cjs')], env=e, cwd=ROOT, check=True, timeout=600)
    clock('excluded_legality_probe_checkpoint')


if __name__ == '__main__':
    {'prepare': prepare, 'probe': probe}[sys.argv[1]]()
