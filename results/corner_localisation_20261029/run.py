"""Step102: saved-cohort corner localisation; no new encoders or base plants."""
import os
for _v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v]='1'
import collections, datetime as dt, hashlib, importlib.util, itertools, json, math, random, re, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated'
L1=Path('/Users/vycdev/code/NoitaEyePuzzle');L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
START=dt.datetime.fromisoformat('2026-10-29T12:05:50+00:00')
PY=Path('/Users/vycdev/eyeloop/venv/bin/python')
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
def read(p):return json.loads(Path(p).read_text())
def save(n,x):
    (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def rows(p):return [json.loads(s) for s in Path(p).open()]
def pin(p):
    p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read(OUT/'CLOCK_BASE.json');now=dt.datetime.now(dt.timezone.utc)
    elapsed=max((now-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    z=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    assert elapsed<10800,'three-hour cap'
    return elapsed
def import_card():
    s=importlib.util.spec_from_file_location('step102_imported_card',L2/'scripts/marathon8b_card_20261029.py')
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def verify():
    p=read(OUT/'PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for z in p['pins']:assert pin(z['path'])==z,z['path']
    return p
def node(mode,spec,label):
    clock('before child '+label);src=GEN/(label+'_spec.json');dst=GEN/(label+'.jsonl' if mode=='batch' else label+'.json')
    src.write_text(json.dumps(spec));env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(L1))
    with (GEN/'logs'/(label+'.log')).open('w') as log:
        subprocess.run(NODE+[str(OUT/'worker.cjs'),mode,str(src),str(dst)],cwd=ROOT,env=env,stdout=log,stderr=log,timeout=max(1,10800-clock('child cap '+label)-600),check=True)
    return rows(dst) if mode=='batch' else read(dst)
def freeze():
    assert not (OUT/'PROTOCOL.json').exists()
    save('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='greater of elapsed UTC and monotonic plus setup; owner-declared never-sleep Mac'))
    clock('Stage0 before freeze')
    card=import_card();names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    text=(ROOT/'scripts/related_text_models_20261025.cjs').read_text();prefix=json.loads(re.search(r'const PREFIX=(\[[^;]+\]);',text).group(1))
    pair=[[0]*9 for _ in names];k=0
    for i in range(9):
        for j in range(i+1,9):pair[i][j]=pair[j][i]=prefix[k];k+=1
    maxima=[max(a) for a in pair];unseen=set(range(9));clusters=[]
    while unseen:
        todo=[min(unseen)];component=[]
        while todo:
            i=todo.pop()
            if i not in unseen:continue
            unseen.remove(i);component.append(i)
            todo.extend(j for j in sorted(unseen) if pair[i][j]==maxima[i]==maxima[j])
        clusters.append(sorted(component))
    cuts=[dict(id='UNCUT',remove=[])]+[dict(id='L-'+n,remove=[i]) for i,n in enumerate(names)]+[dict(id='LC-'+'+'.join(names[i] for i in g),remove=g) for g in clusters]
    inputs=[]
    for dirname,prefix,kind,laws in [('finite_m_card_s2_20261029','s92-','armA',['m8','m16','m24','m32']),('finite_m_refine_20261029','s94-','armA',['m12','m16','m20','N1','N2']),('finite_m_redteam_20261029','s98-','fresh',['m8','m12','m16','m20']),('c3_shape_replication_20261029','s100-','c3',['C3-12','C3-16'])]:
        base=(ROOT if kind=='c3' else L2)/'results'/dirname
        for fn,ls in ([(f'main_{l}.jsonl',[l]) for l in laws] if kind=='fresh' else [('main_packets.jsonl',laws)]):
            inputs.append(dict(packets=str(base/'generated'/fn),scores=None if kind=='fresh' else str(base/'generated/main_scores.jsonl'),manifest=str(base/'GENERATED_MANIFEST.json'),prefix=prefix,kind=kind,laws=ls))
    deps=[OUT/'worker.cjs',OUT/'run.py',OUT/'independent.py',L2/'scripts/marathon8b_card_20261029.py',L2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',L1/'scripts/b_decomposition_20261029.cjs',L1/'results/b_decomposition_20261029/PROTOCOL.json',ROOT/'scripts/post_divergence_returns_20261029.py',ROOT/'scripts/post_divergence_returns_20261029.cjs',ROOT/'scripts/map_continuity_20261029.cjs',ROOT/'scripts/related_text_models_20261025.cjs',ROOT/'scripts/idea_marathon_5_20261028.cjs',ROOT/'AGENTS.md']
    # Recursively pin only relative JS dependencies, without executing any source factory.
    seen=set();todo=[x for x in deps if x.suffix=='.cjs']
    while todo:
        x=todo.pop().resolve()
        if x in seen:continue
        seen.add(x)
        for rel in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",x.read_text()):
            q=(x.parent/rel).resolve()
            if q.suffix in ['.cjs','.js']:todo.append(q)
    deps+=list(seen)
    for x in inputs:
        deps += [Path(x['manifest']),Path(x['packets'])]+([Path(x['scores'])] if x['scores'] else [])
    p=dict(task='step102 lane3 corner localisation',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,
        names=names,raw_names=card.NAMES,open=card.OPEN,lengths=[98,102,117,101,136,123,118,119,113],masked_positions=876,prefix=prefix,opening_pair_matrix=pair,clusters=clusters,cuts=cuts,inputs=inputs,
        cluster_rule='Connected components of mutual-nearest opening partners: edge i,j iff LCP(i,j)=max_k LCP(i,k)=max_k LCP(j,k). Isolated vertices retained. Derive from published PREFIX, never ciphertext scoring. Four clusters; singleton E3 nominally duplicates L-E3.',
        statistics=dict(b='Imported unchanged card.flat(retained labels,83), each original t>=OPEN[i], same opening mask for all cuts; no renormalized opening tree.',C6='Imported step93 B.measure with deleted messages replaced by empty arrays, which gives exactly pooled-minus-within centered-square decomposition at new retained N. Per-pair contribution=(83/N)*2*dot(c_i-n_i/83,c_j-n_j/83).',S2='Imported step86 cjs Q.score, the implementation called by named Python controller. Filter its rows to pairs with both members retained; first divergence d, t=d+1..min(d+32,n-1), nonempty common prefix required. Report integer returns and opportunities.',shares='Per-message shares assign half of every pair S2/C6 contribution to each endpoint; thus sum to uncut total. Per-cluster share sums member shares, including half of boundary pairs. Also report wholly internal pair sums. C6 is signed; shares may be negative.'),
        eye=dict(input='data/derived/messages.json',access='one authorized raw read after protocol+SHA; only frozen cut statistics and their pair/message components; save cached arrays ignored for Stage4 direct validation, no key fitting or plaintext search',checks=dict(b=110.9041095890411,C6_published=32.5091324,C6_rounding='match published 7 decimal places and exact unrounded step93 scorer replay',S2=66,opportunities=1152,drop_pair_E1W1=[48,1120]),previously_known='All nine exposed, b/C6/S2 totals and E1W1 return18; no held-out or fresh Eye claim.'),
        oracles='Authenticate every consumed packet/scalar file against its own committed manifest; first4 packets per source family per cohort exact b,S2 and stored C6. Compute all cuts for all saved cohorts. No base plant generation if files readable; unreadable fallback requires unchanged factory and byte-exact2-packet replay first; otherwise document blocked.',
        cohorts='Every selected saved main packet retained, no outcome replacement. Both independent step92 and step94 m16 cohorts reported separately; N1/N2,m24/m32 diagnostic only. Each named cohort n256 expected. Fresh-source spec-fork family always separate.',
        rank='inclusive add-one two-sided min(1,2*min((1+#<=Eye)/(n+1),(1+#>=Eye)/(n+1))); no joint p or independence claim',
        thresholds={str(n):dict(local=math.ceil(26*n/256),baseline=math.floor(5*n/256),confirmation=math.ceil(13*n/256),global_max=math.floor(8*n/256)) for n in [128,256]},
        reading='LOCALISED if any cut in any eligible armA(m8,m12,m16,m20) cohort has corner>=ceil(26n/256), its uncut<=floor(5n/256), and the same cut>=ceil(13n/256) in >=1 fresh-source step98 or C3 cohort. GLOBAL if every cut in every eligible armA cohort<=floor(8n/256). Else PARTIAL. Triple adds C6>=Eye, descriptive. Baseline not required for GLOBAL. No multiplicity p claim.',
        pilot=dict(binding='false positives<=2/16 AND positive target-or-cluster top cut>=6/8, else STOP too weak to tell; MAIN counts/ranks withheld. Stage4 arithmetic/pin audit still completed.',
            split='Step94 m12 and m16 sorted by trial; Random(202610291020) shuffle trial indices once (paired same split), first128 reference, rest pseudo. Other eligible armA plus fresh/C3 full saved cohorts are reference. Step94 m12/m16 references are128, all others256. No pseudo packet belongs to its own-law reference.',
            false_positive='Pool256 pseudo candidates, ascending empirical inclusive marginal ranks rb=(#ref b<=b)/128, rs=(#ref S2<=S2)/128; choose16 largest rb-rs, ties law m12 beforem16 then ascending trial. Selection uses UNCUT only, before inspecting any cut. Full LOCALISED rule against all reference cohorts, using scaled cutoffs.',
            ordinary='For each m12,m16 select4 pseudo candidates nearest reference marginal rank midpoint: abs(rb-.5)+abs(rs-.5), ties trial; exclude chosen false-positive16. Eight total, m12 thenm16.',
            edit='Derived positive controls only (no new source/key plants). Random(202610291021), for each ordinary target uniform0..8; donor uniformly among other members of target opening cluster, or among maximal-LCP partners for singleton. Keep target t<=OPEN[target] (fork included), shuffle donor suffix t>OPEN[donor] once, truncate or cyclically tile to target tail length. Scan left-to-right: if value equals predecessor replace by (value+1)%83. No rejection/resampling. Verify lengths, opening LCPs,zero doubles. Measure all cuts by unchanged imports.',
            top_cut='For every non-UNCUT cut compute max over eligible armA references of (corner_cut/n - uncut_corner/n). Choose largest; then larger max corner_cut/n; then frozen cut-list order. Success iff cut.remove==[target] or equals its exact opening cluster. No containment shortcut for unrelated groups. Also report full LOCALISED status and actual change in C6/S2; raise is a hypothesis, not an enforced selection.'),
        intervals='Clopper-Pearson equal-tail95 using scipy.stats.beta.ppf, [0,1] boundary conventions; leading cut counts. Descriptive conditional Monte Carlo intervals, paired families/cuts not independent.',
        validation='Fresh independent Python code on16 Random(202610291024)-selected saved plants uniformly from all consumed cohorts plus cached Eye; every cut direct83-bin Pearson, pooled-minus-within C6, direct eligible pair S2 comparison. All scalar errors<1e-9, integer counts exact; pair sums and message sums checked. Confirm protocol/dependency/input pins unchanged.',
        owned=['results/corner_localisation_20261029/','notes/CORNER_LOCALISATION_20261029.md','notes/pending/step102_IDEAS_ROWS.md'],resources='one Python controller plus one awaited single-thread Node child; no agents; all numerical/UV/V8 pools1; all writes task-local',pins=[pin(x) for x in sorted(set(deps))])
    assert pin(L2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')['sha256']=='151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb'
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');clock('Stage0 protocol frozen checkpoint')
def audit_card_b(S,z,p,card):
    for cut in p['cuts']:
        x=card.flat([v for i,s in enumerate(S) if i not in cut['remove'] for v in s[p['open'][i]:]],83)
        assert x==z['cuts'][cut['id']]['b'],cut['id']
def eye():
    p=verify();clock('Stage0 before authorized Eye statistics');z=node('eye',p,'eye_cached');audit_card_b(z['S'],z,p,import_card())
    u=z['cuts']['UNCUT'];published=read(L1/'results/b_decomposition_20261029/EYE_COMPONENTS.json')['components']['C6']['Eye']
    pair=next(q for q in z['pairs'] if (q['i'],q['j'])==(0,1))
    assert u['b']==110.9041095890411 and u['C6']==published and round(u['C6'],7)==32.5091324
    assert (u['S2'],u['opportunities'])==(66,1152)
    assert (u['S2']-pair['S2'],u['opportunities']-pair['opportunities'])==(48,1120)
    assert sum(q['S2'] for q in z['pairs'])==u['S2'] and abs(math.fsum(q['C6'] for q in z['pairs'])-u['C6'])<1e-9
    clusters=[]
    for g in p['clusters']:
        clusters.append(dict(names=[p['names'][i] for i in g],S2_share=sum(z['messages'][i]['S2'] for i in g),C6_share=sum(z['messages'][i]['C6'] for i in g),internal_S2=sum(q['S2'] for q in z['pairs'] if q['i'] in g and q['j'] in g),internal_C6=sum(q['C6'] for q in z['pairs'] if q['i'] in g and q['j'] in g)))
    save('EYE_CUTS.json',dict(reconciliation_pass=True,raw_reads=1,uncut=u,drop_pair_E1W1=[48,1120],cuts=z['cuts'],pairs=z['pairs'],messages=z['messages'],clusters=clusters));clock('Stage0 Eye reconciliation checkpoint PASS')
def auth(f,m):
    z=pin(f);expected=next(x for x in read(m)['files'] if x['path'].endswith('/generated/'+Path(f).name))
    assert (z['bytes'],z['sha256'])==(expected['bytes'],expected['sha256']),f
    return dict(**z,manifest=str(m),authenticated=True)
def packets(p):
    out=[]
    for x in p['inputs']:
        for q in rows(x['packets']):
            label=q['arm'] if x['kind']=='c3' else q['law']
            if label in x['laws']:out.append(dict(cohort=x['prefix']+label,packet=q,kind=x['kind']))
    return out
def cohorts():
    p=verify();clock('Stage1 before authentication and saved-cohort scoring');authentication=[]
    for x in p['inputs']:
        authentication.append(auth(x['packets'],x['manifest']))
        if x['scores']:authentication.append(auth(x['scores'],x['manifest']))
    allp=packets(p);scored=node('batch',p,'cohort_cuts');assert len(allp)==len(scored)
    card=import_card();checks=[];first=collections.Counter();counts=collections.Counter();maxb=0.
    stored={}
    for x in p['inputs']:
        if x['scores']:
            for s in rows(x['scores']):stored[x['prefix']+str(s.get('arm') if x['kind']=='c3' else s.get('law')),s['trial']]=s
    for q,z in zip(allp,scored):
        packet=q['packet'];cohort=q['cohort'];assert (cohort,packet['trial'])==(z['cohort'],z['trial']);counts[cohort]+=1
        audit_card_b(packet['S'],z,p,card)
        if first[cohort]<4:
            v=z['cuts']['UNCUT'];s=packet.get('scores') or stored[cohort,packet['trial']]
            assert v['b']==s['b']
            assert v['S2']==(packet.get('values') or packet['scores'])['S2']
            if 'C6' in s:assert v['C6']==s['C6']
            if 'metrics' in packet:assert v['C6']==packet['metrics']['C6']
            checks.append(dict(cohort=cohort,trial=packet['trial'],b=v['b'],S2=v['S2'],C6=v['C6'],stored_C6=('C6' in s or 'metrics' in packet),all_available_exact=True));first[cohort]+=1
    assert all(n==256 for n in counts.values())
    save('ORACLES.json',dict(pass_oracles=True,checks=checks,count=len(checks),authentication=authentication,no_fallback_needed=True))
    save('COHORTS.json',dict(counts=counts,total=sum(counts.values()),all_cut_card_b_exact=True,source_families_separate=True,bulk=pin(GEN/'cohort_cuts.jsonl')));clock('Stage1 saved cohorts checkpoint PASS')
def grouped():
    out=collections.defaultdict(list)
    for z in rows(GEN/'cohort_cuts.jsonl'):out[z['cohort']].append(z)
    return dict(out)
def eligible(g):return [k for k in g if k in ['s92-m8','s92-m16','s94-m12','s94-m16','s94-m20']]
def corner(ref,test,cut):return sum(z['cuts'][cut]['b']>=test['cuts'][cut]['b'] and z['cuts'][cut]['S2']<=test['cuts'][cut]['S2'] for z in ref)
def local(g,test,p):
    hits=[]
    for cut in p['cuts'][1:]:
        c=cut['id'];conf=[k for k in g if k.startswith(('s98-','s100-')) and corner(g[k],test,c)>=math.ceil(13*len(g[k])/256)]
        if not conf:continue
        for k in eligible(g):
            if corner(g[k],test,'UNCUT')<=math.floor(5*len(g[k])/256) and corner(g[k],test,c)>=math.ceil(26*len(g[k])/256):hits.append(dict(cut=c,cohort=k,confirmation=conf))
    return hits
def top(g,test,p):
    a=[]
    for order,cut in enumerate(p['cuts'][1:]):
        c=cut['id'];delta=max((corner(g[k],test,c)-corner(g[k],test,'UNCUT'))/len(g[k]) for k in eligible(g));fraction=max(corner(g[k],test,c)/len(g[k]) for k in eligible(g))
        a.append(dict(cut=c,remove=cut['remove'],max_increase=delta,max_corner_fraction=fraction,order=order))
    return sorted(a,key=lambda z:(-z['max_increase'],-z['max_corner_fraction'],z['order']))
def pilot():
    p=verify();clock('Stage2 before binding pilot');g=grouped();indices=list(range(256));random.Random(202610291020).shuffle(indices);reference=set(indices[:128]);pool=[];gref=dict(g)
    for k in ['s94-m12','s94-m16']:
        a=sorted(g[k],key=lambda z:z['trial']);gref[k]=[z for i,z in enumerate(a) if i in reference]
        for i,z in enumerate(a):
            if i not in reference:
                rb=sum(q['cuts']['UNCUT']['b']<=z['cuts']['UNCUT']['b'] for q in gref[k])/128;rs=sum(q['cuts']['UNCUT']['S2']<=z['cuts']['UNCUT']['S2'] for q in gref[k])/128
                pool.append(dict(cohort=k,trial=z['trial'],rb=rb,rs=rs,values=z))
    false=sorted(pool,key=lambda z:(-(z['rb']-z['rs']),z['cohort'],z['trial']))[:16]
    # Selection above deliberately does not inspect cut values.
    save('PILOT_SELECTION.json',dict(false=[{k:v for k,v in z.items() if k!='values'} for z in false],reference_trials={k:[z['trial'] for z in gref[k]] for k in ['s94-m12','s94-m16']}))
    fp=[]
    for z in false:
        hits=local(gref,z['values'],p);fp.append(dict(cohort=z['cohort'],trial=z['trial'],rb=z['rb'],rs=z['rs'],localised=bool(hits),hits=hits))
    excluded={(z['cohort'],z['trial']) for z in false};ordinary=[]
    for k in ['s94-m12','s94-m16']:
        ordinary+=sorted([z for z in pool if z['cohort']==k and (k,z['trial']) not in excluded],key=lambda z:(abs(z['rb']-.5)+abs(z['rs']-.5),z['trial']))[:4]
    bases={(q['cohort'],q['packet']['trial']):q['packet'] for q in packets(p)};r=random.Random(202610291021);edits=[]
    for z in ordinary:
        target=r.randrange(9);cluster=next(g for g in p['clusters'] if target in g);donors=[i for i in cluster if i!=target]
        if not donors:donors=[i for i in range(9) if i!=target and p['opening_pair_matrix'][target][i]==max(p['opening_pair_matrix'][target])]
        donor=r.choice(donors);S=[s[:] for s in bases[z['cohort'],z['trial']]['S']];a=S[donor][p['open'][donor]+1:];r.shuffle(a);length=len(S[target])-p['open'][target]-1;tail=(a*math.ceil(length/len(a)))[:length];repairs=0;prev=S[target][p['open'][target]]
        for i,v in enumerate(tail):
            if v==prev:v=(v+1)%83;repairs+=1
            tail[i]=v;prev=v
        S[target][p['open'][target]+1:]=tail
        assert all(s[t]!=s[t-1] for s in S for t in range(1,len(s)))
        opening=[]
        for i in range(9):
            for j in range(i+1,9):
                d=0
                while d<min(len(S[i]),len(S[j])) and S[i][d]==S[j][d]:d+=1
                opening.append(d)
        assert opening==p['prefix']
        edits.append(dict(cohort=z['cohort'],trial=z['trial'],target=target,donor=donor,cluster=cluster,repairs=repairs,S=S,original=z['values']['cuts']['UNCUT']))
    controls=node('edited',{**p,'packets':edits},'positive_controls');positive=[]
    for z in controls:
        audit_card_b(z['S'],z['values'],p,import_card());rank=top(gref,z['values'],p);best=rank[0];success=best['remove']==[z['target']] or best['remove']==z['cluster'];v=z['values']['cuts']['UNCUT']
        positive.append(dict(cohort=z['cohort'],trial=z['trial'],target=p['names'][z['target']],donor=p['names'][z['donor']],cluster=[p['names'][i] for i in z['cluster']],repairs=z['repairs'],top=best,success=success,ranking=rank,original=z['original'],edited=v,C6_change=v['C6']-z['original']['C6'],S2_change=v['S2']-z['original']['S2'],localised=bool(local(gref,z['values'],p))))
    nfp=sum(z['localised'] for z in fp);npos=sum(z['success'] for z in positive);passed=nfp<=2 and npos>=6
    save('PILOT.json',dict(pass_gate=passed,false_positive_count=nfp,false_positive_n=16,positive_successes=npos,positive_n=8,false_positive=fp,positive=positive,reading='PASS' if passed else 'too weak to tell',no_new_base_plants=True));clock('Stage2 binding pilot checkpoint '+str(passed))
def cp(k,n):
    from scipy.stats import beta
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def main():
    p=verify();clock('Stage3 before main gate check')
    if not read(OUT/'PILOT.json')['pass_gate']:
        save('MAIN.json',dict(status='NOT RUN',reading='too weak to tell',reason='Binding pilot failed; no Eye-to-cohort corner counts, ranks or GLOBAL/PARTIAL/LOCALISED interpretation authorized.'));clock('Stage3 skipped checkpoint');return
    g=grouped();eye=read(OUT/'EYE_CUTS.json');cells={};tops={}
    for k,a in g.items():
        cells[k]={}
        for cut in p['cuts']:
            c=cut['id'];v=eye['cuts'][c];ct=corner(a,eye,c);tr=sum(z['cuts'][c]['b']>=v['b'] and z['cuts'][c]['S2']<=v['S2'] and z['cuts'][c]['C6']>=v['C6'] for z in a)
            ranks={s:min(1.,2*min((1+sum(z['cuts'][c][s]<=v[s] for z in a))/(len(a)+1),(1+sum(z['cuts'][c][s]>=v[s] for z in a))/(len(a)+1))) for s in ['b','S2','C6']}
            cells[k][c]=dict(n=len(a),corner=ct,triple=tr,cp95=cp(ct,len(a)),two_sided_ranks=ranks)
        tops[k]=sorted([dict(cut=c,**v) for c,v in cells[k].items() if c!='UNCUT'],key=lambda z:(-z['corner'],[c['id'] for c in p['cuts']].index(z['cut'])))[:3]
    hits=local(g,eye,p);global_=all(cells[k][c['id']]['corner']<=math.floor(8*len(g[k])/256) for k in eligible(g) for c in p['cuts'][1:]);reading='LOCALISED' if hits else 'GLOBAL' if global_ else 'PARTIAL'
    medians={k:[dict(name=p['names'][i],S2_median=__import__('statistics').median(z['messages'][i]['S2'] for z in a),C6_median=__import__('statistics').median(z['messages'][i]['C6'] for z in a)) for i in range(9)] for k,a in g.items()}
    save('MAIN.json',dict(status='COMPLETE',reading=reading,hits=hits,cells=cells,top3=tops,message_medians=medians));clock('Stage3 main checkpoint '+reading)
def validate():
    p=verify();clock('Stage4 before independent validation')
    spec=importlib.util.spec_from_file_location('step102_independent',OUT/'independent.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
    ps=packets(p);selected=random.Random(202610291024).sample(ps,16);g={(z['cohort'],z['trial']):z for a in grouped().values() for z in a};tests=[(z['cohort'],z['packet']['trial'],z['packet']['S'],g[z['cohort'],z['packet']['trial']]) for z in selected];eye=read(GEN/'eye_cached.json');tests.append(('Eye',None,eye['S'],eye));checks=[];maximum=0.
    for cohort,trial,S,expected in tests:
        actual=v.measure(S,p);errs=[]
        for cut in p['cuts']:
            c=cut['id']
            for s in ['b','C6']:errs.append(abs(actual['cuts'][c][s]-expected['cuts'][c][s]))
            for s in ['S2','opportunities','N']:assert actual['cuts'][c][s]==expected['cuts'][c][s],(cohort,trial,c,s)
        for a,b in zip(actual['pairs'],expected['pairs']):
            assert (a['i'],a['j'],a['S2'],a['opportunities'])==(b['i'],b['j'],b['S2'],b['opportunities']);errs.append(abs(a['C6']-b['C6']))
        maximum=max(maximum,max(errs));assert max(errs)<1e-9
        checks.append(dict(cohort=cohort,trial=trial,cuts=len(p['cuts']),S2_exact=True,max_absolute_difference=max(errs)))
    verify();save('VALIDATION.json',dict(pass_validation=True,saved_plants=16,Eye_cached=True,cuts_per_packet=len(p['cuts']),checks=checks,max_absolute_difference=maximum,all_S2_counts_exact=True,all_pins_unchanged=True));clock('Stage4 independent audit checkpoint PASS')
if __name__=='__main__':
    {'freeze':freeze,'eye':eye,'cohorts':cohorts,'pilot':pilot,'main':main,'validate':validate,'clock':lambda:clock('delivery checkpoint')}[sys.argv[1]]()
