"""Frozen public source-law controls, no unknown-key recovery. Stdlib only."""
import argparse, collections, hashlib, itertools, json, math, random, re, statistics, time, unicodedata
from pathlib import Path
from datetime import datetime, timezone
from class_xgak import make_key, encode as ce, decode as cd, forbidden_pairs
from lag4_isomorph_precision import fast_scan, encode as old_encode, decode as old_decode
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/prose_vs_command_streams_20261024'
GEN=OUT/'generated'
START='2026-10-24T16:07:15Z'
DEADLINE=datetime(2026,10,24,19,7,15,tzinfo=timezone.utc)
SEED=20261024160715
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
TRIMS=[0,24,24,2,5,5,9,20,20]
TYPES=['prose','commands','codewords','numbers','shuffled','uniform']
FAMS=['class_shuffle','in_faro','move_to_front','finite_memory_gap']
REGIMES=['independent','edited','repeat','group_edited','group_repeat']
SOURCES={'en':'data/reference_texts/kalevala_english_pg5186.txt','fi':'data/raw/gutenberg_45046_finnish.txt'}

def guard():
    if datetime.now(timezone.utc)>=DEADLINE: raise TimeoutError('Hard deadline; stop without restart')
def sha(b):return hashlib.sha256(b).hexdigest()
def put(name,obj):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():raise FileExistsError(p)
    p.write_text(json.dumps(obj,ensure_ascii=True,separators=(',',':'))+'\n',encoding='utf8')
def get(name):return json.loads((OUT/name).read_bytes())
def stamp():return datetime.now(timezone.utc).isoformat()
def norm(t,alpha):
    return ' '.join(''.join(c if c in alpha else ' ' for c in unicodedata.normalize('NFC',t).upper()).split())
def lcp(a,b):return next((i for i,(u,v) in enumerate(zip(a,b)) if u!=v),min(len(a),len(b)))
def faro():return [v for j in range(41) for v in (42+j,j)]+[41]
def key(fam,A,seed):
    r=random.Random(seed)
    if fam=='class_shuffle':return make_key(83,[i//10 for i in range(A)],seed)
    d={'deck':r.sample(range(83),83)}
    if fam=='in_faro':
        h=faro();qs=r.sample(range(81),A)
        d.update(cuts=qs,actions=[[(h[(x+q)%83]-q)%83 for x in range(83)] for q in qs])
    elif fam=='move_to_front':d['rank']=r.sample(range(A),A)
    else:d['offset']=r.randrange(82)
    return d

def encode(f,k,p):
    if f=='class_shuffle':return ce(k,p)
    if f!='in_faro':return old_encode(f,k,p)
    d=k['deck'][:];o=[]
    for a in p:d=[d[q] for q in k['actions'][a]];o.append(d[0])
    return o

def decode(f,k,c,A):
    if f=='class_shuffle':return cd(k,c)
    d=k['deck'][:];o=[];mem=[0]*3;prev=0
    for v in c:
        if f=='in_faro':
            ps=[a for a in range(A) if d[k['actions'][a][0]]==v];assert len(ps)==1
            a=ps[0];d=[d[q] for q in k['actions'][a]]
        elif f=='move_to_front':
            p=d.index(v);a=k['rank'].index(82-p);d.pop(p);d.insert(0,v)
        else:
            q=(v-prev-1)%83;assert q<82
            a=(q-sum(mem)-k['offset'])%82;assert a<A
            prev=v;mem=(mem+[a])[-3:]
        o.append(a)
    return o

def corpus(lang):
    rel=SOURCES[lang];raw=(ROOT/rel).read_bytes();t=raw.decode('utf8')
    if lang=='en':t=t[t.index('The following translation was undertaken'):];t=t[:t.index('\nPROEM')]
    else:t=t[t.index('Ennen muinoin, jolloinka'):];t=t[:t.index('*** END OF THE PROJECT GUTENBERG')]
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='fi' else '')+' '
    # Whole prose sentences are sampled, concatenated, then exactly length-clipped.
    ss=[norm(s,alpha) for s in re.split(r'[.!?]+',t)]
    ss=[s for s in ss if len(s)>=60 and len(s)<=1800]
    assert len(ss)>50
    return alpha,ss,dict(path=rel,bytes=len(raw),sha256=sha(raw),sentences=len(ss),selected_region_sha256=sha(t.encode()))

def matched(chunk,kind,rng,alpha):
    if kind=='prose':return chunk[:]
    if kind=='uniform':return [rng.randrange(len(alpha)) for _ in chunk]
    bag=collections.Counter(chunk);result=[]
    if kind=='shuffled':result=chunk[:];rng.shuffle(result);return result
    if kind=='commands':
        ops=[alpha.index(c) for c in 'AEIOU '];args=[i for i in range(len(alpha)) if i not in ops]
        opbag=[a for a in ops for _ in range(bag[a])];argbag=[a for a in args for _ in range(bag[a])]
        rng.shuffle(opbag);rng.shuffle(argbag)
        # RECORD := OPCODE ARG*. Each opcode permits defaults and a variable argument vector.
        # Balanced argument counts are randomly assigned to records, independent of key/classes.
        if not opbag:return argbag
        sizes=[0]*len(opbag)
        for _ in argbag:sizes[rng.randrange(len(sizes))]+=1
        for a,n in zip(opbag,sizes):result.append(a);result+=argbag[:n];del argbag[:n]
    elif kind=='numbers':
        # Ordered finite-alphabet numerical records: ascending rank runs, random record boundaries.
        # Each symbol is its explicit ordinal digit value in base A; header is a separate field.
        while sum(bag.values()):
            width=rng.randrange(2,9)
            for a in sorted(bag):
                if bag[a]:result.append(a);bag[a]-=1;width-=1
                if width==0:break
    else:
        # Repeat a 2..5-symbol codeword up to four times, limited by the exact bag.
        while sum(bag.values()):
            available=[a for a,n in bag.items() if n]
            motif=rng.choices(available,weights=[bag[a] for a in available],k=min(rng.randrange(2,6),sum(bag.values())))
            need=collections.Counter(motif)
            copies=min([4]+[bag[a]//n for a,n in need.items()])
            if copies==0:motif=[rng.choice(available)];need=collections.Counter(motif);copies=1
            result+=motif*copies
            for a,n in need.items():bag[a]-=n*copies
    assert collections.Counter(result)==collections.Counter(chunk)
    return result

def prepare():
    guard();meta={};allpack=[];keys={};geometry=[]
    for li,lang in enumerate(['en','fi']):
        alpha,sents,meta[lang]=corpus(lang);A=len(alpha)
        for ri,reg in enumerate(REGIMES):
            for trial in range(48):
                guard();seed=SEED+li*10000000+ri*100000+trial*100
                r=random.Random(seed);chunks={}
                def chunk(tag,n):
                    if tag not in chunks:
                        st=' '.join(r.choice(sents) for _ in range(8));assert len(st)>=n
                        chunks[tag]=[alpha.index(c) for c in st[:n]]
                    assert len(chunks[tag])==n
                    return tag
                # A 25-symbol common framing field is shared by all paired source laws.
                header=[alpha.index(c) for c in (' '.join(r.choice(sents) for _ in range(3)))[:25]]
                headers=[header[:] for _ in NAMES]
                # Prefix tree fork choices are made without looking at any encoder or Eye mask.
                groups=[(2,[[0,1,2],[3,4,5,6,7,8]]),(5,[[3],[5],[4,6,7,8]]),(9,[[4],[6,7,8]]),(20,[[6],[7],[8]]),(24,[[0],[1],[2]])]
                for pos,gs in groups:
                    vals=r.sample(range(A),len(gs))
                    for g,v in zip(gs,vals):
                        for j in g:headers[j][pos]=v
                plans=[];edits={}
                common=chunk('edited_core',min(LENGTHS)-25) if reg=='edited' else None
                block=chunk('repeat_block',36) if reg=='repeat' else None
                for j,n in enumerate(LENGTHS):
                    remain=n-25
                    group='early' if j in (0,1,2) else 'late' if j in (6,7,8) else 'solo'+str(j)
                    if reg=='independent' or (reg.startswith('group_') and group.startswith('solo')):plan=[chunk('ind_'+str(j),remain)]
                    elif reg in ('edited','group_edited'):
                        size=73 if reg=='edited' or group=='early' else 88
                        core=common if reg=='edited' else chunk(group+'_core',size)
                        plan=[core]
                        if remain>size:plan.append(chunk('extra_'+str(j),remain-size))
                        # Independent sparse swaps conserve every symbol count; no mask/key targeting.
                        edits[j]=[(r.randrange(size),r.randrange(size)) for _ in range(2)]
                    else:
                        before=r.randrange(10,remain-36-4)
                        useblock=block if reg=='repeat' else chunk(group+'_repeat',36)
                        plan=[chunk('before_'+str(j),before),useblock,chunk('after_'+str(j),remain-before-36)]
                    plans.append(plan)
                pid=f'{lang}_{reg}_{trial:02d}'
                # Texts and branch edits are complete before any key generation.
                packetsets={}
                for ki,kind in enumerate(TYPES):
                    rr=random.Random(seed+50000+ki)
                    cooked={tag:matched(ch,kind,rr,alpha) for tag,ch in chunks.items()}
                    ps=[]
                    for j,plan in enumerate(plans):
                        tail=sum((cooked[tag] for tag in plan),[])
                        if j in edits:
                            for u,v in edits[j]:tail[u],tail[v]=tail[v],tail[u]
                        ps.append(headers[j]+tail)
                    packetsets[kind]=ps
                for kind,ps in packetsets.items():
                    for j in range(9):
                        assert len(ps[j])==LENGTHS[j]
                        if kind!='uniform':assert collections.Counter(ps[j])==collections.Counter(packetsets['prose'][j])
                    cps=[lcp(ps[a],ps[b]) for a,b in itertools.combinations(range(9),2)]
                    if not geometry:geometry=cps
                    assert cps==geometry
                    allpack.append(dict(id=pid,language=lang,regime=reg,trial=trial,split=['train','calibrate','test'][trial//16],source=kind,alphabet=alpha,plaintext=ps))
                keys[pid]={f:key(f,A,seed+900000000+1000000*fi) for fi,f in enumerate(FAMS)}
    put('generated/PUBLIC_INPUTS.json',dict(packets=allpack,keys=keys))
    put('FREEZE.json',dict(status='FROZEN before new Eye values/statistics',created_utc=stamp(),start_utc=START,deadline_utc=DEADLINE.isoformat(),baseline='65b0adf4001a8c9351ae2ab244cead3a998457f8',seed=SEED,per_language_regime_source=48,splits=[16,16,16],source_types=TYPES,encoders=FAMS,regimes=REGIMES,corpora=meta,body_lengths=LENGTHS,prefix_trims=TRIMS,pair_prefixes=geometry,source_packets=len(allpack),encoder_packets=len(allpack)*4,public_inputs_sha256=sha((GEN/'PUBLIC_INPUTS.json').read_bytes()),exact_marginal_pairs=len(allpack)//6*4*9,uniform_is_unmatched_frequency_floor=True,header='25-symbol source-derived framing field paired across all source types; LCP fork positions only are fixed; all retained in output; early-source evidence therefore limited',source_genealogy='independent suffixes; shared 73-symbol core with two independent swaps per message; or one shared36 block at independent positions',no_mask_or_key_edit_selection=True,alphabet_classes='EN27 A-Z SPACE: floor(index/10), sizes10/10/7; FI30 A-Z ÅÄÖ SPACE:10/10/10',command_tokens='A MOVE, E CAST, I TURN, O USE, U WAIT, SPACE SET; remaining IDs ARG0.. in alphabet order; RECORD=OPCODE ARG*, defaults permitted; each suffix chunk starts a new record field',numeric_tokens='Every symbol has its alphabet ordinal as base-A digit. Sorted short digit runs are numerical records; lengths2..8; record boundaries retained only in generator, no extra emission.',power='Train classifier and joint distances on first16 trials, calibrate conformal distances on next16, evaluate on final16; same trial grouped across language/regime/source/encoder to prevent key/content leakage; source discrimination before any new Eye computation',joint_rule='Six equally weighted groups: lags2..20, nearest-recurrence bins, isomorph max/counts with L>=24 & literal<=25% in prefix-trimmed tails, early divergence/rejoin, support/frequency, no-doubles. Group standardized squared distances to trained source centroids; split conformal upper-tail p. Separate regimes and pooled. No posterior probabilities; pooled menus exploratory.',input_allowlist=['AGENTS.md','README.md','notes/IDEAS.md','notes/AGENT_ONLY_DIRECTIONS_20261024.md','notes/LAG4_AND_ISOMORPH_PRECISION_20261024.md','notes/ISOMORPH_SIGMA_DECK_MOVES_20261024.md','results/fresh_eyes_20261024/FRESH_REPORT.md','results/divergence_text_hunt_20261023/PROFILES.json','data/research-map.json',*SOURCES.values(),'scripts/class_xgak.py','scripts/lag4_isomorph_precision.py','scripts/isomorph_sigma_deck_moves_20261024.py','scripts/infaro_joint_test_20261024.py','data/derived/messages.json after controls','task-owned outputs'],owned_paths=['scripts/prose_vs_command_streams_20261024.py','scripts/prose_vs_command_streams_20261024.cjs','notes/PROSE_VS_COMMAND_STREAMS_20261024.md','results/prose_vs_command_streams_20261024/','notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'],original_key_gate_credit=0,scope='Tier1 reused-public-data source-law diagnostic, no key fitting or blind claim'))
    print(json.dumps({'packets':len(allpack),'keys':len(keys),'frozen_utc':stamp()}))

def controls():
    guard();data=get('generated/PUBLIC_INPUTS.json');rows=[];oracles=[]
    for lang in ['en','fi']:
        p=next(p for p in data['packets'] if p['language']==lang);A=len(p['alphabet'])
        for f in FAMS:
            k=data['keys'][p['id']][f]
            if f=='class_shuffle':assert not forbidden_pairs(k)
            # Full-support position orbit and all possible adjacent plaintext pairs.
            if f=='class_shuffle':bank=k['shuffles'];starts=k['read']
            elif f=='in_faro':bank=k['actions'];starts=[0]
            elif f=='move_to_front':
                bank=[]
                for rank in k['rank']:
                    pos=82-rank;bank.append([pos]+list(range(pos))+list(range(pos+1,83)))
                starts=[82-rank for rank in k['rank']]
            else:bank=[];starts=[]
            reach=set(starts)
            while bank:
                new=reach|{s[x] for s in bank for x in reach}
                if new==reach:break
                reach=new
            assert len(reach)==83 or f=='finite_memory_gap'
            count=0
            for a,b in itertools.product(range(A),repeat=2):
                ct=encode(f,k,[a,b]);assert ct[0]!=ct[1];assert decode(f,k,ct,A)==[a,b];count+=1
            for reg in REGIMES:
                pp=next(x for x in data['packets'] if x['language']==lang and x['regime']==reg)
                kk=data['keys'][pp['id']][f]
                cts=[encode(f,kk,pt) for pt in pp['plaintext']]
                for pt,ct in zip(pp['plaintext'],cts):assert decode(f,kk,ct,A)==pt
                oracles.append(dict(id=pp['id'],source='prose',family=f,ciphertext=cts))
            rows.append(dict(language=lang,family=f,all_pair_roundtrips=count,reachable_labels=len(reach) if bank else 83))
    put('generated/PYTHON_ORACLES.json',oracles)
    put('PYTHON_CONTROLS.json',dict(status='PASS',created_utc=stamp(),rows=rows,full_packet_roundtrips=len(oracles)*9,finite_support_proof='A constant source letter yields a nonzero fixed gap after memory fills; because83 is prime every label is reachable.',no_unknown_key_fit=True))
    print(json.dumps({'status':'PASS','rows':len(rows),'packets':len(oracles)}))

def verify():
    guard();data=get('generated/PUBLIC_INPUTS.json');rows=get('generated/FEATURES.json');oracles=get('generated/JS_CHECKS.json');counts=collections.Counter()
    by={(p['id'],p['source']):p for p in data['packets']}
    # Independent detector replay uses existing Python implementation, not JS logic.
    for row in oracles:
        p=by[row['id'],row['source']];f=row['family'];A=len(p['alphabet']);k=data['keys'][p['id']][f]
        cts=[encode(f,k,pt) for pt in p['plaintext']]
        assert cts==row['ciphertext'];counts['encoder_packets']+=1
        ss={n:ct[t:] for n,ct,t in zip(NAMES,cts,TRIMS)}
        hits=[h for h in fast_scan(ss,0,False) if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1]]
        wanted=[max([0]+[h[6] for h in hits])]+[sum(h[6]>=v for h in hits) for v in [3,5,7]]
        assert row['iso']==wanted,(row['id'],f,wanted,row['iso']);counts['detector_packets']+=1
        expected=independent_features(cts,wanted)
        measured=next(r['features'] for r in rows if r['id']==row['id'] and r['source']==row['source'] and r['family']==f)
        assert len(expected)==len(measured)
        assert max(abs(a-b) for a,b in zip(expected,measured))<1e-10
        counts['all_feature_packets']+=1
    assert len(rows)==get('FREEZE.json')['encoder_packets']
    assert sha((GEN/'PUBLIC_INPUTS.json').read_bytes())==get('FREEZE.json')['public_inputs_sha256']
    assert all(row['features'][-1]==0 for row in rows)
    put('VERIFICATION.json',dict(status='PASS',created_utc=stamp(),independent_python=dict(counts),feature_packets=len(rows),no_doubles_packets=len(rows),frozen_input_hash_matches=sha((GEN/'PUBLIC_INPUTS.json').read_bytes())==get('FREEZE.json')['public_inputs_sha256']))
    print(json.dumps(dict(counts)))

def independent_features(cts, iso=None):
    """Separate Python counter/run implementation audits every JS feature."""
    tails=[c[49:] for c in cts]
    values=[sum(c[i]==c[i-lag] for c in tails for i in range(lag,len(c)))/sum(max(0,len(c)-lag) for c in tails) for lag in range(2,21)]
    bins=[0]*8
    for c in tails:
        for i,v in enumerate(c):
            previous=[j for j in range(i) if c[j]==v]
            gap=i-previous[-1] if previous else math.inf
            b=7 if math.isinf(gap) else 0 if gap<=2 else 1 if gap==3 else 2 if gap==4 else 3 if gap<=8 else 4 if gap<=16 else 5 if gap<=32 else 6
            bins[b]+=1
    values += [v/sum(map(len,tails)) for v in bins]
    if iso is None:
        hs=[h for h in fast_scan({n:c[t:] for n,c,t in zip(NAMES,cts,TRIMS)},0,False) if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1]]
        iso=[max([0]+[h[6] for h in hs])]+[sum(h[6]>=v for h in hs) for v in (3,5,7)]
    values+=iso
    equal=positions=isolated=bursts=maxrun=focus=0
    for i,j in itertools.combinations(range(9),2):
        x,y=cts[i],cts[j];start=lcp(x,y);bits=[a==b for a,b in zip(x[start:start+25],y[start:start+25])]
        equal+=sum(bits[1:]);positions+=len(bits)-1
        isolated+=sum(not bits[t] and bits[t-1] and bits[t+1] for t in range(1,len(bits)-1))
        bursts+=sum(not v and len(list(g))==4 for v,g in itertools.groupby(bits))
        maxrun=max([maxrun]+[len(list(g)) for v,g in itertools.groupby(bits[1:]) if v])
        if (i,j) in [(0,1),(6,8)]:focus+=sum(bits[1:])
    values += [equal/positions,isolated,bursts,maxrun,focus]
    freq=collections.Counter(itertools.chain.from_iterable(cts));n=freq.total();support=[len(set(c)) for c in cts]
    entropy=-sum(v/n*math.log(v/n) for v in freq.values())/math.log(83)
    doubles=sum(a==b for c in cts for a,b in zip(c,c[1:]))
    values += [len(freq),statistics.mean(support),min(support),entropy,doubles/sum(len(c)-1 for c in cts)]
    return values

def analysis_models(rows, schema):
    """Training uses disjoint trial IDs; scale each feature group equally."""
    groups=schema['groups']; models={}
    for f in FAMS:
        train=[r for r in rows if r['family']==f and r['split']=='train']
        scale=[]
        for i,g in enumerate(groups):
            v=[r['features'][i] for r in train]
            # Measurement-resolution floor, fixed without seeing target values.
            floor=.001 if g in (0,1) or schema['names'][i].endswith('_rate') else .0001 if schema['names'][i]=='entropy_fraction' else 1
            scale.append(max(floor,statistics.pstdev(v))*math.sqrt(groups.count(g)))
        for reg in ['pooled']+REGIMES:
            for source in TYPES:
                selected=[r for r in train if r['source']==source and (reg=='pooled' or r['regime']==reg)]
                mean=[statistics.mean(r['features'][i] for r in selected) for i in range(len(groups))]
                models[f,reg,source]=(mean,scale)
    return models

def distance(x, model):
    mean,scale=model
    return sum(((v-m)/s)**2 for v,m,s in zip(x,mean,scale))

def wilson(k,n):
    z=1.96;d=1+z*z/n;c=(k/n+z*z/(2*n))/d
    h=z*math.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))/d
    return [max(0,c-h),min(1,c+h)]

def cluster_accuracy(preds, other=None):
    groups=collections.defaultdict(list)
    for r in preds:
        if other is None:ok=r['predicted']==r['source']
        elif r['source'] in ('prose',other):
            ok=min(['prose',other],key=lambda s:r['distances'][s])==r['source']
        else:continue
        groups[r['id']].append(int(ok))
    vals=[sum(v)/len(v) for v in groups.values()]
    rng=random.Random(SEED+733);estimates=[]
    for _ in range(1999):estimates.append(statistics.mean(rng.choices(vals,k=len(vals))))
    estimates.sort()
    return dict(independent_packet_clusters=len(vals),bootstrap95=[estimates[49],estimates[1949]])

def power():
    guard();assert get('VERIFICATION.json')['status']=='PASS'
    rows=get('generated/FEATURES.json');schema=get('FEATURE_SCHEMA.json');models=analysis_models(rows,schema)
    output=[];calibration={};predictions=[]
    for f in FAMS:
        for reg in ['pooled']+REGIMES:
            tests=[r for r in rows if r['family']==f and r['split']=='test' and (reg=='pooled' or r['regime']==reg)]
            confusion={s:{t:0 for t in TYPES} for s in TYPES}
            correct=0;binary={s:dict(correct=0,n=0) for s in TYPES if s!='prose'}
            coverage={}
            for source in TYPES:
                cal=[distance(r['features'],models[f,reg,source]) for r in rows if r['family']==f and r['split']=='calibrate' and r['source']==source and (reg=='pooled' or r['regime']==reg)]
                calibration[f,reg,source]=cal
                true=[r for r in tests if r['source']==source]
                rejected=sum((1+sum(c>=distance(r['features'],models[f,reg,source]) for c in cal))/(len(cal)+1)<=.05 for r in true)
                coverage[source]=dict(n=len(true),rejected05=rejected,rate=rejected/len(true),wilson95=wilson(rejected,len(true)))
            for r in tests:
                ds={s:distance(r['features'],models[f,reg,s]) for s in TYPES}
                pred=min(TYPES,key=lambda s:ds[s]);confusion[r['source']][pred]+=1;correct+=pred==r['source']
                for other in binary:
                    if r['source'] in ['prose',other]:
                        pred2=min(['prose',other],key=lambda s:ds[s])
                        binary[other]['correct']+=pred2==r['source'];binary[other]['n']+=1
                predictions.append(dict(family=f,regime=reg,id=r['id'],source=r['source'],predicted=pred,distances=ds))
            pp=[r for r in predictions if r['family']==f and r['regime']==reg]
            for s,b in binary.items():b.update(accuracy=b['correct']/b['n'],**cluster_accuracy(pp,s))
            output.append(dict(family=f,regime=reg,test_packets=len(tests),correct=correct,accuracy=correct/len(tests),chance=1/6,cluster_uncertainty=cluster_accuracy(pp),confusion=confusion,prose_vs_other=binary,conformal_self_coverage=coverage))
    put('generated/TEST_PREDICTIONS.json',predictions)
    put('generated/MODELS.json',[dict(family=f,regime=r,source=s,mean=m[0],scale=m[1],calibration=calibration[f,r,s]) for (f,r,s),m in models.items()])
    put('POWER.json',dict(status='COMPLETE',created_utc=stamp(),method='Nearest centroid with training-only pooled feature standardization; six equally weighted groups. Split conformal squared-distance diagnostic. Pooled regime mixes equally; separate regimes are sensitivity tests. Ties use frozen source order.',training_trials='0..15',calibration_trials='16..31',heldout_trials='32..47',grouping='Same trial split across source, language, regime and supplied key, all encoders. No train/test public key or packet reuse.',rows=output,interpretation='Accuracy measures distinguishability of these declared sources, not posterior odds for actual plaintext. Self-coverage is held-out calibration/power sanity check. No target value read by this stage.'))
    print(json.dumps({'status':'COMPLETE','pooled':[{k:r[k] for k in ['family','accuracy','correct','test_packets']} for r in output if r['regime']=='pooled']}))

def describe(v):
    v=sorted(v);return dict(n=len(v),mean=statistics.mean(v),minimum=v[0],q05=v[int(.05*(len(v)-1))],median=statistics.median(v),q95=v[int(.95*(len(v)-1))],maximum=v[-1])

def compare():
    guard();eye=get('EYE_FEATURES.json');mods=get('generated/MODELS.json');rows=get('generated/FEATURES.json');schema=get('FEATURE_SCHEMA.json');out=[]
    raw=(ROOT/'data/derived/messages.json').read_bytes()
    assert sha(raw)==eye['input_sha256']
    cts=[json.loads(raw)['messages'][n]['values'][1:] for n in NAMES]
    replay=independent_features(cts)
    assert max(abs(a-b) for a,b in zip(replay,eye['features']))<1e-10
    for m in mods:
        f,reg,s=m['family'],m['regime'],m['source'];d=distance(eye['features'],(m['mean'],m['scale']));cal=m['calibration']
        p=(1+sum(v>=d for v in cal))/(len(cal)+1)
        gs=[]
        for g in range(6):
            z=[((v-u)/a)**2 for v,u,a,gg in zip(eye['features'],m['mean'],m['scale'],schema['groups']) if gg==g]
            gs.append(sum(z))
        pool=[r for r in rows if r['family']==f and r['source']==s and r['split']!='train' and (reg=='pooled' or r['regime']==reg)]
        feature_summary={n:describe([r['features'][i] for r in pool]) for i,n in enumerate(schema['names'])}
        maxidx=schema['names'].index('iso_max_constraints');isoge=sum(r['features'][maxidx]>=eye['features'][maxidx] for r in pool)
        simultaneous_box=sum(all(feature_summary[n]['q05']<=r['features'][i]<=feature_summary[n]['q95'] for i,n in enumerate(schema['names'])) for r in pool)
        out.append(dict(family=f,regime=reg,source=s,joint_distance=d,calibration_n=len(cal),joint_conformal_upper_p=p,rejected05=p<=.05,group_contributions=gs,evaluation_packets=len(pool),strength_ge_eye=isoge,feature_summary=feature_summary,synthetic_inside_own_marginal90_box=simultaneous_box))
    put('generated/MODEL_DIAGNOSTICS.json',out)
    compact=[{k:v for k,v in r.items() if k!='feature_summary' or r['regime']=='pooled'} for r in out]
    put('COMPARISON.json',dict(created_utc=stamp(),independent_python_eye_features='PASS',eye=dict(zip(schema['names'],eye['features'])),models=compact,limits='Reused exposed target; six source laws/four encoders/five genealogies/two languages are a finite exploratory menu. Conformal p is compatibility with one fully specified supplied-key/source ensemble, not a source probability, Bayes factor, universal exclusion or original-key gate credit. No target-dependent retuning.'))
    print(json.dumps({'pooled':[{k:r[k] for k in ['family','source','joint_conformal_upper_p','strength_ge_eye','evaluation_packets']} for r in out if r['regime']=='pooled']}))

def manifest():
    guard();paths=sorted(p for p in GEN.rglob('*') if p.is_file())
    put('MANIFEST.json',dict(created_utc=stamp(),dependencies='Python3.12 standard library; Node24 standard library; existing class_xgak.py and lag4_isomorph_precision.py',sources=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in [Path(__file__),ROOT/'scripts/prose_vs_command_streams_20261024.cjs',ROOT/'scripts/class_xgak.py',ROOT/'scripts/lag4_isomorph_precision.py']],generated=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in paths],seed=SEED,regeneration=['Use a new task-owned output directory and newly authorized deadline; historical receipts are never overwritten.','python -X utf8 scripts/prose_vs_command_streams_20261024.py prepare','python -X utf8 scripts/prose_vs_command_streams_20261024.py controls','node scripts/prose_vs_command_streams_20261024.cjs controls',*['node scripts/prose_vs_command_streams_20261024.cjs measure '+f for f in FAMS],'node scripts/prose_vs_command_streams_20261024.cjs combine','python -X utf8 scripts/prose_vs_command_streams_20261024.py verify','python -X utf8 scripts/prose_vs_command_streams_20261024.py power','node scripts/prose_vs_command_streams_20261024.cjs target','python -X utf8 scripts/prose_vs_command_streams_20261024.py compare','python -X utf8 scripts/prose_vs_command_streams_20261024.py manifest'],timeouts='Preparation/controls60s each; feature computation900s per encoder; verification120s; power120s; target30s; comparison60s; manifest30s. All bounded by19:07:15 UTC.'))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','controls','verify','power','compare','manifest']);args=ap.parse_args();guard();globals()[args.stage]()
