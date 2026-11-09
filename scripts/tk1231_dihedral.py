"""Static dihedral copied-window question, separate from dynamic TC closure.
Uses the Stage1 exact case-budget hitting-set/completion infrastructure;
dihedral coordinates still require their own exact all-different modular model.
"""
from tk1231_closure import *
from functools import lru_cache
TC_plant=plant
GROUPS={'D83':[83]}
defs('scripts/nc1227_engine.py',{'perm','witness','cores','cpmodel','extract'},globals())
base_cores=cores
defs('scripts/nc1227_plants.py',{'DSU','plant','null'},globals())
PROVENANCE=ROOT/'generated/ck1225/outputs/tie_provenance.json'
EDGES=[(tuple(e['source']),tuple(e['target']),False) for e in read(PROVENANCE) if e['kind']!='copy']+[(a,b,True) for a,b in edges()]
def obs_ct(ct):return [[(ct[w['i']][w['start']+t],ct[w['j']][w['other_start']+t],(w['j'],w['other_start']+t)) for t in range(w['length'])] for w in W]
observations=obs_ct
def word_map(word,maps):
    out={}
    for g in range(83):
        x=g;support=set()
        for j,sign in word:
            mm=maps[j][sign]
            if x not in mm:break
            y,cells=mm[x];support.update(cells);x=y
        else:out[g]=(x,tuple(sorted(support)))
    return out
def dihedral_cores(obs):
    cs,why=base_cores(obs,'D83');cs=set(cs);new=collections.Counter();maps=[]
    def add(c,reason):
        c=tuple(sorted(set(c)))
        if c:cs.add(c);new[reason]+=1
    for row in obs:
        forward={};back={}
        for g,h,c in row:
            forward.setdefault(g,(h,(c,)));back.setdefault(h,(g,(c,)))
        maps.append({1:forward,-1:back})
        fixed=[c for g,h,c in row if g==h];moved=[c for g,h,c in row if g!=h]
        for a,b in itertools.combinations(fixed,2):
            # Two distinct fixed glyphs, rather than two observations of one.
            ga=next(g for g,h,c in row if c==a);gb=next(g for g,h,c in row if c==b)
            if ga!=gb:
                for c in moved:add([a,b,c],'D83_TWO_FIXED_MOVED')
    rotations=[]
    for i in range(len(obs)):
        rotations.append(('square'+str(i),word_map([(i,1),(i,1)],maps)))
    for i in range(len(obs)):
        for j in range(i):
            rotations.append((f'comm{i}_{j}',word_map([(i,1),(j,1),(i,-1),(j,-1)],maps)))
    # Every square and commutator is a rotation of an odd prime83-gon.
    # Such a rotation is identity or has one83cycle: no fixed/moved mix,
    # and no supported nontrivial cycle of any other length.
    for label,mm in rotations:
        fixed=[s for g,(h,s) in mm.items() if g==h];moved=[s for g,(h,s) in mm.items() if g!=h]
        for a in fixed:
            for b in moved:add(a+b,'D83_ROTATION_FIXED_MOVED')
        for g in mm:
            seen={};path=[];x=g
            while x in mm and x not in seen:
                seen[x]=len(path);h,s=mm[x];path.append(s);x=h
            if x in seen:
                cycle=path[seen[x]:]
                if len(cycle) not in (1,83):add(sum(cycle,()),'D83_ROTATION_CYCLE')
    # All these derived rotations commute; each supported disagreement is
    # a certificate independent of naming, orientations and numerical q.
    for i,(name,A) in enumerate(rotations):
        if not A:continue
        for _,B in rotations[:i]:
            for g in A.keys()&B.keys():
                a,sa=A[g];b,sb=B[g]
                if a in B and b in A:
                    aa,saa=B[a];bb,sbb=A[b]
                    if aa!=bb:add(sa+sb+saa+sbb,'D83_DERIVED_ROTATIONS_COMMUTE')
    minimal=[]
    for c in sorted(cs,key=lambda c:(len(c),c)):
        sc=set(c)
        if not any(set(d)<=sc for d in minimal if len(d)<=len(c)):minimal.append(c)
    return minimal,dict(why)|dict(new)
def solve_d(obs,pool,cap=2,known=None,decision6=False):
    from tk1231_dsat import static_sat
    tick=time.monotonic();cs,why=dihedral_cores(obs);h=hitting(cs,POOLS[pool],max(.001,cap-(time.monotonic()-tick)))
    if h['status']=='INFEASIBLE':return dict(status='INFEASIBLE_POOL',lower=None,upper=None,k_min=None,cores=cs,reasons=why,seconds=time.monotonic()-tick,at_most6_refuted=True)
    rr=static_sat(obs,POOLS[pool],max(.001,cap-(time.monotonic()-tick)),known,n=83,lower0=h['lower'],cores=cs,decision6=decision6)
    return rr|dict(cores=cs,reasons=why,seconds=time.monotonic()-tick)

def freeze():
    clock('stage4c_freeze',True)
    from tk1231_dsat import oracle
    oracle('D83_GAUGE_ORACLE1231');assert read(R/'D83_GAUGE_ORACLE1231.json')['status']=='PASS'
    dump('D83_FREEZE1231',dict(utc=utc(),code=[pin(ROOT/p) for p in ['scripts/tk1231_dihedral.py','scripts/tk1231_dsat.py','scripts/tk1231_closure.py','scripts/tk1231_completion.py','scripts/nc1227_engine.py','scripts/nc1227_plants.py']],source=pin(R/'SOURCES1231.json'),backend='Z3 '+__import__('z3').get_version_string(),small_oracle=pin(R/'D83_GAUGE_ORACLE1231.json'),provenance=pin(PROVENANCE),seed_base=4231700000,pools=list(POOLS),plants_per_pool=200,counts=[0,1,2,4],languages=['EN','FI'],case_cap=3,nulls=200,null_cap=2,power='Allzero minima0; allphysical upper<=count;>=18/20 at1and2 per language/pool. Unknown is failure. Labels only if powered.',actual_cap=300,actual_reserve_seconds=390,synthetic_stop='Stop new plant/null cases390seconds before the20minutecloseout cutoff; unrun controls count as failures for POWERED. Preserve a full300second two-pool structural decision wave plus freeze/checkpoint overhead.',model='Unchanged1227static common-naming dihedral window law; separate from dynamicTC run-splitting. Stage1case-wide exact hitting is reused; chart coloring alone cannot enforce dihedral group membership. Incremental binary-coordinate SAT enforces exact dihedral modular additions and all-different naming; no unsound transfer of dynamicTC cuts. Twelve independent exhaustive small static group cases must pass before fresh plants.',Eye='Only after a separate pushed D83_ACTUAL_FREEZE1231; one<=6decision perpool, no decode.'))
    checkpoint('stage4c static dihedral sensitivity freeze')
def plant_job(job):
    pool,i=job;pi=list(POOLS).index(pool);lang=['EN','FI'][i%2];count=[0,1,2,4][(i//2)%4];seed=4231700000+pi*1000+i
    if (DEADLINE-dt.timedelta(minutes=20)-dt.datetime.now(dt.timezone.utc)).total_seconds()<390:return dict(pool=pool,language=lang,count=count,ordinal=i//8,seed=seed,k_min=None,lower=0,upper=None,localized=False,seconds=0,status='NOT_RUN_TIME_LIMIT')
    clock('D83plant:'+str(seed),True)
    obs,a=plant(lang,seed,'D83',count,pool);assert witness(obs,a['key'],a['V']);r=solve_d(obs,pool,3,a);assert r['upper'] is not None and r['upper']<=count and (count!=0 or r['k_min']==0);tag=f'd83_{pool}_{i}';write(G/f'inputs/{tag}.json',dict(obs=obs));write(G/f'answers/{tag}.json',a);write(G/f'outputs/{tag}.json',r)
    return dict(pool=pool,language=lang,count=count,ordinal=i//8,seed=seed,k_min=r['k_min'],lower=r['lower'],upper=r['upper'],localized=r['k_min']==count,seconds=r['seconds'],status=r['status'])
def null_job(job):
    pool,i=job
    if (DEADLINE-dt.timedelta(minutes=20)-dt.datetime.now(dt.timezone.utc)).total_seconds()<390:return dict(pool=pool,i=i,minimum=None,lower=0,upper=None,status='NOT_RUN_TIME_LIMIT')
    seed=4231750000+i;obs,a=plant(['EN','FI'][i%2],seed,'D83',0);no=null(obs,seed+1000);r=solve_d(no,pool,2);tag=f'd83_null_{pool}_{i}';write(G/f'inputs/{tag}.json',dict(obs=no));write(G/f'outputs/{tag}.json',r)
    return dict(pool=pool,i=i,seed=seed,minimum=r['k_min'],lower=r['lower'],upper=r['upper'],status=r['status'],seconds=r['seconds'])

def run():
    from concurrent.futures import ThreadPoolExecutor
    pushed('D83_FREEZE1231');clock('stage4c_synthetics',True);rows=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
      for r in ex.map(plant_job,[(pool,i) for i in range(200) for pool in POOLS]):
        rows.append(r)
        if len(rows)%20==0:dump('D83_PROGRESS1231',dict(rows=rows));print('D83plants',len(rows),flush=True)
    powers=[]
    for pool in POOLS:
        rr=[r for r in rows if r['pool']==pool];loc={lang:{str(c):sum(r['localized'] for r in rr if r['language']==lang and r['count']==c and r['ordinal']<20) for c in [1,2]} for lang in ['EN','FI']}
        powers.append(dict(pool=pool,localization=loc,POWERED=len(rr)==200 and all(r['k_min']==0 for r in rr if r['count']==0) and all(v>=18 for z in loc.values() for v in z.values())))
    dump('D83_PILOT1231',dict(rows=rows,powers=powers));checkpoint('stage4c dihedral synthetic power')
    jobs=[(pool,i) for i in range(200) for pool in POOLS];nn=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
      for rr in ex.map(null_job,jobs):
        nn.append(rr)
        if len(nn)%20==0:dump('D83_NULL_PROGRESS1231',dict(rows=nn));print('D83nulls',len(nn),flush=True)
    from tk1231_stage2 import quant
    qs=[]
    for pool in POOLS:
        rr=[r for r in nn if r['pool']==pool and r['status']!='NOT_RUN_TIME_LIMIT']
        if rr:qs.append(dict(pool=pool,n=len(rr),q01=quant(rr,.01),q05=quant(rr,.05)))
    dump('D83_NULLS1231',dict(rows=nn,quantiles=qs));checkpoint('stage4c dihedral null distributions')
def freeze_actual():
    clock('stage4c_actual_freeze',True)
    dump('D83_ACTUAL_FREEZE1231',dict(utc=utc(),model=pin(R/'D83_FREEZE1231.json'),pilot=pin(R/'D83_PILOT1231.json'),power=read(R/'D83_PILOT1231.json')['powers'],nulls=pin(R/'D83_NULLS1231.json'),Eye=read(R/'PINS1231.json')['Eye_metadata_only'],cap=300,workers=2,call='One exact<=6structural decision perpool; bounds and scalar legal witness replay; label onlyifpowered. No plaintext or decode.'))
    checkpoint('stage4c dihedral six-cell Eye freeze')
def actual_job(job):
    pool,obs,power=job;clock('D83Eye:'+pool,True)
    if (DEADLINE-dt.timedelta(minutes=20)-dt.datetime.now(dt.timezone.utc)).total_seconds()<320:return dict(pool=pool,status='NOT_RUN_TIME_LIMIT',powered=False)
    r=solve_d(obs,pool,300,decision6=True);write(G/f'outputs/d83_Eye_{pool}.json',r)
    if r['status']=='INFEASIBLE_POOL':r['at_most6_refuted']=True
    if r.get('key'):assert witness(obs,r['key'],r['V'])
    row={k:r.get(k) for k in ['status','lower','upper','k_min','V','seconds','at_most6_refuted','at_most6_feasible']};row.update(pool=pool,powered=power,label='AT_MOST6_REFUTED' if power and r.get('at_most6_refuted') else None);return row
def actual():
    from concurrent.futures import ThreadPoolExecutor
    pushed('D83_ACTUAL_FREEZE1231');clock('stage4c_actual',True);f=read(R/'D83_ACTUAL_FREEZE1231.json');meta=f['Eye'];p=Path(meta['path']);p=p if p.is_absolute() else ROOT/p;assert pin(p)==meta;packet=read(p);ct=packet.get('ciphertext',packet.get('ct'));obs=obs_ct(ct);rows=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
      for row in ex.map(actual_job,[(pool,obs,next(p for p in f['power'] if p['pool']==pool)['POWERED']) for pool in POOLS]):rows.append(row);print(row,flush=True)
    dump('D83_ACTUAL1231',dict(rows=rows));checkpoint('stage4c static dihedral six-cell bounds')
if __name__=='__main__':globals()[sys.argv[1]]()
