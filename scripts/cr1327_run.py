"""Stage gates for exact supplied-prefix conflict repair; synthetic data only."""
from cr1327_common import *

def stage0():
    background();clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),hard_limit_seconds=LIMIT,initial_free_bytes=shutil.disk_usage(ROOT).free,workers=1,numerical_threads=1,awake_clock='UTC elapsed conservatively charges all time on nonsleeping Mac',owned=['scripts/cr1327_*','generated/cr1327/','results/conflictrepair_1327_20261116/','notes/CONFLICTREPAIR_20261116.md','lane1 ledger/README/map'],input_allowlist=['generated/bp1324/{inputs,answers}/p43_{en,fi}_75.json','generated/bp1324/inherited/{en_a1,en_a2,fi_control}.json','generated/bp1324/beam.cpp','generated/mf1322/lm_{en,fi}.bin','named solver scripts and task reports','notes/pending/*_IDEAS_ROWS.md','ledger/README/map'],synthetic_only=True,no_venv_writes=True))
    pins=[]
    for la in ('en','fi'):
        for role in ('inputs','answers'):
            src=ROOT/f'generated/bp1324/{role}/p43_{la}_75.json';shutil.copyfile(src,G/role/src.name);pins.append(pin(src))
        src=ROOT/f'generated/mf1322/lm_{la}.bin';shutil.copyfile(src,G/src.name);pins.append(pin(src))
    src=ROOT/'generated/bp1324/beam.cpp';shutil.copyfile(src,G/'beam.cpp');pins.append(pin(src))
    for source,binary in [(ROOT/'scripts/cr1327_search.cpp','repair'),(ROOT/'scripts/cr1327_tiny.cpp','tiny'),(G/'beam.cpp','beam'),(ROOT/'scripts/tq1283_search.cpp','anneal')]:
        call(['clang++','-O3','-std=c++17',source,'-o',G/binary],'compile_'+binary,120)
    rows=[]
    for la in ('en','fi'):
        p=read(G/f'inputs/p43_{la}_75.json');ans=read(G/f'answers/p43_{la}_75.json');v=check(p,ans['key'],'true_'+la)
        assert v['conflicts']==0 and v['depth']==766
        independently=independent(p,ans['key']);assert v['conflicts']==independently['conflicts']and v['depth']==independently['depth']
        o=beam(p,ans['key'],'ceiling_'+la);mt=grade(p,ans,o);assert mt['correct']==1027 and mt['certificate'];rows.append(dict(language=la,check=v,beam=mt))
    plateaus=[]
    p=read(G/'inputs/p43_en_75.json')
    for tag in ('en_a1','en_a2'):
        src=ROOT/f'generated/bp1324/inherited/{tag}.json';pins.append(pin(src));key=read(src)['key'];v=check(p,key,'saved_'+tag);iv=independent(p,key);assert v==iv
        old=read(ROOT/f'results/beampolish_1324_20261116/CASE_{tag}.json')['steps'][0]['conflict']
        assert v['depth']==old['depth']==68
        for side in ('event','earlier'):
            assert all(v[side][k]==x for k,x in old[side].items())
        plateaus.append(dict(tag=tag,check=v))
    n=7;a=3;key,_=keygen(1327007,n,a);pt=[[1,2,1,2],[2,1,0,2],[1,0,2]]
    tiny=dict(n=n,a=a,readers=readers(n,a),ciphertext=encrypt(pt,key,n,a),crib=pt,language='en')
    beam_input(tiny,G/'inputs/tiny.in');keyfile(G/'inputs/tiny.warm',key);write(G/'inputs/tiny.json',tiny)
    call([G/'tiny',G/'inputs/tiny.in',G/'inputs/tiny.warm',G/'outputs/tiny.json','unused'],'tiny_exhaustive',300)
    seal(G/'outputs/tiny.json','tiny');toy=read(G/'outputs/tiny.json');assert toy['status']=='PASS'
    random_checks=[];neighbours=[]
    for li,la in enumerate(('en','fi')):
        p=read(G/f'inputs/p43_{la}_75.json');ans=read(G/f'answers/p43_{la}_75.json');key,_=keygen(1327010+li,43)
        plant=dict(p,ciphertext=encrypt(ans['plaintext'],key,43));write(G/f'inputs/neighbour_{la}.json',plant);write(G/f'answers/neighbour_{la}.json',dict(key=key,plaintext=ans['plaintext']))
        v=check(plant,key,'neighbour_'+la,'neighbourhood',600)
        usage=[sum(row.count(j)for row in plant['crib'])for j in range(27)]
        neighbours.append(dict(language=la,seed=1327010+li,supplied_letter_counts=usage,unused_letters=[j for j,c in enumerate(usage)if not c],**v))
        for j in range(4):
            corrupt,_=keygen(1327020+10*li+j,43);v=check(plant,corrupt,f'random_{la}_{j}');assert v==independent(plant,corrupt);random_checks.append(dict(language=la,index=j,conflicts=v['conflicts'],depth=v['depth']))
    dump('STAGE0',dict(status='PASS',true_keys=rows,plateaus=plateaus,tiny=toy,neighbourhood=neighbours,independent_random_checks=random_checks,pins=pins,objective='Exact number of incompatible unordered pairs of supplied emissions: same origin/different glyph or same glyph/different origin. Zero iff an injective naming exists, extendable to a bijection.',culprits='Union of letters applied strictly before each witness emission in its reset body. Letter0 stays fixed by L1249; witness must include an incorrect variable row. A row outside the union cannot affect either origin.'))
    checkpoint('stage0_complete',status='PASS',neighbourhood_zeros=[v['zero_conflict_move_sets']for v in neighbours])

def fitted_names(p,key):
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    w=np.zeros((p['n'],p['n']),dtype=int)
    for b,row in enumerate(p['crib']):
        d=list(range(p['n']))
        for t,x in enumerate(row):
            if x is None:break
            w[d[p['readers'][x]],p['ciphertext'][b][t]]+=1
            d=[d[(v+1)%p['n']]for v in key['T'][x]]
    rr,cc=linear_sum_assignment(w,maximize=True);q=[-1]*p['n']
    for r,c in zip(rr,cc):q[int(r)]=int(c)
    return dict(q=q,T=key['T'])

def prepare():
    clock('stage1_before',True);assert read(R/'STAGE0.json')['status']=='PASS'
    protocol=dict(utc=utc(),stage1_seconds=300,beam_width=256,objective=read(R/'STAGE0.json')['objective'],culprits=read(R/'STAGE0.json')['culprits'],selection='At each step choose uniformly among eligible variable culprit letters, enumerate every legal L1249 row; minimize conflicts, then maximize first-conflict depth. Reject exact ties. Letter tabu lasts two sweeps. Every30s restart from best and replace one eligible row uniformly. Catalogue traversal starts at seeded random offset. The uniform control uses all26 variable letters instead of culprits.',initial_names='No names supplied to repair or beam. Annealer receives maximum-agreement Hungarian naming from supplied prefixes only, without answer names.',seeds='Corruption1327100+100*language_index+k; search1327200+100*language_index+k, same across arms.',success='At least1007/1027, legal key/exact independent nine-message replay, at k>=8 in one language and successful while both matched controls fail in the same cell. Otherwise stop; do not repair plateaus or generate fresh cohort.',stage2='Only after Stage1 success: two saved EN keys600s each, FI no-loss; at least1EN certificate.',stage3='Only after Stage2 success; separately freeze before fresh plants.',code=[pin(ROOT/'scripts'/x)for x in ('cr1327_search.cpp','cr1327_common.py','cr1327_run.py')])
    dump('PROTOCOL',protocol);rows=[]
    for li,la in enumerate(('en','fi')):
        p=read(G/f'inputs/p43_{la}_75.json');ans=read(G/f'answers/p43_{la}_75.json')
        for k in (3,8,14):
            seed=1327100+100*li+k;rng=random.Random(seed);letters=rng.sample(range(1,27),k);key=json.loads(json.dumps(ans['key']))
            # keygen samples legal endpoints uniformly; condition on differing row.
            for j in letters:
                while True:
                    candidate,_=keygen(rng.randrange(1<<60),43)
                    if candidate['T'][j]!=key['T'][j]:key['T'][j]=candidate['T'][j];break
            key=fitted_names(p,key);tag=f'{la}_k{k}';keyfile(G/f'inputs/{tag}.warm',key);beam_input(p,G/f'inputs/{tag}.in');write(G/f'inputs/{tag}.json',p)
            rows.append(dict(tag=tag,language=la,k=k,corruption_seed=seed,search_seed=1327200+100*li+k,corrupted_letters=letters,start=pin(G/f'inputs/{tag}.warm'),input=pin(G/f'inputs/{tag}.json'),initial=independent(p,key)))
    dump('STAGE1_INPUTS',dict(rows=rows));checkpoint('stage1_prepared',calls=16)

def runone(tag,arm):
    background();clock('stage1_'+tag+'_'+arm,True);plan=read(R/'PROTOCOL.json');spec=next(v for v in read(R/'STAGE1_INPUTS.json')['rows']if v['tag']==tag)
    for old in plan['code']:assert pin(ROOT/old['path'])==old
    p=read(G/f'inputs/{tag}.json');ans=read(G/f'answers/p43_{spec["language"]}_75.json');stem=G/'outputs'/f'{tag}_{arm}';seed=spec['search_seed']
    if arm=='anneal':
        took=call([G/'anneal',G/f'inputs/{tag}.in',G/f'lm_{spec["language"]}.bin',str(stem)+'.out',300,seed,G/f'inputs/{tag}.warm'],tag+'_'+arm,310);seal(str(stem)+'.out',tag+'_'+arm);out=parse(str(stem)+'.out');mt=grade(p,ans,out);raw=dict(proposals=out['proposals'],objective=out['objective'])
    else:
        took=call([G/'repair','repair',G/f'inputs/{tag}.in',G/f'inputs/{tag}.warm',str(stem)+'.json',300,seed,int(arm=='uniform'),30],tag+'_'+arm,310);seal(str(stem)+'.json',tag+'_'+arm);raw=read(str(stem)+'.json');key=dict(q=list(range(43)),T=raw['moves']);assert raw['evaluation']==independent(p,key)
        out=beam(p,key,tag+'_'+arm+'_beam');mt=grade(p,ans,out);raw={k:v for k,v in raw.items()if k!='moves'};raw['beam_depth']=out['depth'];raw['beam_complete']=out['complete']
    row=dict(tag=tag,language=spec['language'],k=spec['k'],arm=arm,wall_seconds=took,grade=mt,search=raw);dump('CASE_'+tag+'_'+arm,row);checkpoint('case_'+tag+'_'+arm,**mt)

def summarize():
    clock('stage1_summary_before');rows=[]
    for spec in read(R/'STAGE1_INPUTS.json')['rows']:
        tag=spec['tag'];arms={arm:read(R/f'CASE_{tag}_{arm}.json')for arm in ('directed','uniform')+(()if spec['k']==3 else('anneal',))};rows.append(dict(tag=tag,language=spec['language'],k=spec['k'],arms=arms))
    win=any(r['k']>=8 and r['arms']['directed']['grade']['success']and not r['arms']['uniform']['grade']['success']and not r['arms']['anneal']['grade']['success']for r in rows)
    dump('STAGE1',dict(success=win,rows=rows,stage2='ADMITTED'if win else'SKIPPED_RULE',stage3='PENDING_STAGE2'if win else'SKIPPED_RULE'))
    checkpoint('stage1_complete',success=win)

def stage1():
    """Run the frozen sixteen native calls in eight two-worker batches."""
    background();clock('stage1_search_before',True)
    plan=read(R/'PROTOCOL.json');specs=read(R/'STAGE1_INPUTS.json')['rows']
    for old in plan['code']:assert pin(ROOT/old['path'])==old
    todo=[(s,arm)for s in specs for arm in ('directed','uniform')+(()if s['k']==3 else('anneal',))]
    for bi in range(0,len(todo),2):
        batch=todo[bi:bi+2];jobs=[]
        for s,arm in batch:
            tag=s['tag'];stem=G/'outputs'/f'{tag}_{arm}';seed=s['search_seed']
            if arm=='anneal':args=[G/'anneal',G/f'inputs/{tag}.in',G/f'lm_{s["language"]}.bin',str(stem)+'.out',300,seed,G/f'inputs/{tag}.warm']
            else:args=[G/'repair','repair',G/f'inputs/{tag}.in',G/f'inputs/{tag}.warm',str(stem)+'.json',300,seed,int(arm=='uniform'),30]
            jobs.append((args,tag+'_'+arm,310))
        times=callpair(jobs)
        for s,arm in batch:
            tag=s['tag'];stem=G/'outputs'/f'{tag}_{arm}';seal(str(stem)+('.out'if arm=='anneal'else'.json'),tag+'_'+arm)
        # Both selections are sealed before the evaluator uses the answer.
        for s,arm in batch:
            tag=s['tag'];stem=G/'outputs'/f'{tag}_{arm}';p=read(G/f'inputs/{tag}.json');ans=read(G/f'answers/p43_{s["language"]}_75.json')
            if arm=='anneal':
                out=parse(str(stem)+'.out');raw=dict(proposals=out['proposals'],objective=out['objective'])
            else:
                raw=read(str(stem)+'.json');key=dict(q=list(range(43)),T=raw['moves']);assert raw['evaluation']==independent(p,key)
                out=beam(p,key,tag+'_'+arm+'_beam');raw={k:v for k,v in raw.items()if k!='moves'};raw['beam_depth']=out['depth'];raw['beam_complete']=out['complete']
            mt=grade(p,ans,out);row=dict(tag=tag,language=s['language'],k=s['k'],arm=arm,wall_seconds=times[tag+'_'+arm],grade=mt,search=raw)
            dump('CASE_'+tag+'_'+arm,row);checkpoint('case_'+tag+'_'+arm,**mt)
        checkpoint('stage1_batch'+str(bi//2),completed=bi+len(batch),total=len(todo))
    summarize()

if __name__=='__main__':
    if sys.argv[1]=='stage0':stage0()
    elif sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='one':runone(*sys.argv[2:4])
    elif sys.argv[1]=='summarize':summarize()
    elif sys.argv[1]=='stage1':stage1()
