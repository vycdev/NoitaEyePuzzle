"""Independent row-pool receipt audit and ignored-bulk manifest."""
from rp1348_pipeline import *
import types
def audit():
    priority();clock('audit_before')
    tables={}
    for lang in ('en','fi'):
        with np.load(G/f'lm_{lang}.npz') as z:
            tables[str(G/f'lm_{lang}.npz')]={k:z[k] for k in z}
    # Same scalar physical projection, caching ndarray loads instead of
    # repeatedly opening an archive for every character.
    ns=dict(G=G,readers=readers,inverse=inverse,np=types.SimpleNamespace(
        load=lambda p:tables[str(p)],argmax=np.argmax))
    defs(ROOT/'scripts/tq1283_replay.py',{'projection'},ns)
    paths=list((G/'saved').glob('*.json'))
    for tag in TAGS+['null']:
        paths+=list((G/'outputs').glob(tag+'_extra*.json'))
        for prefix in ('recombine_','control_'):
            paths += [p for p in (G/'outputs').glob(prefix+tag+'*.json')
                      if not p.name.endswith('.receipt.json')]
    checks=[];physical_characters=0
    for path in sorted(set(paths)):
        o=read(path)
        if 'key' not in o:continue
        tag=next(t for t in TAGS+['null'] if t in path.stem)
        p=read(G/'inputs'/(tag+'.json'));check=ns['projection'](p,o['key'])
        assert legal(o['key'],29)
        assert check['text']==o['plaintext'],('TEXT_REPLAY',path)
        assert abs(check['objective']-o['objective'])<1e-7,('SCORE_REPLAY',path)
        for field in ('reader_hits','crib_hits'):assert check[field]==o[field]
        assert abs(lm_score(o['plaintext'],p['language'])-o['lm'])<1e-7
        c=certificate(p,o['key'],o['plaintext'])
        if c:
            assert physical(o['plaintext'],o['key'],29)==p['ciphertext']
            physical_characters+=1027
        checks.append(dict(path=str(path.relative_to(ROOT)),certificate=c,
                           projection_and_objective_exact=True,output=pin(path)))
    events=list(map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()))
    launched=[(v['pid'],v['label']) for v in events if v['event']=='launch']
    reaped=[(v['pid'],v['label']) for v in events if v['event']=='reap']
    assert sorted(launched)==sorted(reaped)
    assert all(v['returncode']==0 for v in events if v['event']=='reap')
    old=read(R/'STAGE0.json');assert pin(G/'search')==old['binary']
    assert pin(G/'names')==old['naming_binary']
    for v in old['checked_pins']+old['lm']+old['inputs']:
        assert pin(ROOT/v['path'])==v
    for v in old['replay']:assert pin(ROOT/v['output']['path'])==v['output']
    seals2=list(map(json.loads,(R/'SEALS2.jsonl').read_text().splitlines())) if (R/'SEALS2.jsonl').exists() else []
    for v in seals2:assert pin(ROOT/v['output']['path'])==v['output']
    if seals2:
        grade_utc=next(v['utc'] for v in map(json.loads,(R/'CLOCK.jsonl').read_text().splitlines())
                       if v['stage']=='stage2_grade_before')
        assert max(v['utc'] for v in seals2)<grade_utc
    dump('AUDIT',dict(status='PASS',checks=checks,keys_checked=len(checks),
        physical_certified_characters=physical_characters,direct_child_launches=len(launched),
        all_direct_children_reaped=True,source_and_input_pins_unchanged=True,
        stage2_outputs_all_sealed_before_grading=bool(seals2),
        helper_cleanup='Pinned1298 prepare uses timed subprocess.run; native Popen uses timed wait and kill/wait finally. Controller process groups are own children only.',
        blindness='Solver children receive input/pool only and never open answer files. Oracle coverage uses evaluator code. Procedural separation; no OS-isolation claim.'))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()
           and not any(v in ('tmp','cache') for v in p.relative_to(G).parts)]
    dump('BULK_MANIFEST',dict(files=files,excluded='Task tmp/cache; no writes to other clones.',
        regeneration=[
          f'{PY} -B scripts/rp1348_run.py stage0',
          f'{PY} -B scripts/rp1348_run.py stage1',
          f'{PY} -B scripts/rp1348_pipeline.py setup',
          f'{PY} -B scripts/rp1348_pipeline.py stage2',
          f'{PY} -B scripts/rp1348_pipeline.py verdict',
          f'{PY} -B scripts/rp1348_finish.py audit'],
        preservation='Regenerate in fresh task-owned storage in an isolated checkout; preserve sealed historical outputs. Timed results vary with load.',
        dependencies='macOS AppleSilicon; Python3.12 numpy scipy; clang++ -O3 -std=c++17; max2 numerical workers,1 thread each.',
        prior_inputs='Read-only lane3 generated/mr1338 four inputs/answers and12 final outputs, checked against1338 receipts; two pinned language tables.'))
    clock('audit_after')
if __name__=='__main__':globals()[sys.argv[1]]()
