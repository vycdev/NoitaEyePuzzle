"""Source preparation and calibrated ensemble comparison; no unknown-key fitting.

All producers have an absolute UTC guard. Historical inputs are exact named paths.
Large source windows, keys, wires and simulation matrices stay in generated/.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/anomaly_scan_20261025'
GEN = OUT / 'generated'
START = '2026-10-25T13:37:55+00:00'
DEADLINE = datetime.fromisoformat(START).timestamp() + 12600
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [98,102,117,101,136,123,118,119,113]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
FAMILIES = ['full_xgak','shared_class','in_faro','cuts_swaps','recency','finite_memory','seeded_deck']
SOURCES = {'en': ('data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
           'fi': ('data/raw/gutenberg_45046_finnish.txt','b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2')}
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
SEED = 20261025133755
sys.path.insert(0, str(GEN/'python'))


def sha(b): return hashlib.sha256(b).hexdigest()
def stamp(): return datetime.now(timezone.utc).isoformat()
def guard(stage):
    now = datetime.now(timezone.utc)
    if now.timestamp() >= DEADLINE: raise TimeoutError('Hard wall deadline; no research restart')
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/'CLOCK.jsonl').open('a', encoding='utf8') as f:
        f.write(json.dumps(dict(stage=stage, utc=now.isoformat(), remaining_s=DEADLINE-now.timestamp()))+'\n')


def put(name, value):
    p = OUT/name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=True, separators=(',',':'))
        f.write('\n')


def get(name): return json.loads((OUT/name).read_bytes())
def lcp(x,y): return next((i for i,(a,b) in enumerate(zip(x,y)) if a != b), min(len(x),len(y)))


def scope():
    guard('scope / exact allowlist and preservation baseline')
    baseline = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    named = ['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json',
             'notes/PROSE_VS_COMMAND_STREAMS_20261024.md','notes/LAG4_AND_ISOMORPH_PRECISION_20261024.md',
             'notes/EYE_PLACEMENT_TRACE_20261025.md','scripts/class_xgak.py',
             'scripts/lag4_isomorph_precision.py','scripts/prose_vs_command_streams_20261024.py',
             'scripts/prose_vs_command_streams_20261024.cjs','scripts/eye_placement_trace_20261025.py',
             'results/eye_placement_trace_20261025/COUNT_GATE_ALIAS_AUDIT_WITH_GETTER.json',
             'results/prose_vs_command_streams_20261024/FREEZE.json',
             'results/prose_vs_command_streams_20261024/ANALYSIS_LOCK.json',
             'scripts/rng_seeded_decks_20261024.cpp']
    put('SCOPE.json', dict(tier=1, start_utc=START,
        hard_deadline_utc=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(), baseline=baseline,
        authorization='Owner/orchestrator: posterior-predictive anomaly scan plus <=30min bounded static counter audit; documentation, checks, commit/push.',
        input_allowlist=named+list(v[0] for v in SOURCES.values())+[EYE,
            'Exact retail PE and WAK paths pinned in scripts/eye_placement_trace_20261025.py',
            'Exact receipts/generated static disassembly cited by the native placement report',
            'Task-owned files, repository scripts/notes/tests for overlap and ordinary closeout'],
        owned_paths=['scripts/anomaly_scan_20261025.py','scripts/anomaly_scan_20261025.cjs',
            'scripts/anomaly_counter_20261025.py','notes/ANOMALY_SCAN_20261025.md',
            'results/anomaly_scan_20261025/','notes/IDEAS.md','AGENTS.md','README.md','research-map.html'],
        prior_exposure='All nine messages already exposed; known lengths/opening trie/no doubles/flatness/isomorphs/mod101 and earlier source-law comparisons inform this protocol. Initial orientation excerpt read before new statistic declaration. No blindness or heldout-message claim.',
        preservation={p:dict(bytes=(ROOT/p).stat().st_size,sha256=sha((ROOT/p).read_bytes())) for p in named},
        original_key_gate_credit_or_change=0, unknown_key_fits=0,
        forbidden=['Private fixture, historical answers, broad recursive raw/results/scratch/truth searches',
            'Saves, game execution, login, contact, external posts, other-process intervention',
            'Power/event logs or changes, global installation, persistent tool/system changes',
            'Any write outside repository or authorized scratchpad'],
        temp_root='results/anomaly_scan_20261025/generated/tmp',
        overlap='Extends earlier 41-feature/four-encoder source comparison, conditioned lag4, and isomorph precision; known effects are not fresh discoveries.'))


def normalize(s,alpha):
    return ' '.join(''.join(c if c in alpha else ' ' for c in unicodedata.normalize('NFC',s).upper()).split())


def corpus(lang):
    rel,pin = SOURCES[lang]; raw=(ROOT/rel).read_bytes(); assert sha(raw)==pin
    s=raw.decode('utf8')
    if lang=='en': s=s[s.index('The following translation was undertaken'):]
    else: s=s[s.index('Ennen muinoin, jolloinka'):]
    stop=s.find('*** END OF THE PROJECT GUTENBERG')
    if stop>=0:s=s[:stop]
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('\u00c5\u00c4\u00d6' if lang=='fi' else '')+' '
    s=normalize(s,alpha)
    return alpha,s,dict(path=rel,bytes=len(raw),sha256=pin,normalized_chars=len(s),normalized_sha256=sha(s.encode()))


def natural_tree(s):
    """Select exact corpus windows, never edit a character to manufacture a fork.

    An opening node is its full 2/5/9/20/24-character prefix. All leaf windows
    begin at a word start; internal branches have naturally distinct next chars.
    """
    starts=[m.start() for m in re.finditer(r'(?<!\S)\S',s) if m.start()+max(LENGTHS)<=len(s)]
    at=defaultdict(list)
    for p in starts:at[s[p:p+24]].append(p)
    triples24={k:v for k,v in at.items() if len({s[p+24] for p in v})>=3}
    at20=defaultdict(list)
    for p in starts:at20[s[p:p+20]].append(p)
    triples20={k:v for k,v in at20.items() if len({s[p+20] for p in v})>=3}
    by9=defaultdict(list);by5=defaultdict(list)
    for p in starts:by9[s[p:p+9]].append(p);by5[s[p:p+5]].append(p)
    candidates=[]
    for k,v in triples20.items():
        branch9=[p for p in by9[k[:9]] if s[p+9]!=k[9]]
        branch5=[p for p in by5[k[:5]] if s[p+5]!=k[5]]
        if not branch9 or len({s[p+5] for p in branch5})<2:continue
        akeys=[a for a in triples24 if a[:2]==k[:2] and a[2]!=k[2]]
        if akeys:candidates.append(dict(b20=k,a24=akeys,b9=branch9,b5=branch5))
    return dict(starts=starts,at24=triples24,at20=triples20,candidates=candidates), dict(
        word_starts=len(starts),natural_24_triforks=len(triples24),natural_20_triforks=len(triples20),
        complete_tree_roots=len(candidates))


def source_packet(s,alpha,tree,rng):
    c=rng.choice(tree['candidates']);a=rng.choice(c['a24']);b=c['b20']
    def branches(ps,pos,n):
        groups=defaultdict(list)
        for p in ps:groups[s[p+pos]].append(p)
        return [rng.choice(groups[v]) for v in rng.sample(sorted(groups),n)]
    aa=branches(tree['at24'][a],24,3)
    bb=branches(tree['at20'][b],20,3)
    short5=branches(c['b5'],5,2)
    positions=aa+[short5[0],rng.choice(c['b9']),short5[1]]+bb
    texts=[s[p:p+n] for p,n in zip(positions,LENGTHS)]
    assert [lcp(x,y) for x,y in itertools.combinations(texts,2)]==PREFIX
    return dict(positions=positions,plaintext=[[alpha.index(c) for c in t] for t in texts])


def prepare():
    guard('natural-source genealogy preflight, before target measurement')
    data={};meta={}
    for lang in SOURCES:
        alpha,s,m=corpus(lang);tree,counts=natural_tree(s);m.update(counts);meta[lang]=m
        print(json.dumps(dict(language=lang,**counts)),flush=True)
        assert tree['candidates'], 'No exact natural-text opening trie: stop and declare a source amendment before any target statistics'
        rr=random.Random(SEED+100000*(lang=='fi'));packets=[]
        for i in range(2048):
            p=source_packet(s,alpha,tree,rr);p['id']=i;packets.append(p)
        data[lang]=dict(alphabet=alpha,packets=packets)
        put('generated/CORPUS_'+lang+'.json',dict(text=s,alphabet=alpha,
            tree=tree,metadata=m))
    put('generated/SOURCE_PACKETS.json',data)
    put('SOURCES.json',dict(status='PASS',created_utc=stamp(),corpora=meta,
        exact_lengths=LENGTHS,pair_prefixes=PREFIX,packets_per_language=2048,
        characters_edited=0,geometry='Whole corpus windows at natural word starts with exact existing prefix trie; c0 excluded; common-reset c1 framing; no forced ciphertext matches.',
        continuation='No inserted repeat blocks or edited words; complete source windows, clipped only at message ends.',
        interpretation='Conditional corpus-window sampling law; not a distribution over all possible English/Finnish documents.'))


def oracle_encode(k,pt):
    d=k['deck'][:];o=[];mem=[0]*k.get('width',0);state=0
    for a in pt:
        if k['family']=='shared_class':
            o.append(d[k['read'][a]]);q=k['shuffles'][k['classes'][a]]
        elif k['family']=='recency':
            p=k['read'][a];v=d.pop(p);d.insert(0,v);o.append(v);continue
        elif k['family']=='finite_memory':
            q=(k['rank'][a]+sum(x*y for x,y in zip(mem,k['weight']))+k['offset'])%82
            state=(state+q+1)%83;o.append(d[state]);mem=(mem+[k['rank'][a]])[1:];continue
        else:q=k['actions'][a]
        inverse=[0]*83
        for new,old in enumerate(q):inverse[old]=new
        nextdeck=[None]*83
        for old,card in enumerate(d):nextdeck[inverse[old]]=card
        d=nextdeck
        if k['family']!='shared_class':o.append(d[0])
    return o


def oracle_features(S):
    """Independent NumPy/counter/run implementation of every frozen column."""
    import numpy as np
    from lag4_isomorph_precision import fast_scan
    d={};full=list(itertools.chain.from_iterable(S));late=[s[49:] for s in S]
    def add(g,k,v):d[g+':'+k]=float(v)
    def hist(x,n=83):return np.bincount(x,minlength=n).astype(float)
    def ent(x):
        x=np.asarray(x,float);x=x[x>0];p=x/x.sum()
        return float(-(p*np.log(p)).sum()) if len(x) else 0.
    def avg(x):return sum(x)/len(x) if len(x) else 0.
    def quant(x):return sorted(x)[(len(x)-1)//2] if len(x) else 0
    f=hist(full);n=len(full);mu=n/83;sd=float(np.std(f));supports=[len(set(s)) for s in S]
    vals=dict(support=sum(f>0),entropy=ent(f)/math.log(83),maximum=max(f),minimum=min(f),cv=sd/mu,
        chi2=sum((f-mu)**2/mu),top5=sum(sorted(f,reverse=True)[:5])/n,
        collision=sum(f*(f-1))/(n*(n-1)),skew=float(np.mean(((f-mu)/(sd or 1))**3)),
        gini=float(np.abs(f[:,None]-f[None,:]).sum()/(2*83*n)),message_support_mean=avg(supports),message_support_min=min(supports))
    for k,v in vals.items():add('frequency',k,v)
    for label,ss in [('full',S),('late',late)]:
        for lag in range(1,41):
            den=sum(max(0,len(s)-lag) for s in ss)
            add('lags',label+':'+str(lag),sum(a==b for s in ss for a,b in zip(s,s[lag:]))/den)
        bins=[0]*8;gaps=[]
        for s in ss:
            for i,c in enumerate(s):
                prev=[j for j in range(i) if s[j]==c]
                if not prev:bins[7]+=1;continue
                q=i-prev[-1];gaps.append(q)
                b=0 if q<=2 else 1 if q<=4 else 2 if q<=8 else 3 if q<=16 else 4 if q<=32 else 5 if q<=64 else 6
                bins[b]+=1
        for i,v in enumerate(bins):add('recurrence',label+':bin'+str(i),v/sum(map(len,ss)))
        add('recurrence',label+':mean_gap',avg(gaps));add('recurrence',label+':median_gap',quant(gaps))
    hs=[h for h in fast_scan({str(i):s[25:] for i,s in enumerate(S)},0,False)
        if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1]]
    iso=[max([0]+[h[6] for h in hs]),max([0]+[h[2]-h[1] for h in hs if h[6]>=3])]
    iso += [sum(h[6]>=k for h in hs) for k in [3,5,7,9]]
    iso += [sum(h[6] for h in hs if h[6]>=3),max([0]+[h[6]/(h[2]-h[1]) for h in hs if h[6]>=3])]
    for k,v in zip(['max_strength','max_length_strength3','count3','count5','count7','count9','total_strength3','max_strength_fraction'],iso):add('isomorphs',k,v)
    curves=[[] for _ in range(40)];triples=[];runs=[];firsts=[];diff4=0;isolated=0;tripleruns=[]
    for i,j in itertools.combinations(range(9),2):
        cp=lcp(S[i],S[j]);bits=[a==b for a,b in zip(S[i][cp:],S[j][cp:])]
        for k in range(1,41):
            if k<len(bits):curves[k-1].append(bits[k])
        triple=({i,j}<=set([0,1,2])) or ({i,j}<=set([6,7,8]))
        if triple:triples.append(avg(bits[1:41]))
        firsts.append(next((k for k,v in enumerate(bits) if k and v),len(bits)))
        for v,g in itertools.groupby(bits):
            z=len(list(g))
            if v:
                runs.append(z)
                if triple:tripleruns.append(z)
            elif z==4:diff4+=1
        isolated+=sum(bits[k-1] and not bits[k] and bits[k+1] for k in range(1,len(bits)-1))
    for i,x in enumerate(curves):add('divergence','offset'+str(i+1),avg(x))
    for k,v in [('early1_10',avg([avg(x) for x in curves[:10]])),('early11_25',avg([avg(x) for x in curves[10:25]])),('late26_40',avg([avg(x) for x in curves[25:]])),('triple_mean1_40',avg(triples))]:add('divergence',k,v)
    for k in [2,3,5,8]:add('rejoin','run_count'+str(k),sum(v>=k for v in runs))
    for k,v in [('max_run',max([0]+runs)),('triple_max_run',max([0]+tripleruns)),('median_first',quant(firsts)),('mean_first',avg(firsts)),('difference_runs4',diff4),('isolated_differences',isolated)]:add('rejoin',k,v)
    for k in range(10):
        v=[a for s in S for a in s[len(s)*k//10:len(s)*(k+1)//10]]
        add('position','entropy_decile'+str(k),ent(hist(v))/math.log(83));add('position','mean_decile'+str(k),avg(v))
    m=np.zeros((83,83))
    for s in late:
        for a,b in zip(s,s[1:]):m[a,b]+=1
    count=m.sum();joint=ent(m.flatten());cond=joint-ent(m.sum(axis=1))
    for k,v in dict(rank=np.linalg.matrix_rank(m,tol=1e-9),joint_entropy=joint,conditional_entropy=cond,
        mutual_information=ent(m.sum(axis=0))-cond,support=np.count_nonzero(m),max_count=m.max(),
        reverse_mass=np.minimum(m,m.T).sum()/count,asymmetry=np.abs(m-m.T).sum()/(2*count),reciprocal_support=np.count_nonzero((m>0)&(m.T>0))).items():add('transitions',k,v)
    first=[s[0] for s in S];last=[s[-1] for s in S]
    for k,v in dict(first_support=len(set(first)),last_support=len(set(last)),last_entropy=ent(hist(last)),
        first_mean=avg(first),last_mean=avg(last),first_last_equal=sum(s[0]==s[-1] for s in S),
        last_collisions=sum(v*(v-1)/2 for v in Counter(last).values()),last_seen_before=sum(s[-1] in s[:-1] for s in S)).items():add('endpoints',k,v)
    tv=[];de=[];dm=[];slopes=[]
    for s in S:
        mid=len(s)//2;a=hist(s[:mid])/mid;b=hist(s[mid:])/(len(s)-mid)
        tv.append(float(np.abs(a-b).sum()/2));de.append((ent(b)-ent(a))/math.log(83));dm.append(avg(s[mid:])-avg(s[:mid]))
        xx=np.arange(len(s))-(len(s)-1)/2;slopes.append(float(np.dot(xx,np.asarray(s)-avg(s))/np.dot(xx,xx)))
    for k,v in dict(mean_tv=avg(tv),max_tv=max(tv),mean_entropy_change=avg(de),mean_abs_entropy_change=avg(list(map(abs,de))),mean_label_change=avg(dm),mean_abs_label_change=avg(list(map(abs,dm))),mean_slope=avg(slopes),mean_abs_slope=avg(list(map(abs,slopes)))).items():add('drift',k,v)
    for off in range(-10,11):
        h=0;den=0
        for i,j in itertools.combinations(range(9),2):
            for k in range(max(25,25-off),min(len(S[i]),len(S[j])-off)):
                h+=S[i][k]==S[j][k+off];den+=1
        add('alignment','offset'+str(off),h/den)
    for mod in [2,3,5,7]:
        h=hist([v%mod for v in full],mod);chi=0
        for r in range(mod):
            expected=n*sum(v%mod==r for v in range(83))/83;chi+=(h[r]-expected)**2/expected
        add('residues','chi2_mod'+str(mod),chi)
        add('residues','adjacent_same_mod'+str(mod),sum(a%mod==b%mod for s in late for a,b in zip(s,s[1:]))/sum(len(s)-1 for s in late))
    schema=get('SCHEMA.json');assert set(d)==set(schema['names'])
    return [d[k] for k in schema['names']]


def check_oracles(rows):
    import numpy as np
    err=0.;cells=0
    for row in rows:
        expected=[oracle_encode(row['key'],p) for p in row['source']['plaintext']]
        assert expected==row['ciphertext']
        values=oracle_features(expected)
        if len(row['features'])==len(values):
            diff=float(np.max(np.abs(np.array(values)-row['features'])))
            assert diff<1e-8,(row['family'],row['trial'],diff,
                get('SCHEMA.json')['names'][int(np.argmax(np.abs(np.array(values)-row['features'])))])
            err=max(err,diff);cells+=len(values)
    return dict(packets=len(rows),encode_events=sum(sum(map(len,r['ciphertext'])) for r in rows),feature_cells=cells,max_abs_error=err)


def controls():
    guard('independent Python full encoder/battery controls before target')
    assert get('JS_CONTROLS.json')['status']=='PASS'
    rows=get('generated/CONTROL_ORACLES.json');counts=check_oracles(rows)
    put('PYTHON_CONTROLS.json',dict(status='PASS',created_utc=stamp(),**counts,
        transition_rank='Independent NumPy SVD tolerance1e-9 versus JS partial-pivot elimination',
        isomorph_detector='Previously source-validated Python sliding-window detector versus JS port, filtered by frozen selection',
        original_key_gate_credit=0))
    print(json.dumps(counts))


def holm(p):
    order=sorted(range(len(p)),key=lambda i:p[i]);out=[1.]*len(p);last=0.
    for rank,i in enumerate(order):
        last=max(last,min(1.,p[i]*(len(p)-rank)));out[i]=last
    return out


def tails(x,values):
    import numpy as np
    a=np.asarray(values,float)
    lo=(1+np.sum(a<=x,axis=0))/(len(a)+1)
    hi=(1+np.sum(a>=x,axis=0))/(len(a)+1)
    return lo,hi,np.minimum(1,2*np.minimum(lo,hi))


def analysis():
    import numpy as np
    guard('initial ensemble ranks, joint scores and universal percentile screen')
    schema=get('SCHEMA.json');names=schema['names'];m=len(names);eye=np.array(get('EYE_FEATURES.json')['values']);groups=np.array(schema['groups'])
    target_check=oracle_features([json.loads((ROOT/EYE).read_bytes())['messages'][n]['values'][1:] for n in NAMES])
    assert np.max(np.abs(np.array(target_check)-eye))<1e-8
    by={};allp=[];fit=[];simulations=0
    for f in FAMILIES:
        data=get('generated/DISCOVERY_'+f+'.json');a=np.array([r['values'] for r in data['rows']]);simulations+=len(a)
        assert data['names']==names
        lo,hi,p=tails(eye,a);allp.append(p)
        summaries=[]
        for j,n in enumerate(names):
            summaries.append(dict(name=n,eye=float(eye[j]),lower=float(lo[j]),upper=float(hi[j]),p_two=float(p[j]),
                q01=float(np.quantile(a[:,j],.01)),q99=float(np.quantile(a[:,j],.99)),mean=float(np.mean(a[:,j])),sd=float(np.std(a[:,j]))))
        train=a[:256];cal=a[256:512];test=a[512:];mu=train.mean(axis=0);sd=np.maximum(train.std(axis=0),1e-9)
        def score(x):
            z=np.minimum(100,((np.asarray(x)-mu)/sd)**2)
            return np.array([z[...,groups==g].mean(axis=-1) for g in range(12)]).mean(axis=0)
        sc=score(cal);target=float(score(eye));selfscores=score(test)
        joint=(1+sum(sc>=target))/(len(sc)+1)
        selfp=(1+(sc[:,None]>=selfscores).sum(axis=0))/(len(sc)+1)
        fit.append(dict(family=f,joint_p=float(joint),distance=target,calibration_sets=len(cal),training_sets=len(train),test_sets=len(test),
            self_test_rejections05=int(sum(selfp<=.05)),self_test_rejections01=int(sum(selfp<=.01)),
            outside_central98=int(sum(np.minimum(lo,hi)<=.01)),group_distance=[float(np.minimum(100,((eye-mu)/sd)**2)[groups==g].mean()) for g in range(12)]))
        by[f]=summaries
    allp=np.array(allp);globalp=allp.max(axis=0);adjusted=holm(globalp.tolist())
    familyadj=holm(allp.flatten().tolist());screens=[]
    with (OUT/'PERCENTILES.csv').open('x',encoding='utf8',newline='\n') as out:
        out.write('family,statistic,eye,lower_add1,upper_add1,p_two,q01,q99,mean,sd,holm_7m\n')
        for fi,f in enumerate(FAMILIES):
            for j,r in enumerate(by[f]):
                out.write(','.join([f,r['name']]+[format(r[k],'.12g') for k in ['eye','lower','upper','p_two','q01','q99','mean','sd']]+[format(familyadj[fi*m+j],'.12g')])+'\n')
    for j,n in enumerate(names):
        if all(min(by[f][j]['lower'],by[f][j]['upper'])<=.01 for f in FAMILIES):
            screens.append(dict(name=n,index=j,eye=float(eye[j]),discovery_global_p=float(globalp[j]),discovery_global_holm=adjusted[j],
                families={f:{k:by[f][j][k] for k in ['lower','upper','p_two','q01','q99','mean']} for f in FAMILIES}))
    fit.sort(key=lambda r:(-r['joint_p'],r['distance']))
    put('DISCOVERY.json',dict(status='COMPLETE',created_utc=stamp(),families=len(FAMILIES),simulations=simulations,statistics=m,
        global_screen_count=len(screens),all_family_screen=screens,global_holm_min=min(adjusted),
        percentile_table='PERCENTILES.csv',fit=fit,best_family=fit[0]['family'],
        target_full_independent_feature_replay=True,interpretation='Predictive ensembles conditional on known geometry, not a fitted posterior over keys or a universal cipher exclusion.'))
    print(json.dumps(dict(simulations=simulations,statistics=m,screens=[r['name'] for r in screens],fit=fit)))


def fresh_analysis():
    import numpy as np
    guard('fresh-batch anomaly confirmation with full battery correction')
    d=get('DISCOVERY.json');screen=d['all_family_screen'];names=[r['name'] for r in screen];m=d['statistics'];eye=[r['eye'] for r in screen]
    p=[1.]*m;details=[];sims=0
    if screen:
        by={}
        for f in FAMILIES:
            v=get('generated/FRESH_'+f+'.json');assert v['names']==get('SCHEMA.json')['names']
            a=np.array([r['values'] for r in v['rows']])[:,[r['index'] for r in screen]];sims+=len(a);lo,hi,pp=tails(eye,a)
            by[f]=[dict(lower=float(lo[j]),upper=float(hi[j]),p_two=float(pp[j]),mean=float(a[:,j].mean()),
                sd=float(a[:,j].std()),q01=float(np.quantile(a[:,j],.01)),q99=float(np.quantile(a[:,j],.99)),
                lower_count=int(sum(a[:,j]<=eye[j])),upper_count=int(sum(a[:,j]>=eye[j]))) for j in range(len(names))]
        for j,row in enumerate(screen):
            pp=max(by[f][j]['p_two'] for f in FAMILIES);p[row['index']]=pp
            details.append(dict(name=row['name'],index=row['index'],eye=row['eye'],global_p=pp,
                families={f:by[f][j] for f in FAMILIES}))
    adj=holm(p)
    for row in details:
        row['global_holm']=adj[row['index']];row['confirmed']=row['global_holm']<=.05
    put('CONFIRMATION.json',dict(status='COMPLETE',created_utc=stamp(),statistics_in_correction=m,
        tested_statistics=len(screen),fresh_sets=sims,fresh_sets_per_family=sims//7,details=details,
        confirmed=[r for r in details if r['confirmed']],minimum_two_sided_resolution=2/(get('PROTOCOL.json')['fresh_per_family']+1),
        no_fresh_batch_needed=not bool(screen),
        interpretation='Family-mixture predictive tail claims only; dependencies among battery columns retained by conservative Holm correction. Source genealogy and key priors are assumptions.'))
    print(json.dumps(dict(tested=len(screen),fresh_sets=sims,confirmed=[r['name'] for r in details if r['confirmed']])))


def verify_simulations():
    guard('independent selected simulation encoder/features verification')
    result={}
    for f in FAMILIES:
        result[f]=check_oracles(get('generated/DISCOVERY_CHECKS_'+f+'.json'))
    put('SIMULATION_VERIFICATION.json',dict(status='PASS',created_utc=stamp(),families=result,
        packets=sum(v['packets'] for v in result.values()),cells=sum(v['feature_cells'] for v in result.values()),
        all_complete_receipts=all(get('DISCOVERY_'+f+'.json')['status']=='COMPLETE' for f in FAMILIES)))
    print(json.dumps(result))


if __name__=='__main__':
    stages={'scope':scope,'prepare':prepare,'controls':controls,'analysis':analysis,
        'fresh_analysis':fresh_analysis,'verify_simulations':verify_simulations}
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=stages);a=ap.parse_args()
    stages[a.stage]()
