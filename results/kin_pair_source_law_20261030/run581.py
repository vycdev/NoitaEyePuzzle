import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import collections,datetime,hashlib,itertools,json,pathlib,re,statistics,subprocess,sys,time
from fractions import Fraction
import counters581 as C
import graph581 as Graph
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parent.parent;G=P/'generated'
ARMS=['NAT','INDEP','KIN','KINP-E','KINP-S'];FAMILIES=['K0','LF4-TC6'];START=datetime.datetime.fromisoformat('2026-10-30T07:42:54+00:00')
EYE={'S2':66,'background':37/1088,'designated_share':29/66,'role_E1W1_share':18/66,'role_E4E5_share':11/66,'long_share':35/66,'E8':15/66,'occ_1_4':4/144,'occ_5_8':11/144,'Lmax':13,'lag_bins':[1/36,0,1/36,2/36,11/144,17/288,34/576,17/1152]}
def load(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save_rows(p,rows):
    compact=[{k:v for k,v in r.items() if k!='pairs'}|{'pairs':[[v['lcp'],v['hits'],v['opportunities']] for v in r['pairs']]} for r in rows]
    p.write_text(canon({'pair_order':C.PAIRS,'pair_fields':['lcp','hits','opportunities'],'groups':compact})+'\n')
def load_rows(p):
    x=load(p)
    if isinstance(x,list):return x
    return [{k:v for k,v in r.items() if k!='pairs'}|{'pairs':[dict(zip(['i','j','lcp','hits','opportunities'],list(ij)+v)) for ij,v in zip(x['pair_order'],r['pairs'])]} for r in x['groups']]
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    assert elapsed<10800,'time cap'
    with (P/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage=stage,utc=now.isoformat(),elapsed_awake_seconds=elapsed,**kw))+'\n')
    print(stage,round(elapsed,1),flush=True)
def lines(p):
    with p.open() as f:
        for s in f:yield json.loads(s)
def trials(start,n):
    nexts=[start+(i-start)%9 for i in range(9)];out=[]
    for j in range(n//2):
        for b in (j%3,3+j%6):out.append(nexts[b]);nexts[b]+=9
    assert len(set(out))==n
    return out
def check_protocol():assert digest(P/'PROTOCOL.json')==load(P/'PROTOCOL_SEAL.json')['sha256']
def generate(mode,jobs,dest):
    check_protocol();clock('before_generation_'+dest.name)
    dest.mkdir(parents=True,exist_ok=False);save(dest/'jobs.json',jobs)
    env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'factory'),EDIT_NAMESPACE='271000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    t=time.monotonic()
    subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'generate581.cjs'),mode,str(dest/'jobs.json'),str(dest/'raw.jsonl')],check=True,env=env)
    return list(lines(dest/'raw.jsonl')),time.monotonic()-t
def band(v,eye):
    a=[x for x in v if x is not None];q=C.quant(a)
    return {'q025_median_q975':q,'eye':eye,'placement':None if eye is None or not q else 'below' if eye<q[0] else 'above' if eye>q[2] else 'inside','midrank':None if eye is None or not a else (sum(x<eye for x in a)+.5*sum(x==eye for x in a))/len(a)}
def precheck():
    clock('before_decomposition')
    text=(ROOT/'notes/PAIR_S2_ATTRIBUTION_20261030.md').read_text();eye=[]
    for line in text.splitlines():
        m=re.fullmatch(r'\|([EW][1-5]-[EW][1-5])\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|',line.replace(' ',''))
        if m:eye.append(dict(pair=m[1],lcp=int(m[2]),role=int(m[3]),hits=int(m[4]),opportunities=int(m[5])))
    assert len(eye)==36 and sum(x['hits'] for x in eye)==66 and sum(x['opportunities'] for x in eye)==1152
    des=[x for x in eye if x['pair'] in ('E1-W1','E4-E5')]
    assert [x['hits'] for x in des]==[18,11] and sum(x['hits'] for x in eye if x not in des)==37
    sources={'saved_K0':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl'),
             'saved_LF4-TC6':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated/main_packets.jsonl')}
    rows={};inputs=[]
    for name,p in sources.items():
        rr=[]
        for q in lines(p):
            if name.startswith('saved_LF') and q.get('id')!='TC6':continue
            r=C.count(q['S']);assert sum(r['opportunities'][:32])==1152
            rr.append({'trial':q['trial'],'language':q['language'],'book':q['book'],'pair_hits':[x['hits'] for x in r['pairs']],**{k:r[k] for k in EYE if k not in ('lag_bins','Lmax')}})
        assert len(rr)==(384 if name=='saved_K0' else 32)
        rows[name]=rr;inputs.append({'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)})
    saved569=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated')
    for stage in ('pilot','main'):
        p=saved569/stage/'raw.jsonl'
        if not p.exists():continue
        for q in lines(p):
            if q['arm'] not in ('NAT','INDEP'):continue
            r=C.count(q['S']);assert sum(r['opportunities'][:32])==1152
            rows.setdefault('569_'+q['arm'],[]).append({'trial':q['trial'],'pair_hits':[x['hits'] for x in r['pairs']],**{k:r[k] for k in EYE if k not in ('lag_bins','Lmax')}})
        inputs.append({'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)})
    for a in ('NAT','INDEP'):
        if '569_'+a in rows:assert len(rows['569_'+a])==192
    table={name:{'n':len(rr),'metrics':{k:band([r[k] for r in rr],EYE[k]) for k in ('S2','background','role_E1W1_share','role_E4E5_share','designated_share','long_share')}} for name,rr in rows.items()}
    save(P/'DECOMPOSITION.json',{'eye_pair_table':eye,'eye':EYE,'sets':table,'inputs':inputs,'eye_input_scope':'Published counts only. A broad display of the historical detector receipt incidentally included label maps during discovery; they were not used. Subsequent extraction retains only the five layout fields.'})
    save(G/'decomposition_rows.json',rows);clock('decomposition_complete',groups={k:len(v) for k,v in rows.items()})
def freeze():
    clock('before_protocol_freeze')
    p={'step':581,'start_utc':START.isoformat(),'cap_seconds':10800,'families':FAMILIES,'arms':ARMS,'source':'step515 TB3 pinned closure; first25 retained for INDEP; same source/trial/key across arms and matched source across families',
       'kin':'E1/W1 equality mask 24=4!=4=4!=13=, independent from49. Reference E1 from INDEP. Each differing fragment contiguous from same book with every edited position unequal; first fork token also differs from third sibling. E4/E5 edit at20, share through52 inclusive.',
       'passages':'Union equality links from 18 layout entries, dropping links if either endpoint in retained first25 or kin spans. Fresh same-book fragment per entry; first visiting fragment assigns each equality component, later overlaps inherit. This composite law enforces all retained links simultaneously. E fixed coordinates; S independent uniform legal unordered pair and uniform starts >=25, same length multiset. Kin takes priority.',
       'calibration':{'n_pairs':256,'per_length':64,'lengths':[1,2,4,8],'languages':'32EN32FI per length; round robin books','selection':'nearest mean K0 returns to11/32, tie shortest; this is an Eye-count-set source dial; seal before pilot','namespace':581010000},
       'pilot':{'n_per_arm_family':8,'namespace':581100000,'languages':'4EN4FI','gate':'KIN-NAT designated_pair_share >0, one-sided exact paired signed rank p<=.01 in BOTH families; zeros dropped, average tied ranks, enumerate all signs. Runtime forecast 2*(pilot generation+scoring)*4 +1200seconds must fit remaining cap. Any failure stops main. No resemblance gate.'},
       'main':{'n_per_arm_family':32,'namespace':581200000,'languages':'16EN16FI, round robin within each language; pilot excluded'},
       'endpoints':list(EYE)+['six_floors','masked_plaintext_coverage16'],'group_bands':'nearest-rank 2.5/50/97.5 individual-group percentiles; whole groups only; no bootstrap of ticks',
       'corner':{'S2':[45,95],'designated_share_min':.25,'background_max':.05,'E8_max':.30,'occ_1_4_max':6/144,'occ_5_8_min':8/144,'floors':C.FLOORS},
       'verdicts':['CANDIDATE if E>=4/32 and S<E/2','LAYOUT_DEPENDENT if E>=4/32 otherwise','PARTIAL if every KIN marginal except floors contains Eye, or KIN joint without floors>=4/32','NONE otherwise'],
       'background_split':'every K0 main arm background band excludes37/1088 and >=one LF4-TC6 main arm contains it; NOT_EVALUATED without main',
       'binding':'most often failed individual corner term; fixed order S2, designated_share, background, E8, occ_1_4, occ_5_8 then floor order resolves ties; floor binding reported separately',
       'controls':{'toy_pair_hits':[2,2,2],'identical_tails_S2':1152,'distinct_tails_S2':0,'full_group_opportunities':1152,'exact_mask_pair_hits':17,'exact_mask_pair_opportunities':32,'physical':'one pilot group per arm per family, independent forward/reverse physical encoder and canonical roundtrip; all kin masks and copy links audited'},
       'failure':'one documented fix-and-rerun per harness bug; repeated failure FAILED_CONTROL and stop','validation':'8 regenerated group packets spanning families/arms in empty directory; compact-row table canonical rebuild',
       'prohibited':'no Eye ciphertext/hash/key fit/plaintext search; no548/552/573/576 outputs; no private fixture; no other process intervention',
       'pins':{f:digest(P/f) for f in ('generate581.cjs','counters581.py','graph581.py','LAYOUT.json','FACTORY_PINS.json')}}
    save(P/'PROTOCOL.json',p);save(P/'PROTOCOL_SEAL.json',{'sha256':digest(P/'PROTOCOL.json'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock('protocol_frozen')
def controls():
    clock('before_controls');checks=[]
    def check(name,actual,expected):
        checks.append({'name':name,'actual':actual,'expected':expected,'pass':actual==expected});assert actual==expected,name
    check('toy_pair_table',[p['hits'] for p in C.count([[0,1,7,8,9,10],[0,2,7,80,9,100],[0,3,70,8,9,100]])['pairs']],[2,2,2])
    b=[[0,i+1]+list(range(100,164)) for i in range(9)]
    check('identical_tails',C.count(b)['S2'],1152)
    check('opportunities',sum(C.count(b)['opportunities'][:32]),1152)
    b=[[0,i+1]+list(range(1000*i+100,1000*i+164)) for i in range(9)]
    check('distinct_tails',C.count(b)['S2'],0)
    a=list(range(98));b=a[:]
    for k in list(range(24,28))+list(range(32,36))+list(range(49,98)):b[k]+=1000
    z=C.count([a,b]);check('exact_mask_coordinates',[a[k]==b[k] for k in range(49)],[True]*24+[False]*4+[True]*4+[False]*4+[True]*13)
    check('exact_mask_pair',[z['pairs'][0]['hits'],z['pairs'][0]['opportunities']],[17,32])
    save(P/'CONTROLS.json',{'status':'PASS','checks':checks,'fixes':[]});clock('controls_pass')
def calibrate():
    jobs=[]
    for i,L in enumerate((1,2,4,8)):jobs += [{'trial':t,'L':L} for t in trials(581010000+i*1000,64)]
    raw,sec=generate('calibration',jobs,G/'calibration')
    means={str(L):statistics.fmean(q['hits'] for q in raw if q['L']==L) for L in (1,2,4,8)}
    chosen=min((1,2,4,8),key=lambda L:(abs(means[str(L)]-11),L))
    save(P/'DIAL.json',{'pairs':256,'means_returns_out_of32':means,'target':11,'chosen_edit_length':chosen,'seconds':sec,'eye_count_calibration':True,'frozen_before_groups_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'raw_sha256':digest(G/'calibration/raw.jsonl')});clock('dial_frozen',chosen=chosen)
def physical(q):
    k=q['key'];A=len(k['read']);N=len(k['deck']);outs=[];decoded=[];guards=0
    for inp,want in zip(q['pt'],q['S']):
        for decode,seq in ((False,inp),(True,want)):
            deck=k['deck'][:];hist=[];last=-1;out=[]
            for v in seq:
                g=sum(hist);sites=[k['read'][a if k['id']=='K0' else (g-a)%A] for a in range(A)];faces=[deck[s] for s in sites]
                if last in faces:
                    guards+=1;faces[faces.index(last)]=deck[next(s for s in range(N) if s not in k['read'])]
                a=faces.index(v) if decode else v;c=faces[a];out.append(a if decode else c)
                new=[None]*N
                for pos,source in enumerate(k['actions'][a]):new[pos]=deck[source]
                deck=new;hist=(hist+[a])[-k['H']:] if k['H'] else [];last=c
            assert out==(inp if decode else want),'physical replay'
    return {'family':q['family'],'arm':q['arm'],'trial':q['trial'],'characters_each_direction':sum(map(len,q['pt'])),'guards_both_directions':guards,'exact':True}
def row(q):
    z=C.count(q['S']);assert sum(z['opportunities'][:32])==1152 and [x['lcp'] for x in z['pairs']]==[C.role(i,j) for i,j in C.PAIRS]
    graph=Graph.score(q);assert z['S2']==graph['S2'] and z['lag_counts']==graph['lag_counts']
    z.update({k:q[k] for k in ('trial','family','arm','language')},book=q['book']['id'],graph=graph['graph'],hits=graph['hits'],floor_joint=graph['joint'],masked_coverage16=C.coverage(q['pt']),source_hash=q['source_hash'],key_hash=q['key_hash'],kin_audit=q['kin_audit'],clipped_links=sum(p['clipped_links'] for p in q['placement']))
    z['corner']=C.corner(z);z['joint']=all(z['corner'].values());z['joint_without_floors']=all(v for k,v in z['corner'].items() if not k.startswith('floor_'));return z
def signed_rank(a,b):
    dif=[x-y for x,y in zip(a,b) if x!=y];n=len(dif)
    ranks=[sum(abs(y)<abs(x) for y in dif)+(sum(abs(y)==abs(x) for y in dif)+1)/2 for x in dif]
    obs=sum(r for r,x in zip(ranks,dif) if x>0);tail=sum(sum(r for i,r in enumerate(ranks) if mask>>i&1)>=obs for mask in range(1<<n))
    return {'p':tail/(1<<n),'n_nonzero':n,'Wplus':obs,'differences':list(map(float,dif)),'sign_assignments':1<<n}
def measure(stage,n,start):
    L=load(P/'DIAL.json')['chosen_edit_length'];jobs=[{'trial':t,'L':L,'cohort':stage,'families':FAMILIES} for t in trials(start,n)]
    raw,sec=generate('groups',jobs,G/stage);clock('before_scoring_'+stage);t=time.monotonic();rows=[]
    with (G/stage/'rows_progress.jsonl').open('x') as f:
        for i,q in enumerate(raw):
            rows.append(row(q));f.write(canon(rows[-1])+'\n');f.flush()
            if (i+1)%10==0:clock(stage+'_score_progress',packets=i+1)
    scoresec=time.monotonic()-t
    for trial in trials(start,n):
        rr=[r for r in rows if r['trial']==trial];assert len(rr)==10
        for fam in FAMILIES:assert len({r['key_hash'] for r in rr if r['family']==fam})==1
        for arm in ARMS:assert len({r['source_hash'] for r in rr if r['arm']==arm})==1
    save(G/stage/'rows.json',rows);clock(stage+'_complete',packets=len(rows),generation_seconds=sec,scoring_seconds=scoresec)
    return raw,rows,sec+scoresec
def pilot():
    raw,rows,sec=measure('pilot',8,581100000);physical_rows=[]
    for fam in FAMILIES:
        for arm in ARMS:physical_rows.append(physical(next(q for q in raw if q['family']==fam and q['arm']==arm)))
    out={}
    for fam in FAMILIES:
        rr=[r for r in rows if r['family']==fam]
        shares=lambda arm:[Fraction(sum(p['hits'] for p in r['pairs'] if (p['i'],p['j']) in C.DESIGNATED),r['S2']) for r in rr if r['arm']==arm]
        out[fam]=signed_rank(shares('KIN'),shares('NAT'))
    elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();forecast=2*sec*4+1200
    passed=all(z['p']<=.01 for z in out.values()) and forecast<10800-elapsed
    save(P/'PILOT.json',{'status':'PASS' if passed else 'UNPOWERED','paired_signed_rank':out,'physical_replays':physical_rows,'all_kin_spans_exact':all(q['kin_audit'] for q in raw if q['arm'].startswith('KIN')),'seconds':sec,'main_forecast_plus_reserve_seconds':forecast,'remaining_seconds':10800-elapsed,'main_authorized':passed,'no_eye_resemblance_gate':True})
    save_rows(P/'PILOT_ROWS.json',rows);save(P/'PILOT_TABLES.json',tables(rows,False));clock('pilot_gate_'+('pass' if passed else 'UNPOWERED'))
def tables(rows,main):
    out={'cohort':'main' if main else 'pilot_descriptive_only','families':{},'BACKGROUND_SPLIT':None}
    for fam in FAMILIES:
        ff={}
        for arm in ARMS:
            rr=[r for r in rows if r['family']==fam and r['arm']==arm];metrics={k:band([r[k] for r in rr],EYE.get(k)) for k in EYE if k!='lag_bins'}
            metrics['masked_coverage16']=band([r['masked_coverage16'] for r in rr],None)
            lag=[band([r['lag_bins'][j] for r in rr],EYE['lag_bins'][j]) for j in range(8)]
            order=['S2','designated_share','background','E8','occ_1_4','occ_5_8']+['floor_'+k for k in C.FLOORS]
            failures={k:sum(not r['corner'][k] for r in rr) for k in order};binding=max(failures,key=failures.get)
            floor_counts={k:sum(r['hits'][k] is True for r in rr) for k in C.FLOORS}
            ff[arm]={'n':len(rr),'metrics':metrics,'lag_bins':lag,'floors':floor_counts,'graph_bands':{k:band([r['graph'][k] for r in rr],v) for k,v in C.FLOORS.items()},'closure_status_counts':dict(collections.Counter(r['graph']['closure_status'] for r in rr)),'floor_joint':sum(r['floor_joint'] is True for r in rr),'joint':sum(r['joint'] for r in rr),'joint_without_floors':sum(r['joint_without_floors'] for r in rr),'corner_failures':failures,'binding':binding,'binding_floor':min(floor_counts,key=floor_counts.get),'clipped_links':sum(r['clipped_links'] for r in rr),'books':dict(collections.Counter(str(r['book']) for r in rr)),'per_group':[{'trial':r['trial'],'joint':r['joint'],'floor_joint':r['floor_joint'],'joint_without_floors':r['joint_without_floors'],'failures':[k for k in order if not r['corner'][k]]} for r in rr]}
        pooled=collections.Counter();[pooled.update(z['corner_failures']) for z in ff.values()]
        verdict='NOT_RUN_UNPOWERED'
        if main:
            e,s=ff['KINP-E']['joint'],ff['KINP-S']['joint'];marg=['S2','background','designated_share','role_E1W1_share','role_E4E5_share','long_share','E8','occ_1_4','occ_5_8']
            all_marginals=all(ff['KIN']['metrics'][k]['placement']=='inside' for k in marg) and all(b['placement']=='inside' for b in ff['KIN']['lag_bins'])
            verdict='CANDIDATE' if e>=4 and s<e/2 else 'LAYOUT_DEPENDENT' if e>=4 else 'PARTIAL' if all_marginals or ff['KIN']['joint_without_floors']>=4 else 'NONE'
        out['families'][fam]={'arms':ff,'binding':max(pooled,key=pooled.get),'pooled_corner_failures':dict(pooled),'verdict':verdict}
    if main:out['BACKGROUND_SPLIT']=all(out['families']['K0']['arms'][a]['metrics']['background']['placement']!='inside' for a in ARMS) and any(out['families']['LF4-TC6']['arms'][a]['metrics']['background']['placement']=='inside' for a in ARMS)
    return out
def main_run():
    assert load(P/'PILOT.json')['main_authorized'];raw,rows,sec=measure('main',32,581200000);save_rows(P/'ROWS.json',rows);save(P/'TABLES.json',tables(rows,True))
def replay():
    clock('before_replay');main=(P/'ROWS.json').exists();stage='main' if main else 'pilot';original=list(lines(G/stage/'raw.jsonl'));selected=[]
    # Eight distinct paired source blocks cover every arm and both families.
    for i in range(8):selected.append(next(q for q in original if q['trial']==trials(581200000 if main else 581100000,32 if main else 8)[i] and q['family']==FAMILIES[i%2] and q['arm']==ARMS[i%5]))
    jobs=[{'trial':q['trial'],'L':load(P/'DIAL.json')['chosen_edit_length'],'cohort':stage,'families':[q['family']]} for q in selected]
    raw,sec=generate('groups',jobs,G/'seed_replay');replayed=[]
    for q in selected:replayed.append(next(x for x in raw if x['trial']==q['trial'] and x['family']==q['family'] and x['arm']==q['arm']))
    packet_equal=canon(selected)==canon(replayed);assert packet_equal
    saved=load_rows(P/('ROWS.json' if main else 'PILOT_ROWS.json'));rebuilt=tables(saved,main);target=P/('TABLES.json' if main else 'PILOT_TABLES.json');assert canon(rebuilt)==canon(load(target))
    fresh=[row(q) for q in replayed];lookup={(r['trial'],r['family'],r['arm']):r for r in saved};assert all(canon(r)==canon(lookup[r['trial'],r['family'],r['arm']]) for r in fresh)
    save(G/'seed_replay'/'TABLE_REBUILD.json',rebuilt);save(P/'REPLAY.json',{'status':'PASS','empty_destination':True,'selected_group_packets':8,'generated_packets':len(raw),'packet_canonical_equal':packet_equal,'fresh_score_rows_equal':True,'full_table_rebuild_from_compact_rows_equal':True,'stage':stage,'seconds':sec});clock('replay_pass')
def manifest():
    clock('before_manifest');files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and 'factory' not in p.relative_to(G).parts:files.append({'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':digest(p)})
    save(P/'GENERATED_MANIFEST.json',{'files':files,'factory':'FACTORY_PINS.json','regenerate':'See REPRODUCE.md; protocol, source dial and namespaces fixed.'});clock('manifest_complete')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='precheck':precheck();freeze();controls()
    elif mode=='calibrate':calibrate()
    elif mode=='pilot':pilot()
    elif mode=='main':main_run()
    elif mode=='replay':replay()
    elif mode=='manifest':manifest()
