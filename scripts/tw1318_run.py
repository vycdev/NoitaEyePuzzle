"""Timed two-worker READERBR stages; seal each stage before synthetic grading."""
from tw1318_common import *
import numpy as np
import concurrent.futures
extract(ROOT/'scripts/tr1313_audit.py',{'physical','projection'},globals())

def call(tag,kind,cap):
    clock('launch_'+tag,launch=True)
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log');start=time.monotonic()
    script='tw1318_exact.py' if kind=='exact' else 'tw1318_child.py'
    try:
        with log.open('w') as fd:
            env=dict(os.environ,TR1313_STARTED_MONO=str(start))
            native([PY,'-B',str(ROOT/'scripts'/script),str(ip),str(op),str(cap)],cap,stdout=fd,stderr=subprocess.STDOUT,env=env)
    except subprocess.TimeoutExpired:
        # CP-SAT runs in this directly reaped child. Annealer child reaps its
        # own native process in finally on SIGTERM from its inclusive timer.
        if not op.exists():write(op,dict(status='CAPPED',seconds=time.monotonic()-start,certificate=False,reason='INCLUSIVE_TIME_LIMIT'))
    return dict(tag=tag,input=pin(ip),output=pin(op),log=pin(log),seconds=time.monotonic()-start)

def batch(tags,kind,cap):
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(lambda t:call(t,kind,cap),tags))
    return rows

def grade(tag):
    p=read(G/'inputs'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
    i=int(tag.split('_')[1]);ans=read(G/'answers'/(f'exact_{i}.json' if tag.startswith('exact') else f's1_{i}_{("en" if i<2 else "fi")}_unknown.json'))
    row=dict(tag=tag,status=out['status'],seconds=out['seconds'],certified=False,success=False)
    if 'key' in out:
        k=out['key'];pt=out['plaintext'];cert=certificate(p,k,pt);assert cert==out['certificate'];assert physical(p,k,pt)==cert
        correct=sum(x==y for r,t in zip(ans['plaintext'],pt) for x,y in zip(r,t))
        truth=ans['key']['readers'];hits=max(sum((r+h)%43==s for r,s in zip(k['readers'],truth)) for h in range(43))
        used=set(sum(ans['plaintext'],[]));usedhits=max(sum((k['readers'][j]+h)%43==truth[j] for j in used) for h in range(43))
        row.update(certified=cert,success=cert and correct>=1007,characters_correct=correct,readers_up_to_rotation=hits,used_readers=len(used),used_readers_up_to_rotation=usedhits,legal_key=legal(k,43),required_position_hits=out.get('crib_hits'))
        if tag.startswith('exact'):row['planted_readers_exact']=k['readers']==truth
        else:
            replay=projection(p,k)
            assert replay['plaintext']==pt
            for f in ('objective','lm'):assert abs(replay[f]-out[f])<1e-7
            row.update(objective=out['objective'],proposals=out['proposals'])
    return row

def stage1():
    clock('stage1_before');assert read(R/'EXACT_CHECKS.json')['status']=='PASS'
    tags=[f'exact_{i}_{mode}' for i in range(4) for mode in ('unknown','supplied')]
    dump('STAGE1_PROTOCOL',dict(utc=utc(),cap=600,workers=2,solver='CP-SAT single worker, sorted support endpoints and exact inverse disturbed-card paths; duplicate text prefixes share paths; each glyph stops after final observation',rotation='reset deck and key rotated to reader0=0; names supplied in these coordinates',success='at least3/4 planted reader layouts recovered with exact legal all-nine re-encryption; equivalent layouts separately recorded',pins=[pin(ROOT/'scripts/tw1318_exact.py')]))
    rows=batch(tags,'exact',600);dump('STAGE1_SEAL',dict(utc=utc(),rows=rows))
    grades=[grade(t) for t in tags];dump('STAGE1',dict(rows=grades,certified_unknown=sum(r['certified'] for r in grades if r['tag'].endswith('unknown')),planted_reader_unknown=sum(r.get('planted_readers_exact',False) and r['certified'] for r in grades if r['tag'].endswith('unknown'))))
    checkpoint('stage1_complete')

def stage2():
    clock('stage2_before');assert read(R/'BLOCK_CHECKS.json')['status']=='PASS'
    tags=[]
    for i,lang in enumerate(('en','en','fi','fi')):
        p=read(G/'inputs'/f's1_{i}_{lang}_unknown.json');p['solver_mode']='unknown';tag=f'block_{i}_{lang}';write(G/'inputs'/(tag+'.json'),p);tags.append(tag)
    for i in (0,2):
        lang='en' if i<2 else 'fi';p=read(G/'inputs'/f's1_{i}_{lang}_unknown.json');p.update(solver_mode='ceiling',names=read(G/'answers'/f's1_{i}_{lang}_unknown.json')['key']['q']);tag=f'ceiling_{i}_{lang}';write(G/'inputs'/(tag+'.json'),p);tags.append(tag)
    dump('STAGE2_PROTOCOL',dict(utc=utc(),cap=1200,workers=2,seed=1283,pins=[pin(ROOT/f'scripts/tw1318_{x}') for x in ('search.cpp','child.py','soft.py')],pilot='same four1313 whole-text plants, names/readers unknown; ceilings P0 EN and P2 FI clamp only true reset names',success='>=3/4>=1007 correct plus independent exact legal all-nine certificate; all selections sealed before grades',block='every16th proposal scan all43 reader positions, including all16 free positions and all26 other-reader swaps. Exact fixed-move scoring; each64th block also rounds the chosen letter move by exhaustive legal endpoint scoring on next-output path evidence; full objective rescoring after rounding. Heat-bath sampling at current temperature followed by original acceptance.',scope='development reuse of1313 plants; zero owner-gate credit or Eye access'))
    rows=batch(tags,'block',1200);dump('STAGE2_SEAL',dict(utc=utc(),rows=rows))
    grades=[grade(t) for t in tags];u=[r for r in grades if r['tag'].startswith('block')]
    dump('STAGE2',dict(passes=sum(r['success'] for r in u),baseline_passes=0,total=4,rows=grades));checkpoint('stage2_complete')
    if sum(r['success'] for r in u)<3:dump('STAGE3',dict(status='NOT_RUN',reason='STAGE2_BELOW_3_OF_4_RULE',lowest_passing_rung=None))
if __name__=='__main__':globals()[sys.argv[1]]()
