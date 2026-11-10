"""Snapshot exact pins and saved soft proposals before revealing plant names."""
from th1284_common import *
def main():
    clock('stage0_setup',True)
    assert not (R/'FREEZE.json').exists(),'IMMUTABLE_FREEZE'
    old=read(ROOT/'results/tclong_1276_20261110/PINS.json');files=[]
    sources={r['source']:r['commit'] for r in old['files']}
    sources.update({'scripts/rx1254_soft.py':'7d913182f','scripts/tf1281_solver.py':'8d39b29af'})
    for path,rev in sorted(sources.items()):
        b=blob(path,rev);dest=G/'frozen'/Path(path).name;dest.write_bytes(b)
        orig=next((r for r in old['files'] if r['source']==path),None)
        if orig:assert sha(b)==orig['snapshot']['sha256']
        files.append(dict(source=path,commit=rev,snapshot=pin(dest)))
    dump('PINS',dict(exact_commit='7d913182f',assumption_commit='8d39b29af',files=files))
    write(R/'PINS1266.json',json.loads(blob('results/tchorizon_1266_20261110/PINS1266.json')))
    cat=json.loads(blob('results/tchorizon_1266_20261110/SOURCES1266.json'));copied=[]
    for b in cat['books']:
        src=OTHER/b['body']['path']
        if not src.exists():src=ROOT/b['body']['path']
        assert pin(src)['sha256']==b['body']['sha256']
        dest=G/'books'/Path(b['body']['path']).name;shutil.copyfile(src,dest)
        copied.append(dict(source=str(src),snapshot=pin(dest)));b['body']=pin(dest)
    dump('SOURCES1266',cat)
    cases=[]
    for c in read(ROOT/'results/tclong_1276_20261110/INPUTS.json')['cases']:
        if c['group']!='pilot':continue
        tag=c['tag'];src=OTHER/c['input']['path'];assert pin(src)['sha256']==c['input']['sha256']
        dest=G/'inputs'/(tag+'.json');shutil.copyfile(src,dest)
        tables={}
        for suffix in ('soft_names.npy','soft_marginals.npy'):
            src=OTHER/'generated/tl1276/outputs'/(tag+'.json.'+suffix)
            dest=G/'inputs'/(tag+'.'+suffix);shutil.copyfile(src,dest);tables[suffix]=pin(dest)
        cases.append(dict(c,input=pin(G/'inputs'/(tag+'.json')),tables=tables))
    dump('INPUTS',dict(cases=cases,body_copies=copied,retained_answers_read=False,already_graded_development=True))
    dump('FREEZE',dict(utc=utc(),before_name_truth=True,start=START,seconds=12600,
        code=[pin(p) for p in sorted((ROOT/'scripts').glob('th1284_*.py'))],
        law='Pinned1249 emit/advance/identity-or-3cycle-or-two-swaps; whole text supplied; k26 names unknown.',
        confidence='Hungarian assignment minimizing sum(-log(max(Q,1e-250))); rank descending log(Q[g,assigned])-log(max Q[g,other]), ties glyph ascending. Precision counts that assigned name, not independent row maxima.',
        ladder=[62,40,20],rung_inclusive_seconds=500,hybrid_inclusive_seconds=1500,
        solver='Pinned1266 equations, depth schedule, phases and exact-round name completion. Saved soft arrays, no soft rerun for dev. Each rung rebuilt. Persistent soft name selectors plus pinned snapshot assumptions; on UNSAT shrink at most16 deletion trials (1000 conflicts each), release all selected core assumptions, preserving hard equations. Retry under remainder. All native calls bounded by1000 conflicts and checked between calls.',
        oracle='True earliest62 hard name clamps and identical clamp-aware1266 calibration soft adapter, pinned exact depth solver600s each.',
        wrong_control='Earliest62 with two disjoint pairs of early glyph names exchanged (four wrong names), selector assumptions; release certified cores and retain all others. Whole text and unknown moves unchanged.600s each.',
        null='1276 has no shuffled soft tables. Deterministic ciphertext-shuffled replay, preserving histogram and no adjacent repeats, copies cleared; unchanged1276 joint_relax max480 iterations, target<=1800s. Same hybrid1500s.',
        stage2_pass='At least1/2 dev certificates;0 null certificates. Capped is UNKNOWN, never rejection.',
        stage3='Only after stage2 pass: unused alias-checked EN/FI works, max1800s unchanged480-iteration soft pass plus1500s hybrid and one null each; two more only if time remains.',
        max_numerical_workers=2,actual_worker_policy='One numerical child at a time; timer thread only in pinned oracle.',disk_floor_bytes=6*1024**3,
        gate_credit=0,synthetic_only=True,no_eye=True))
    checkpoint('PINS',input_cases=len(cases))
    print('FROZEN',utc(),flush=True)
if __name__=='__main__':main()
