"""Fresh-source dihedral puzzle tail with rotation-subgroup certificates."""
from tk1229_closure import *
from functools import lru_cache
TC_plant=plant
GROUPS={'D83':[83]}
defs('scripts/nc1227_engine.py',{'perm','witness','cores','cpmodel','extract'},globals())
base_cores=cores
defs('scripts/nc1227_plants.py',{'DSU','plant','null'},globals())
# Exactly the pinned non-copy opening/mask edges, not any ciphertext values.
PROVENANCE=ROOT/'generated/ck1225/outputs/tie_provenance.json'
EDGES=[(tuple(e['source']),tuple(e['target']),False) for e in read(PROVENANCE) if e['kind']!='copy']+[(a,b,True) for a,b in edges()]
def obs_ct(ct):
    return [[(ct[w['i']][w['start']+t],ct[w['j']][w['other_start']+t],(w['j'],w['other_start']+t)) for t in range(w['length'])] for w in W]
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
    tick=time.monotonic();cs,why=dihedral_cores(obs);h=hitting(cs,POOLS[pool],min(.5,cap));lower=h['lower'];upper=None;best=None;key=None
    if h['status']=='INFEASIBLE':return dict(status='INFEASIBLE_POOL',lower=None,upper=None,k_min=None,cores=cs,reasons=why,seconds=time.monotonic()-tick)
    if known is not None and witness(obs,known['key'],known['V']):upper=len(known['V']);best=known['V'];key=known['key']
    if upper is None:
        vv=sorted({c for row in obs for g,z,c in row if g!=z});kk=dict(names=list(range(83)),lens=[83],q=[0]*len(obs),sign=[1]*len(obs))
        if set(vv)<=set(POOLS[pool]):assert witness(obs,kk,vv);upper=len(vv);best=vv;key=kk
    decisions=[]
    if lower!=upper and time.monotonic()-tick<cap:
        m,x,params,v,split=cpmodel(obs,'D83',POOLS[pool],cs,capcost=6 if decision6 else upper)
        if not decision6:m.minimize(sum(v.values()))
        if known:
            inv={g:i for i,g in enumerate(known['key']['names'])}
            for g,z in enumerate(x):
                if z is not None:m.add_hint(z,inv[g])
            for c,z in v.items():m.add_hint(z,int(c in set(map(tuple,known['V']))))
        assert not m.validate(),m.validate();s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,cap-(time.monotonic()-tick));s.parameters.random_seed=1229
        st=s.solve(m);decisions.append(dict(status=s.status_name(st),cost_cap=6 if decision6 else upper,objective_bound=s.best_objective_bound))
        if st==cp_model.INFEASIBLE:
            if decision6:lower=max(lower,7)
            else:return dict(status='INFEASIBLE_POOL',lower=None,upper=None,k_min=None,cores=cs,reasons=why,decisions=decisions,seconds=time.monotonic()-tick)
        else:
            if not decision6:lower=max(lower,math.ceil(s.best_objective_bound-1e-7))
            if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                vv=sorted(c for c,z in v.items() if s.value(z));kk=extract(s,x,params,split,'D83');assert witness(obs,kk,vv)
                if upper is None or len(vv)<upper:upper=len(vv);best=vv;key=kk
    return dict(status='OPTIMAL' if upper is not None and lower==upper else 'UNKNOWN',lower=lower,upper=upper,k_min=upper if lower==upper else None,V=best,key=key,cores=cs,reasons=why,decisions=decisions,seconds=time.monotonic()-tick,at_most6_refuted=lower>6,count_cap=1)
def freeze():
    clock('stage3b_start',True)
    dump('D83_PILOT_FREEZE1229',dict(utc=utc(),code=[pin(ROOT/p) for p in ['scripts/tk1229_common.py','scripts/tk1229_model.py','scripts/tk1229_closure.py','scripts/tk1229_dihedral.py','scripts/nc1227_engine.py','scripts/nc1227_plants.py']],source=pin(R/'SOURCES1229.json'),provenance=pin(PROVENANCE),deadline=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=40)).isoformat(),plant_seeds=[4123510000,4123519999],null_seeds=[4123520000,4123529999],per_pool=dict(EN=100,FI=100,counts=[0,1,2,4],each_count=25,cap_seconds=2),rule='Allzero k=0, all replayed legal upper<=count, at least18/20 per language at1,2 whose planted mask is certified optimal. Unknown counts as failure.',nulls=dict(count=200,generator='Unchanged1227 independent target relabel per window; same patterns/coordinates, not necessarily realizable full bodies',cap_seconds=1),new_certificates='Every squared map and commutator lies in the common prime83 rotation subgroup; all derived rotations commute, have no fixed/moved mix, and only1or83cycles. Two distinct reflection fixed glyphs plus a moved glyph are impossible.',Eye='Only after a separate pushed D83_ACTUAL_FREEZE1229 with plant/null distributions. One bounded k<=6/minimum call in eachP_S3/P_ALL, even if unpowered, but no fit label unless powered. No decoder or job submission.',actual_cap_seconds=420))
    checkpoint('stage3b fresh dihedral power and algebraic certificate freeze')
def run():
    pushed('D83_PILOT_FREEZE1229');pushed('D83_ADAPTER1229');f=read(R/'D83_PILOT_FREEZE1229.json');deadline=dt.datetime.fromisoformat(f['deadline'])-dt.timedelta(minutes=16);rows=[];nn=[]
    for pi,pool in enumerate(['P_S3','P_ALL']):
        for i in range(200):
            if dt.datetime.now(dt.timezone.utc)>=deadline:break
            clock('D83plant:'+str(i));lang=['EN','FI'][i%2];count=[0,1,2,4][(i//2)%4];seed=4123514000+pi*1000+i
            obs,a=plant(lang,seed,'D83',count,pool);assert witness(obs,a['key'],a['V']);r=solve_d(obs,pool,2,a)
            assert r['upper'] is not None and r['upper']<=count and (count!=0 or r['k_min']==0)
            tag=f'd83_{pool}_{i}';write(G/f'inputs/{tag}.json',dict(obs=obs));write(G/f'answers/{tag}.json',a);write(G/f'outputs/{tag}.json',r)
            rows.append(dict(pool=pool,language=lang,count=count,ordinal=i//8,seed=seed,k_min=r['k_min'],lower=r['lower'],upper=r['upper'],localized=r['k_min']==count,seconds=r['seconds']))
            if i%20==19:print('D83',pool,'plants',i+1,flush=True);dump('D83_PROGRESS1229',dict(utc=utc(),rows=rows))
    # The same nulls are used for both release pools.
    for i in range(200):
        if dt.datetime.now(dt.timezone.utc)>=dt.datetime.fromisoformat(f['deadline'])-dt.timedelta(minutes=15):break
        obs,a=plant(['EN','FI'][i%2],4123524000+i,'D83',0);no=null(obs,4123525000+i);write(G/f'inputs/d83_null{i}.json',dict(obs=no))
        for pool in ['P_S3','P_ALL']:
            r=solve_d(no,pool,1);write(G/f'outputs/d83_null_{pool}_{i}.json',r);nn.append(dict(pool=pool,i=i,k_min=r['k_min'],lower=r['lower'],upper=r['upper'],status=r['status']))
        if i%20==19:print('D83 nulls',i+1,flush=True)
    power=[]
    for pool in ['P_S3','P_ALL']:
        rr=[r for r in rows if r['pool']==pool];loc={lang:{str(c):sum(r['localized'] for r in rr if r['language']==lang and r['count']==c and r['ordinal']<20) for c in [1,2]} for lang in ['EN','FI']}
        power.append(dict(pool=pool,plants=len(rr),localization=loc,POWERED=len(rr)==200 and all(v>=18 for z in loc.values() for v in z.values())))
    dump('D83_PILOT1229',dict(utc=utc(),rows=rows,power=power,nulls=nn,qualified_sources=True))
    checkpoint('stage3b dihedral synthetic power and null distributions')
def freeze_actual():
    clock('stage3b_actual_freeze',True);p=read(R/'D83_PILOT1229.json');f=read(R/'D83_PILOT_FREEZE1229.json')
    dump('D83_ACTUAL_FREEZE1229',dict(utc=utc(),pilot=pin(R/'D83_PILOT1229.json'),power=p['power'],Eye=read(R/'SKEL_FREEZE1229.json')['Eye'],code=[pin(ROOT/'scripts/tk1229_dihedral.py'),pin(ROOT/'scripts/nc1227_engine.py')],pools=['P_S3','P_ALL'],cap_seconds=420,method='Dihedral-specific sound cuts plus exact finite CP-SAT<=6 decision at half budget, then minimum optimization in the remaining budget if unresolved. Combine only proved lower bounds and scalar-replayed legal upper witnesses. Identity full-pool transport supplies a universal upper. Unknown remains UNKNOWN.',labels='Only if source-qualified and powered; unresolved threshold is UNRESOLVED. No recovery call.',deadline=f['deadline']))
    checkpoint('stage3b dihedral Eye structural freeze')
def actual():
    pushed('D83_ACTUAL_FREEZE1229');clock('stage3b_actual',True);f=read(R/'D83_ACTUAL_FREEZE1229.json');ep=f['Eye'];assert pin(Path(ep['path']))==ep;obj=read(ep['path']);ct=obj.get('ciphertext',obj.get('ct'));obs=obs_ct(ct);rows=[]
    for pool in ['P_S3','P_ALL']:
        clock('D83Eye:'+pool,True);remaining=(dt.datetime.fromisoformat(f['deadline'])-dt.datetime.now(dt.timezone.utc)).total_seconds();cap=min(420,max(.1,remaining-20));tick=time.monotonic();r=solve_d(obs,pool,cap/2,decision6=True)
        if r['status']=='INFEASIBLE_POOL':r['at_most6_refuted']=True
        if r['status']=='UNKNOWN' and cap-(time.monotonic()-tick)>.1:
            known=dict(key=r['key'],V=r['V']) if r.get('key') is not None else None
            other=solve_d(obs,pool,cap-(time.monotonic()-tick),known=known)
            first=dict(r)
            if other['status']=='INFEASIBLE_POOL':r=other|dict(at_most6_refuted=True)
            else:
                if other.get('upper') is not None and (r.get('upper') is None or other['upper']<r['upper']):r=dict(other)
                r['lower']=max(first['lower'],other['lower']);r['at_most6_refuted']=r['lower']>6
                r['status']='OPTIMAL' if r.get('upper') is not None and r['lower']==r['upper'] else 'UNKNOWN';r['k_min']=r['upper'] if r['status']=='OPTIMAL' else None
            r['six_decision']=first;r['minimum_optimization']=other
        r['seconds']=time.monotonic()-tick
        full=G/f'outputs/D83Eye_{pool}.json';write(full,r)
        pr=next(p for p in f['power'] if p['pool']==pool);rows.append({k:v for k,v in r.items() if k not in ('cores','six_decision','minimum_optimization')}|dict(pool=pool,powered=pr['POWERED'],label='UNRESOLVED' if pr['POWERED'] and r['k_min'] is None else None,full=pin(full)))
        dump('D83_ACTUAL1229',dict(utc=utc(),rows=rows));print('D83 Eye',pool,r['lower'],r['upper'],r['at_most6_refuted'],r['seconds'],flush=True)
    checkpoint('stage3b dihedral Eye bounds and six-cell decision')
def amend():
    dump('D83_ADAPTER1229',dict(utc=utc(),code=pin(Path(__file__)),error='First zero-change synthetic packet stopped in the copied generator: observations returned pairs instead of target-tagged triples. No completed plant or minimum result; error preserved.',error_log=pin(G/'dihedral.log'),fix='Bind the copied generator observations to the target-tagged dihedral adapter.',fresh_plant_bases=[4123514000,4123515000],fresh_null_bases=[4123524000,4123525000],deadline_unchanged=read(R/'D83_PILOT_FREEZE1229.json')['deadline']))
    checkpoint('stage3b target-tag adapter correction and fresh seed blocks')
if __name__=='__main__':globals()[sys.argv[1]]()
