"""Reproduce ef1247 algebra checks, prospective power pilot and Eye measurements.

Run with the repository venv Python; all work is serial, library threads = one.
No cipher decoder, unknown key inference, long job or external input is used.
"""
from ef1247_measure import *
import argparse, numpy as np, scipy.stats

KINDS=['C0','support2','support3','support5','support10','cycle83','affine83','split41_42','involutions']
METRICS=['fixed_rate','closed_cycles','nontrivial_cycles','open_chains','max_closed_cycle','max_chain','unequal_cycle_maps','max_order_divisor','comm_failed','comm_rate','comm_signed','largest_component','components','union_vertices','triangle_defined','triangle_failed','max_moved_lower','affine_forbidden_cycles','cyclic83_obstructions','histogram_chi2','labels','doubles']
def key(kind,rng):
    deck=list(range(N));rng.shuffle(deck);actions=[]
    # Each key has a freshly random common coordinate frame; cycle shapes and
    # orbit statements are invariant to this frame and to glyph names.
    frame=list(range(N));rng.shuffle(frame);inv=[0]*N
    for x,y in enumerate(frame):inv[y]=x
    for a in range(27):
        u=list(range(N))
        if kind=='C0':rng.shuffle(u)
        elif kind.startswith('support'):
            k=int(kind[7:]);sites=rng.sample(range(N),k)
            # Uniform derangement on the selected support, including all cycle
            # types (not just a single k-cycle). k=2 has its unique swap.
            while True:
                image=sites[:];rng.shuffle(image)
                if all(x!=y for x,y in zip(sites,image)):break
            for x,y in zip(sites,image):u[x]=y
        elif kind=='cycle83':
            k=rng.randrange(N);u=[(x+k)%N for x in range(N)]
        elif kind=='affine83':
            k=rng.randrange(1,N);b=rng.randrange(N);u=[(k*x+b)%N for x in range(N)]
        elif kind=='split41_42':
            for sites in (list(range(41)),list(range(41,N))):
                image=sites[:];rng.shuffle(image)
                for x,y in zip(sites,image):u[x]=y
        elif kind=='involutions':
            sites=list(range(N));rng.shuffle(sites)
            # A uniform involution, sampled by the exact counting recurrence.
            counts=[1,1]
            for n in range(2,N+1):counts.append(counts[-1]+(n-1)*counts[-2])
            while sites:
                n=len(sites);x=sites.pop()
                if n==1 or rng.randrange(counts[n])<counts[n-1]:continue
                j=rng.randrange(len(sites));y=sites.pop(j);u[x]=y;u[y]=x
        else:raise ValueError(kind)
        actions.append([frame[u[inv[x]]] for x in range(N)])
    return deck,actions

def encode(text,deck,actions):
    ac=np.array(actions,dtype=np.int16);ct=[];states=[]
    for row in text:
        d=np.array(deck,dtype=np.int16);out=[];hist=[]
        for a in row:
            hist.append(d.tolist());out.append(int(d[3*a]));d=d[ac[a]]
        hist.append(d.tolist());ct.append(out);states.append(hist)
    return ct,states
def prod(actions,text):
    u=list(range(N))
    for a in text:u=[u[x] for x in actions[a]]
    return u
def invlist(a):
    v=[0]*len(a)
    for x,y in enumerate(a):v[y]=x
    return v
def transport(d,e):
    return {x:e[i] for i,x in enumerate(d)}
def known_check():
    checkpoint('stage2_before')
    tests=[];total_arrows=0;total_outputs=0
    for seed in range(1247000000,1247000030):
        rng=random.Random(seed);deck,actions=key('C0',rng)
        text=[[rng.randrange(27) for _ in range(190)] for b in range(2)]
        text[0][110:150]=text[0][25:65];text[1][70:110]=text[0][25:65]
        windows=[dict(id=0,i=0,s=25,j=0,t=110,n=40),dict(id=1,i=0,s=25,j=1,t=70,n=40)]
        ct,states=encode(text,deck,actions)
        # Independent physical card-location update, inverse to the pull deck.
        for row,out in zip(text,ct):
            loc=invlist(deck)
            for a,y in zip(row,out):
                assert loc[y]==3*a
                inverse=invlist(actions[a]);loc=[inverse[x] for x in loc]
        maps,_=extract(ct,windows,'raw')
        for w in maps:
            d=states[w['i']][w['s']];e=states[w['j']][w['t']]
            true=transport(d,e)
            assert all(true[x]==y for x,y in w['f'].items())
            if w['i']==w['j']:
                product=prod(actions,text[w['i']][w['s']:w['t']])
                expected={d[x]:d[product[x]] for x in range(N)}
            else:
                p=prod(actions,text[w['i']][:w['s']]);q=prod(actions,text[w['j']][:w['t']]);ip=invlist(p)
                product=[q[ip[x]] for x in range(N)]
                expected={deck[x]:deck[product[x]] for x in range(N)}
            assert expected==true
            assert shape(true)['cycle_lengths']==shape(dict(enumerate(product)))['cycle_lengths']
            total_arrows+=len(w['f'])
        # Unequal-letter state recurrence, and the relative map's cycle type.
        for a,b in [(0,1),(2,2),(5,17)]:
            d,e=states[0][23],states[1][54];id0=invlist(d)
            delta=[id0[x] for x in e];ia=invlist(actions[a])
            dp=[d[x] for x in actions[a]];ep=[e[x] for x in actions[b]]
            actual=[invlist(dp)[x] for x in ep]
            expected=[ia[delta[x]] for x in actions[b]]
            assert actual==expected
        total_outputs+=sum(map(len,text));tests.append(dict(seed=seed,windows=2,pass_=True))
    # Known finite shape and composition tests exercise chains, fixed points,
    # noncommuting maps and triangles, not just implementation-mirror tests.
    z=shape({0:1,1:0,2:2,3:4,4:5})
    assert z['cycle_lengths']==[1,2] and z['chain_lengths']==[2] and z['moved_lower']==5
    assert compose({1:2,2:0,0:1},{0:2,2:0})=={0:0,2:1}
    dump('ALGEBRA_CHECK',dict(cases=30,windows=60,arrows_checked=total_arrows,physical_outputs_checked=total_outputs,zero_mismatches=True,tests=tests,
      convention='D maps sites to glyphs, emits D[3*a], then D <- D o U_a; composition FG=F o G',
      same_body='M=D_p W_pq D_p^-1',cross_body='M=D0 P_j P_i^-1 D0^-1',delta='Delta_next=U_a^-1 Delta U_b'))
    checkpoint('stage2_complete',cases=30,arrows=total_arrows)

def controls_one(selection,kind,seed,noise):
    rng=random.Random(seed);windows=geometry()[selection]
    text,sourceinfo=source(windows,rng,noise,selection)
    deck,actions=key(kind,rng);ct,states=encode(text,deck,actions)
    measures={p:measure(ct,windows,p) for p in POLICIES if p!='raw'}
    # Quantify retained arrows that cease to be true entrance transports after
    # near-copy edits; do not call these algorithmic cores plaintext-certified.
    wrong={}
    for policy,meas in measures.items():
        wrong[policy]=sum(y!=states[w['j']][w['t']][invlist(states[w['i']][w['s']])[x]] for w in meas['maps'] for x,y in w['arrows'])
    return dict(selection=selection,kind=kind,seed=seed,noise=noise,source=sourceinfo,
      metrics={p:x['metrics'] for p,x in measures.items()},wrong_retained_arrows=wrong)

def auc(a,b):
    if not a or not b:return None
    return sum((x>y)+.5*(x==y) for x in a for y in b)/(len(a)*len(b))
def pilot():
    checkpoint('stage3_before')
    assert read(str((BASE_R/'ALGEBRA_CHECK.json').relative_to(ROOT)))['zero_mismatches']
    rows=[];start=time.monotonic()
    for selection in geometry():
        for noise in (0,2):
            for ki,kind in enumerate(KINDS):
                for i in range(10):
                    seed=SEED_SHIFT+1247100000+100000*(selection=='D1242')+10000*noise+100*ki+i
                    rows.append(controls_one(selection,kind,seed,noise))
                print('pilot',selection,noise,kind,flush=True)
    write(G/'pilot_rows.json',rows)
    aggregate_pilot(rows,time.monotonic()-start)

def aggregate_pilot(rows, generation_seconds=None):
    """Deterministic report rebuild from completed rows; draws no new packet."""
    powers=[]
    for sel in geometry():
        for noise in (0,2):
            for policy in [p for p in POLICIES if p!='raw']:
                for metric in METRICS:
                    a=[r['metrics'][policy][metric] for r in rows if r['selection']==sel and r['noise']==noise and r['kind']=='C0']
                    a=[float(x) for x in a if x is not None]
                    comparisons=[]
                    for kind in KINDS[1:]:
                        b=[r['metrics'][policy][metric] for r in rows if r['selection']==sel and r['noise']==noise and r['kind']==kind]
                        b=[float(x) for x in b if x is not None]
                        area=auc(a,b);separation=max(area,1-area) if area is not None else None
                        p=float(scipy.stats.mannwhitneyu(a,b,alternative='two-sided',method='asymptotic').pvalue) if len(a)>=2 and len(b)>=2 else None
                        if p is not None and not math.isfinite(p):
                            assert len(set(a+b))==1, (sel,noise,policy,metric,kind,a,b)
                            p=1.0  # Identical constants contain no separation.
                        powered=len(a)>=8 and len(b)>=8 and separation>=.8 and p<=.05
                        need=None
                        if len(a)>1 and len(b)>1:
                            delta=abs(float(np.mean(a)-np.mean(b)));var=(float(np.var(a,ddof=1))+float(np.var(b,ddof=1)))/2
                            if delta>0:need=max(2,math.ceil(2*(1.959964+.841621)**2*var/delta**2))
                        comparisons.append(dict(kind=kind,auc=area,pilot_p=p,n_C0=len(a),n_C1=len(b),powered=powered,estimated_independent_packets_per_arm_80pct=need,
                           C0_range=[min(a),max(a)] if a else None,C1_range=[min(b),max(b)] if b else None))
                    powers.append(dict(selection=sel,noise=noise,policy=policy,metric=metric,powered=any(c['powered'] for c in comparisons),comparisons=comparisons))
    files=[]
    for selection in geometry():
        for noise in (0,2):
            name=f'POWER_{selection}_noise{noise}'
            dump(name,dict(powers=[p for p in powers if p['selection']==selection and p['noise']==noise]))
            files.append(name+'.json')
    dump('POWER_PILOT',dict(packets=len(rows),packets_per_cell=10,kinds=KINDS,noise_cells=[0,2],generation_seconds=generation_seconds,files=files,
       rule='>=8/10 defined per arm; orientation-free AUC>=0.8 and two-sided Mann-Whitney p<=.05 against at least one C1 kind. Descriptive instrument selection, not a fresh confirmatory claim.',
       sample_size_rule='Normal two-sample mean planning approximation, equal independent packet counts, alpha=.05 two-sided, 80% power; not an estimate of extra Eye characters. Undefined/zero observed effects have no finite estimate.',powered_metrics=sum(p['powered'] for p in powers)))
    checkpoint('stage3_complete',packets=len(rows),powered=sum(p['powered'] for p in powers))

def eyes(count=200,rows=None):
    checkpoint('stage4_before')
    # The historical list must already be committed before this stage.
    import subprocess
    subprocess.run(['git','cat-file','-e','HEAD:notes/EYE_FACTS.md'],cwd=ROOT,check=True)
    index=read(str((R/'POWER_PILOT.json').relative_to(ROOT)))
    powers=[p for file in index['files'] for p in read(str((R/file).relative_to(ROOT)))['powers']]
    if rows is None:
        rows=[]
        for selection in geometry():
            for noise in (0,2):
                for i in range(count):
                    rows.append(controls_one(selection,'C0',SEED_SHIFT+1247400000+100000*(selection=='D1242')+10000*noise+i,noise))
                print('main C0',selection,noise,count,flush=True)
    write(G/'C0_rows.json',rows)
    ct=eye();observed={};comparisons=[]
    for sel,windows in geometry().items():
        observed[sel]={p:measure(ct,windows,p) for p in POLICIES}
        for power in powers:
            if power['selection']!=sel:continue
            policy,noise,metric=power['policy'],power['noise'],power['metric']
            value=observed[sel][policy]['metrics'][metric]
            a=[r['metrics'][policy][metric] for r in rows if r['selection']==sel and r['noise']==noise and r['metrics'][policy][metric] is not None]
            low,high=(np.quantile(a,[.025,.975],method='inverted_cdf').tolist() if a else (None,None))
            lo=(1+sum(x<=value for x in a))/(len(a)+1) if value is not None and a else None
            hi=(1+sum(x>=value for x in a))/(len(a)+1) if value is not None and a else None
            comparisons.append(dict(selection=sel,noise=noise,policy=policy,metric=metric,value=value,C0_n=len(a),C0_central95=[low,high],C0_median=float(np.median(a)) if a else None,
               outside=value is not None and bool(a) and (value<low or value>high),two_sided_p=min(1.,2*min(lo,hi)) if lo is not None else None,pilot_powered=power['powered']))
    # Family-wise adjustment within the explicitly selected primary 0/2-noise
    # two-selection core1071 menu. Secondary policies remain sensitivities.
    primary=[c for c in comparisons if c['policy']=='core1071' and c['pilot_powered'] and c['two_sided_p'] is not None]
    last=0.
    for rank,c in enumerate(sorted(primary,key=lambda c:c['two_sided_p'])):
        last=max(last,min(1.,(len(primary)-rank)*c['two_sided_p']));c['holm_primary_p']=last
    write(G/'eye_details.json',observed)
    dump('EYE_COMPARISON',dict(C0_packets=len(rows),per_selection_noise=count,comparisons=comparisons,
        primary_menu_size=len(primary),primary_Holm='all powered core1071 measurements across both selections and both noise rates',
        multiple_testing='Central95 outliers are descriptive facts about this matched prior; only Holm<=.05 is family-wise significant in the primary menu. No cipher SIGNAL or recovery credit.'))
    # Compact per-window facts and all witnesses, with bulky composite paths in
    # the ignored full detail file.
    compact_eyes(observed)
    source_path='results/near_class_replication_20261025/generated/sources/pg1400.txt' if COHORT=='prose' else 'data/reference_texts/kalevala_english_pg5186.txt'
    dump('INPUTS',dict(inputs=[pin(p) for p in ['data/derived/messages.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/cleanroom_1242_20261110/SKELETON_DIFF1242.json','results/copy_cores_1071_20261105/CERTRULE1071.json',source_path]],
      s3_pin='02816852c',selection_geometry=geometry(),controls='Common random reset deck; fixed injective readers 3a; unrestricted full U_a permutations. No conditioning on no-doubles, histogram, extracted metric, or target fit. C1 small-support refers to U_a, not a sparse perturbation after a rotation.',
      noise='Exact-copy sensitivity and two independently chosen different-letter target edits per 1027 cells (2/1027), using 1231 as a nominal conflict-rate anchor. Not an inferred Eye edit rate; retained-arrow errors are measured.',
      source=('Openly reused Great Expectations PG1400 natural prose' if COHORT=='prose' else 'Kalevala English verse: diagnostic source mismatch, not the required natural prose')+' projected to each geometry; not unedited text, independent-book validation, or a source-free universal test.'))
    checkpoint('stage4_complete',C0_packets=len(rows),primary_outside=sum(c['outside'] for c in primary))

def compact_eyes(observed):
    compact={s:{p:dict({k:v for k,v in z.items() if k not in ('composites','triangles')},
                     triangle_witness_sample=z['triangles'][:12]) for p,z in a.items()} for s,a in observed.items()}
    dump('EYE_MAPS',compact)

def summarize():
    for s,policies in read(str((R/'EYE_MAPS.json').relative_to(ROOT))).items():
        for p,x in policies.items():
            m=x['metrics'];print(s,p,{k:m[k] for k in ['maps','arrows','fixed','nontrivial_cycles','max_closed_cycle','comm_failed','comm_defined','largest_component','triangle_defined','triangle_failed','max_moved_lower','affine_forbidden_cycles','cyclic83_obstructions']})
    x=read(str((R/'EYE_COMPARISON.json').relative_to(ROOT)))
    print('POWERED PRIMARY OUTSIDE')
    for c in x['comparisons']:
        if c['policy']=='core1071' and c['outside'] and c['pilot_powered']:print(c)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['check','pilot','power','eyes','summary']);ap.add_argument('--count',type=int,default=200);args=ap.parse_args()
    if args.stage=='check':known_check()
    elif args.stage=='pilot':pilot()
    elif args.stage=='power':aggregate_pilot(json.loads((G/'pilot_rows.json').read_text()))
    elif args.stage=='eyes':eyes(args.count)
    else:summarize()
