#!/usr/bin/env python3
"""Independent step91 implementation. No earlier experimental modules are imported."""
import os
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_name]='1'
import argparse, datetime as dt, hashlib, itertools, json, math, random, re, time
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/s2_redteam_20261029'
GEN=OUT/'generated'
PROTO=json.loads((OUT/'PROTOCOL.json').read_text())
NAMES=PROTO['framing']['names']
LENGTHS=PROTO['framing']['lengths']
PAIRS=list(itertools.combinations(range(9),2))
PREFIX=dict(zip(PAIRS,PROTO['framing']['pair_prefixes']))
TREES=PROTO['robustness']['tree_removals']
START=dt.datetime.fromisoformat(PROTO['start_utc'])

def write(path,x):
    path.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def clock(stage,**extra):
    now=dt.datetime.now(dt.timezone.utc)
    base=json.loads((OUT/'CLOCK_BASE.json').read_text())
    setup=(dt.datetime.fromisoformat(base['utc'])-START).total_seconds()
    elapsed=max((now-START).total_seconds(),setup+(time.monotonic_ns()-base['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now.isoformat(),elapsed_s=elapsed,remaining_s=10800-elapsed,**extra)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    if elapsed>=10800:raise RuntimeError('hard time cap reached')
    print(json.dumps(row),flush=True)
    return row

def mismatch(a,b):
    return next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def score(messages,w=32):
    rows=[]; hist=[]
    for i,j in PAIRS:
        a,b=messages[i],messages[j];n=min(len(a),len(b));d=mismatch(a,b)
        if d<n:
            end=min(n,d+25); matches=[p-d for p in range(d,end) if a[p]==b[p]]
            hist.append(dict(i=i,j=j,divergence=d,start=d,end=end,count=len(matches),distances=matches))
        if 0<d<n:
            end=min(n,d+w+1); hits=[p-d for p in range(d+1,end) if a[p]==b[p]]
            rows.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(hits),distances=hits))
    return dict(S2=sum(r['count'] for r in rows) if rows else None,
                opportunities=sum(r['end']-r['start'] for r in rows),rows=rows,
                historical25=sum(r['count'] for r in hist),opportunities25=sum(r['end']-r['start'] for r in hist),historical_rows=hist,
                drop_E1W1=sum(r['count'] for r in rows if (r['i'],r['j'])!=(0,1)))

def variants(messages,top_pairs):
    primary=score(messages);rows=primary['rows'];out={}
    for name,removed in TREES.items():
        rr=[r for r in rows if r['i'] not in removed and r['j'] not in removed]
        out[name]={'value':sum(r['count'] for r in rr),'opportunities':sum(r['end']-r['start'] for r in rr)}
    for i,j in list(top_pairs)+[(0,1)]:
        rr=[r for r in rows if (r['i'],r['j'])!=(i,j)]
        out[f'drop_pair_{i}_{j}']={'value':sum(r['count'] for r in rr),'opportunities':sum(r['end']-r['start'] for r in rr)}
    for w in (16,48):
        s=score(messages,w);out[f'window_{w}']={'value':s['S2'],'opportunities':s['opportunities']}
    return out

def verify_protocol():
    expected=(OUT/'PROTOCOL.sha256').read_text().split()[0]
    assert sha(OUT/'PROTOCOL.json')==expected

def recount():
    verify_protocol();clock('1 before sole Eye read')
    cache=GEN/'sole_eye_read.json'
    if cache.exists() or (OUT/'EYE_RECOUNT.json').exists():raise RuntimeError('Eye raw read already used; no reread')
    raw=(ROOT/'data/derived/messages.json').read_bytes() # sole raw read
    obj=json.loads(raw);write(cache,obj)
    print('cached sole read schema',type(obj).__name__,list(obj)[:12] if isinstance(obj,dict) else 'list',flush=True)
    return recount_cached(obj)

def recount_cached(obj=None):
    # Parsing repairs may use this saved sole read; no raw input is reopened.
    if obj is None:obj=json.loads((GEN/'sole_eye_read.json').read_text())
    if isinstance(obj,dict) and 'messages' in obj:obj=obj['messages']
    if isinstance(obj,dict):entries=[obj[name] for name in NAMES]
    else:
        byname={x.get('id',x.get('name','')):x for x in obj if isinstance(x,dict)}
        entries=[byname[name] for name in NAMES] if all(name in byname for name in NAMES) else obj
    bodies=[]
    for ent in entries:
        if isinstance(ent,dict):
            for key in ['trigrams','raw_trigrams','groups','data','message']:
                if key in ent:ent=ent[key];break
            else:raise ValueError('unrecognized trigram entry keys: '+str(list(ent)))
        if isinstance(ent,str):ent=ent.split() if re.search(r'\s',ent.strip()) else [ent[k:k+3] for k in range(0,len(ent),3)]
        assert isinstance(ent,list)
        if ent and isinstance(ent[0],dict):ent=[''.join(map(str,x['digits'])) for x in ent]
        if ent and isinstance(ent[0],list):ent=[''.join(map(str,x)) for x in ent]
        assert all(isinstance(x,str) and re.fullmatch('[0-4]{3}',x) for x in ent), 'need original trigrams'
        bodies.append([int(x,5) for x in ent][1:])
    assert len(bodies)==9 and list(map(len,bodies))==LENGTHS
    write(GEN/'eye_bodies.json',bodies)
    s=score(bodies);top=[(r['i'],r['j']) for r in sorted(s['rows'],key=lambda r:(-r['count'],r['i'],r['j']))[:3]]
    v=variants(bodies,top)
    prior=json.loads((ROOT/'results/s2_full_rejection_20261029/EYE_S2.json').read_text())['values']
    differences=[]
    for k in ['S2','drop_E1W1','historical25','opportunities25']:
        if s[k]!=prior[k]:differences.append({'field':k,'ours':s[k],'prior':prior[k]})
    for a,b in zip(s['rows'],prior['rows']):
        if a!=b:differences.append({'ours':a,'prior':b})
    # Historical schema is compared only when it supplies equivalent fields.
    for key in prior:
        if '25' in key and isinstance(prior[key],list):
            old=prior[key]
            for a,b in zip(s['historical_rows'],old):
                for field in a.keys() & b.keys():
                    if a[field]!=b[field]:differences.append({'historical_row':[a['i'],a['j']],'field':field,'ours':a[field],'prior':b[field]})
    ok=(s['historical25'],s['opportunities25'],s['S2'],s['opportunities'],s['drop_E1W1'])==(56,900,66,1152,48) and not differences and len(s['rows'])==len(prior['rows'])==36
    ok=ok and v['drop_pair_0_1']['opportunities']==1120
    result={'raw_reads':1,'values':s,'top_three_pairs':top,'frozen_variants':v,'step90_differences':differences,'all_36_rows_exact':not differences,'pass':ok}
    write(OUT/'EYE_RECOUNT.json',result)
    clock('1 checkpoint',pass_recount=ok,totals=[s['historical25'],s['S2'],s['drop_E1W1']])
    if not ok:raise RuntimeError('recount mismatch: all later research STOP')
    return result

def corpus():
    data=[];pins=[]
    for book in PROTO['sources']['books']:
        p=ROOT/book['path'];actual=sha(p)
        assert actual==book['sha256'],(str(p),'source pin mismatch')
        text=p.read_text(encoding='utf-8-sig')
        start=re.search(r'^\*\*\* START OF .*?\*\*\*.*?$',text,re.M)
        end=list(re.finditer(r'^\*\*\* END OF .*?\*\*\*.*?$',text,re.M))
        if start:text=text[start.end():]
        end=list(re.finditer(r'^\*\*\* END OF .*?\*\*\*.*?$',text,re.M))
        if end:text=text[:end[-1].start()]
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if book['language']=='fi' else '')+' '
        text=' '.join(re.sub('[^'+alphabet+']',' ',text.upper()).split())
        values=[alphabet.index(c) for c in text]
        data.append((book,alphabet,values))
        pins.append(dict(path=book['path'],sha256=actual,normalized_characters=len(values),alphabet=alphabet))
    write(OUT/'SOURCE_PINS.json',pins)
    return data

def groups_at(t):
    groups=[]
    for i in range(9):
        for g in groups:
            if PREFIX[tuple(sorted((g[0],i)))]>t:g.append(i);break
        else:groups.append([i])
    return groups

def source(trial,arm,k,books):
    lang='en' if k%2==0 else 'fi';pool=[b for b in books if b[0]['language']==lang];book,alphabet,text=pool[(k//2)%len(pool)]
    rng=random.Random(trial*1009+1);offset=rng.randrange(len(text)-max(LENGTHS)+1)
    base=text[offset:offset+max(LENGTHS)];a=len(alphabet)
    bodies=[base[:n] for n in LENGTHS]
    if arm=='B':
        for m in bodies:
            for t,x in enumerate(m):
                if rng.random()<.12:
                    z=rng.randrange(a-1);m[t]=z+(z>=x)
    parents=[list(range(9))];forks=[]
    for t in range(max(PREFIX.values())+1):
        children=groups_at(t)
        for parent in parents:
            cc=[g for g in children if g[0] in parent]
            if len(cc)>1:
                forks.append(t);used=set()
                for g in cc:
                    x=base[t]
                    if x in used:x=rng.choice([v for v in range(a) if v not in used])
                    used.add(x)
                    for i in g:bodies[i][t]=x
            elif len(parent)>1:
                for i in parent:bodies[i][t]=base[t]
        parents=children
    assert [mismatch(bodies[i],bodies[j]) for i,j in PAIRS]==list(PREFIX.values())
    if arm=='E':
        assert all(len({m[t] for m in bodies if t<len(m)})==1 for t in range(max(LENGTHS)) if t not in forks)
    return bodies,dict(book=book['book'],language=lang,offset=offset,alphabet=alphabet,fork_coordinates=sorted(set(forks)))

def permutation(rng,n):
    x=list(range(n));rng.shuffle(x);return x

def make_key(trial,law,a,n=83):
    rng=random.Random(trial*1009+{'V1':101,'V2':202,'P':303}[law])
    order=permutation(rng,n);S=[0]*n
    for x,y in zip(order,order[1:]+order[:1]):S[x]=y
    if law=='P':
        # Uniform circular independent set: a positive gap plus a uniform weak composition.
        extra=n-2*a
        bars=sorted(rng.sample(range(extra+a-1),a-1)) if a>1 else []
        cuts=[-1]+bars+[extra+a-1]
        gaps=[cuts[i+1]-cuts[i]-1 for i in range(a)]
        pos=rng.randrange(n);sites=[]
        for gap in gaps:sites.append(order[pos%n]);pos+=2+gap
        rng.shuffle(sites);R=sites
        assert not(set(R)&{S[x] for x in R})
    else:R=rng.sample(range(1,n),a)
    initial=permutation(rng,n);T=[];U=[];attempts=[]
    invS=[0]*n
    for x,y in enumerate(S):invS[y]=x
    for b in range(a):
        if law=='P':
            for tries in range(1,10001):
                t=list(range(n))
                for _ in range(16):
                    i=rng.randrange(n);j=rng.randrange(n-1);j+=j>=i
                    t[i],t[j]=t[j],t[i]
                u=[S[x] for x in t]
                if R[b] not in {u[r] for r in R}:break
            else:raise RuntimeError('letter rejection cap')
        else:
            rest=[x for x in range(n) if x!=R[b]];rng.shuffle(rest);u=[R[b]]+rest
            t=[invS[x] for x in u];tries=1
        assert R[b] not in {u[r] for r in R}
        T.append(t);U.append(u);attempts.append(tries)
    return dict(n=n,read=R,initial=initial,S=S,T=T,U=U,attempts=attempts)

def encode(plain,key,law,transcript=False):
    D=np.array(key['initial'],dtype=np.int16);R=key['read'];S=np.array(key['S']);T=np.array(key['T']);U=np.array(key['U']);out=[];states=[]
    for b in plain:
        if transcript:states.append(D.tolist())
        out.append(int(D[R[b]]))
        D=T[b,D[S]] if law=='V2' else D[U[b]]
    return (out,states) if transcript else out

def decode(cipher,key,law):
    # Independent representation: position[label] updated by inverse permutations.
    n=key['n'];position=[0]*n
    for site,label in enumerate(key['initial']):position[label]=site
    R=key['read'];bank={r:b for b,r in enumerate(R)}
    S=key['S'];invS=[0]*n
    for site,v in enumerate(S):invS[v]=site
    inverses=[]
    for u in key['U']:
        inv=[0]*n
        for site,v in enumerate(u):inv[v]=site
        inverses.append(inv)
    out=[]
    for y in cipher:
        b=bank[position[y]];out.append(b)
        if law=='V2':
            new=[0]*n
            for label in range(n):new[key['T'][b][label]]=invS[position[label]]
            position=new
        else:position=[inverses[b][p] for p in position]
    return out

def alt_score(cipher,w):
    # A second vector expression, avoiding the primary row/count loop.
    mat=np.full((9,max(map(len,cipher))),-999,dtype=np.int16)
    for i,m in enumerate(cipher):mat[i,:len(m)]=m
    total=op=0
    for i,j in PAIRS:
        n=min(len(cipher[i]),len(cipher[j]));different=np.flatnonzero(mat[i,:n]!=mat[j,:n])
        if len(different) and different[0]>0:
            start=int(different[0])+1;stop=min(n,start+w)
            total+=int(np.count_nonzero(mat[i,start:stop]==mat[j,start:stop]));op+=stop-start
    return total,op

def controls(books):
    clock('2 before controls')
    # Explicit two-letter 5-card witness, all constraints checked without RNG.
    S=[1,2,3,4,0];T=[[0,2,1,3,4],[2,1,0,3,4]]
    key=dict(n=5,initial=list(range(5)),read=[1,3],S=S,T=T,U=[[S[x] for x in t] for t in T])
    assert all(key['read'][b] not in {key['U'][b][r] for r in key['read']} for b in range(2))
    assert [key['U'][b][0] for b in range(2)]==key['read']
    left=encode([0,0],key,'V2');right=encode([0,0],key,'V1');assert left==[1,1] and right==[1,3]
    small=[]
    for k in range(16):
        law=['V1','V2','P'][k%3];key=make_key(91900000+k,law,2,n=7)
        plain=[(t*t+k*t+k)%2 for t in range(8+k%5)]
        c,states=encode(plain,key,law,True);assert decode(c,key,law)==plain
        small.append(dict(law=law,key=key,plaintext=plain,ciphertext=c,preoutput_decks=states,doubles=sum(x==y for x,y in zip(c,c[1:]))))
    write(OUT/'HAND_PACKETS.json',small)
    full=[]
    for k in range(16):
        plain,meta=source(91900100+k,'B' if k%2 else 'E',k,books)
        for law in ['V1','V2','P']:
            key=make_key(91900100+k,law,len(meta['alphabet']));cipher=[encode(m,key,law) for m in plain]
            assert [decode(m,key,law) for m in cipher]==plain
            assert [mismatch(cipher[i],cipher[j]) for i,j in PAIRS]==list(PREFIX.values())
            doubles=sum(x==y for m in cipher for x,y in zip(m,m[1:]))
            if law!='V2':assert doubles==0
            for w in [16,32,48]:assert alt_score(cipher,w)==(score(cipher,w)['S2'],score(cipher,w)['opportunities'])
            full.append(dict(trial=91900100+k,law=law,doubles=doubles,geometry=True,roundtrip=True))
    result=dict(small_packets=16,full_size_controls=full,V2_counterexample={'key':{'n':5,'initial':list(range(5)),'S':S,'T':T,'read':[1,3]},'plaintext':[0,0],'V2':left,'V1':right,'right_reader_constraints':True},small_doubles={law:sum(p['doubles'] for p in small if p['law']==law) for law in ['V1','V2','P']})
    write(OUT/'CONTROLS.json',result);clock('2 controls checkpoint',small=16,full=48)

def packet(trial,arm,k,law,books,top):
    plain,meta=source(trial,arm,k,books);key=make_key(trial,law,len(meta['alphabet']));cipher=[encode(m,key,law) for m in plain]
    assert [decode(m,key,law) for m in cipher]==plain
    assert [mismatch(cipher[i],cipher[j]) for i,j in PAIRS]==list(PREFIX.values())
    doubles=sum(x==y for m in cipher for x,y in zip(m,m[1:]))
    if law!='V2':assert doubles==0
    s=score(cipher)
    assert alt_score(cipher,32)==(s['S2'],s['opportunities'])
    return dict(trial=trial,arm=arm,k=k,law=law,source=meta,plaintext=plain,key=key,ciphertext=cipher,score=s,variants=variants(cipher,top) if law=='V1' else {},doubles=doubles)

def scalar(p):
    return {k:p[k] for k in ['trial','arm','k','law','source','score','variants','doubles']}|{'key_sha256':hashlib.sha256(json.dumps(p['key'],sort_keys=True).encode()).hexdigest(),'source_sha256':hashlib.sha256(json.dumps(p['plaintext']).encode()).hexdigest()}

def quantile(values,q):
    s=sorted(float('inf') if v is None else v for v in values);v=s[max(0,math.ceil(q*len(s))-1)]
    return None if math.isinf(v) else v

def describe(values):
    return dict(n=len(values),median=quantile(values,.5),upper95=quantile(values,.95),maximum=quantile(values,1),ge66=sum(v is None or v>=66 for v in values),p=(1+sum(v is None or v>=66 for v in values))/(len(values)+1))

def synth(stage):
    verify_protocol();eye=json.loads((OUT/'EYE_RECOUNT.json').read_text());assert eye['pass'];top=eye['top_three_pairs'];books=corpus()
    if stage=='pilot':controls(books)
    else:assert json.loads((OUT/'GATE.json').read_text())['binding_pass']
    clock('2 before pilot' if stage=='pilot' else '3 before references')
    scalars=[]
    for arm in ['B','E']:
        for law in ['V1','V2','P'] if stage=='pilot' else ['V1','V2']:
            clock(f'{stage} before {law} {arm}')
            lo,hi=(0,64) if stage=='pilot' else (64,400)
            path=GEN/f'{stage}_{law}_{arm}.jsonl'
            if path.exists():raise RuntimeError('refuse packet overwrite')
            with path.open('w') as f:
                for k in range(lo,hi):
                    trial=PROTO['namespace'][arm]+k;p=packet(trial,arm,k,law,books,top)
                    f.write(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n');scalars.append(scalar(p))
            clock(f'{stage} {law} {arm} checkpoint',packets=hi-lo)
    write(GEN/('pilot_scalars.json' if stage=='pilot' else 'reference_new_scalars.json'),scalars)
    if stage=='pilot':
        cells={}
        for arm in ['B','E']:
            for law in ['V1','V2','P']:
                ps=[p for p in scalars if p['arm']==arm and p['law']==law]
                cells[f'{law}_{arm}']=describe([p['score']['S2'] for p in ps])|{'doubles':sum(p['doubles'] for p in ps),'packets_with_doubles':sum(p['doubles']>0 for p in ps)}
        th=cells['V1_E']['upper95'];hits=sum(p['score']['S2']>th for p in scalars if p['law']=='P' and p['arm']=='E')
        passed=all(cells[f'V1_{a}']['upper95']<=40 for a in ['B','E']) and hits>=52
        write(OUT/'GATE.json',dict(cells=cells,P_E_above_V1_E_upper95=hits,P_E_denominator=64,binding_pass=passed,V2_descriptive_gate=all(cells[f'V2_{a}']['upper95']<=40 for a in ['B','E']),V2_no_double_valid=all(cells[f'V2_{a}']['doubles']==0 for a in ['B','E'])))
        clock('2 checkpoint',binding_pass=passed)
    else:
        pilot=json.loads((GEN/'pilot_scalars.json').read_text());allrows=[p for p in pilot if p['law']!='P']+scalars
        write(OUT/'REFERENCES.json',{'cells':{f'{law}_{a}':[{'trial':p['trial'],'S2':p['score']['S2'],'doubles':p['doubles']} for p in allrows if p['law']==law and p['arm']==a] for law in ['V1','V2'] for a in ['B','E']}})
        write(GEN/'all_reference_scalars.json',allrows)
        ranks={f'{law}_{a}':describe([p['score']['S2'] for p in allrows if p['law']==law and p['arm']==a]) for law in ['V1','V2'] for a in ['B','E']}
        write(OUT/'RANKS.json',dict(cells=ranks,primary=all(ranks[f'V1_{a}']['p']<.05 for a in ['B','E']),V2_numerical_secondary=all(ranks[f'V2_{a}']['p']<.05 for a in ['B','E']),V2_no_double_valid=all(p['doubles']==0 for p in allrows if p['law']=='V2')))
        clock('3 checkpoint',reference_packets=len(allrows),cells=ranks)

def analysis():
    from scipy.stats import beta,binom,ks_2samp
    clock('3 before step90 scalar comparison')
    rows=json.loads((GEN/'all_reference_scalars.json').read_text());ranks=json.loads((OUT/'RANKS.json').read_text())
    manifest=json.loads((ROOT/'results/s2_full_rejection_20261029/GENERATED_MANIFEST.json').read_text())['files']
    oldsummary=json.loads((ROOT/'results/s2_full_rejection_20261029/REFERENCES.json').read_text())['cells']
    comparison={};pins=[]
    for arm in ['B','E']:
        old=[]
        for part in ['first64','rest336']:
            relative=f'results/s2_full_rejection_20261029/generated/reference_full_{part}_{arm}_packets.jsonl'
            entry=next(f for f in manifest if f['path']==relative);path=ROOT/relative
            assert sha(path)==entry['sha256'];pins.append(entry)
            with path.open() as f:old.extend(json.loads(line)['values']['S2'] for line in f)
        assert len(old)==400
        summary=describe(old);expected=oldsummary[f'{arm}_full']['primary']
        assert summary['median']==expected['quantiles']['0.5'] and summary['upper95']==expected['quantiles']['0.95'] and summary['maximum']==expected['maximum']
        current=[p['score']['S2'] for p in rows if p['law']=='V1' and p['arm']==arm]
        ks=ks_2samp(current,old,alternative='two-sided',method='exact')
        comparison[arm]=dict(step90=summary,median_difference=quantile(current,.5)-summary['median'],KS_D=float(ks.statistic),KS_p=float(ks.pvalue),clear_mismatch=bool(ks.pvalue<.005))
    ranks['step90_comparison']=comparison;ranks['step90_scalar_file_pins']=pins
    ranks['clear_step90_mismatch']=any(c['clear_mismatch'] for c in comparison.values())
    write(OUT/'RANKS.json',ranks)
    clock('3 step90 comparison checkpoint',comparison=comparison)
    clock('4 before analytic')
    write(OUT/'ANALYTIC_NUMBERS.json',dict(binomial_tail=float(binom.sf(65,1152,1/83)),chance_mean=1152/83,arbitrary_dependence_markov=1152/(83*66),unconditional_without_marginal_theorem=1,per_arm={a:{'mean':float(np.mean([p['score']['S2'] for p in rows if p['law']=='V1' and p['arm']==a])),'tail_count':ranks['cells'][f'V1_{a}']['ge66'],'CP95_tail_upper':float(beta.ppf(.95,ranks['cells'][f'V1_{a}']['ge66']+1,400-ranks['cells'][f'V1_{a}']['ge66']))} for a in ['B','E']}))
    clock('4 checkpoint')
    clock('5 before robustness')
    eye=json.loads((OUT/'EYE_RECOUNT.json').read_text());rr=[]
    for name,v in eye['frozen_variants'].items():
        per={}
        for a in ['B','E']:
            vs=[p['variants'][name]['value'] for p in rows if p['law']=='V1' and p['arm']==a]
            hits=sum(x is None or x>=v['value'] for x in vs)
            per[a]=dict(n=len(vs),ge=hits,p=(1+hits)/(len(vs)+1),median=quantile(vs,.5),upper95=quantile(vs,.95),maximum=quantile(vs,1))
        rr.append(dict(variant=name,eye=v,arms=per,passes_both=all(x['p']<.05 for x in per.values())))
    write(OUT/'ROBUSTNESS.json',dict(rows=rr,fragile=any(not r['passes_both'] for r in rr),top_pairs=eye['top_three_pairs']))
    clock('5 checkpoint',fragile=any(not r['passes_both'] for r in rr))

def validate():
    import platform
    import scipy
    verify_protocol();clock('validation before packet audit and seed replay')
    pilot=json.loads((GEN/'pilot_scalars.json').read_text())
    refs=json.loads((GEN/'all_reference_scalars.json').read_text())
    packets=refs+[p for p in pilot if p['law']=='P']
    cells={};key_hashes=[];source_pairing={};characters=0
    for law in ['V1','V2','P']:
        for arm in ['B','E']:
            ps=[p for p in packets if p['law']==law and p['arm']==arm]
            languages={lang:sum(p['source']['language']==lang for p in ps) for lang in ['en','fi']}
            books=sorted({p['source']['book'] for p in ps})
            assert languages['en']==languages['fi'] and len(books)==9
            assert len({p['trial'] for p in ps})==len(ps)
            keys=[p['key_sha256'] for p in ps];assert len(set(keys))==len(ps);key_hashes+=keys
            doubles=sum(p['doubles'] for p in ps)
            if law!='V2':assert doubles==0
            assert all(len(p['score']['rows'])==36 and p['score']['opportunities']==1152 for p in ps)
            cells[f'{law}_{arm}']=dict(n=len(ps),languages=languages,books=books,unique_keys=len(set(keys)),adjacent_doubles=doubles,packets_with_doubles=sum(p['doubles']>0 for p in ps),all_roundtrip=True,all_exact_36_pair_geometry=True)
            characters+=len(ps)*sum(LENGTHS)
            for p in ps:source_pairing.setdefault((p['arm'],p['trial']),set()).add(p['source_sha256'])
    assert all(len(v)==1 for v in source_pairing.values())
    assert len(set(key_hashes))==len(key_hashes)
    books=corpus();eye=json.loads((OUT/'EYE_RECOUNT.json').read_text());replays=[]
    for arm,law in [('B','V1'),('E','V2')]:
        original=GEN/f'pilot_{law}_{arm}.jsonl';target=GEN/f'replay_pilot_{law}_{arm}.jsonl'
        with target.open('w') as f:
            for k in range(64):
                p=packet(PROTO['namespace'][arm]+k,arm,k,law,books,eye['top_three_pairs'])
                f.write(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n')
        assert sha(original)==sha(target)
        replays.append(dict(path=str(original.relative_to(ROOT)),replay=str(target.relative_to(ROOT)),bytes=original.stat().st_size,sha256=sha(original),exact=True))
    saved_eye_path=GEN/'eye_bodies.json'
    eye_audit='saved sole-read Eye at16/32/48' if saved_eye_path.exists() else 'Eye vector replay skipped: saved sole-read bodies unavailable;no raw reread'
    if saved_eye_path.exists():
        saved_eye=json.loads(saved_eye_path.read_text())
        assert all(alt_score(saved_eye,w)==(score(saved_eye,w)['S2'],score(saved_eye,w)['opportunities']) for w in [16,32,48])
    with (OUT/'PILOT_VALUES.tsv').open('w') as f:
        f.write('law\tarm\ttrial\tlanguage\tbook\tS2\tdoubles\n')
        for p in pilot:f.write('\t'.join(map(str,[p['law'],p['arm'],p['trial'],p['source']['language'],p['source']['book'],p['score']['S2'],p['doubles']]))+'\n')
    # Double-check every frozen robustness rank from compact trial records with integer counts.
    robust=json.loads((OUT/'ROBUSTNESS.json').read_text())
    for row in robust['rows']:
        for arm in ['B','E']:
            hits=sum(p['variants'][row['variant']]['value']>=row['eye']['value'] for p in refs if p['law']=='V1' and p['arm']==arm)
            assert hits==row['arms'][arm]['ge'] and (hits+1)/401==row['arms'][arm]['p']
    result=dict(packets=len(packets),characters=characters,cells=cells,source_pairing=True,unique_keys_across_all_cells=True,all_source_pins_exact=True,
                small_hand_packets=16,full_size_control_packets=48,independent_numpy_score_audits='every production packet at32;48 full controls at16/32/48;'+eye_audit,
                raw_eye_reads=1,all_36_eye_rows_exact=True,seed_replays=replays,all_robustness_ranks_recounted=True,
                V2_specification_block='Universal doubles-free constraint incompatible with literal left law and fixed full random keys;counterexample frozen before scores. All V2 outputs retained; numerical secondary invalid for doubles-free model.',
                parser_fix='After sole raw read, parsed cached trigram objects through digits field;before any score. No raw reread or definition change.',
                dependencies=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__),workers=1,helper_processes=0,protocol_unchanged=True)
    write(OUT/'VALIDATION.json',result)
    clock('validation checkpoint',packets=len(packets),characters=characters,byte_replays=2)

def manifest():
    files=[]
    for path in sorted(GEN.rglob('*')):
        if path.is_file():files.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path)))
    write(OUT/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),scope='Only task-owned ignored generated tree;includes sole-read cached Eye and synthetic supplied keys,never private fixture or historical plaintext answers.'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['eye','eye-cached','pilot','reference','analysis','validate','manifest'])
    parser.add_argument('--replay-dir',type=Path,help='Synthetic replay only; repository-local generated directory, original seeds, new bounded clock')
    args=parser.parse_args()
    if args.replay_dir:
        if args.stage in ['eye','eye-cached']:raise RuntimeError('replay mode never reads raw Eye input')
        original=OUT;target=args.replay_dir.resolve()
        assert target.is_relative_to(original/'generated') and target!=original/'generated'
        target.mkdir(parents=True,exist_ok=True)
        for name in ['PROTOCOL.json','PROTOCOL.sha256','EYE_RECOUNT.json']:
            if not (target/name).exists():(target/name).write_bytes((original/name).read_bytes())
        OUT=target;GEN=OUT/'generated'
        GEN.mkdir(parents=True,exist_ok=True)
        if (original/'generated/eye_bodies.json').exists() and not (GEN/'eye_bodies.json').exists():
            (GEN/'eye_bodies.json').write_bytes((original/'generated/eye_bodies.json').read_bytes())
        if not (OUT/'CLOCK_BASE.json').exists():
            now=dt.datetime.now(dt.timezone.utc)
            write(OUT/'CLOCK_BASE.json',dict(utc=now.isoformat(),start_utc=now.isoformat(),monotonic_ns=time.monotonic_ns(),synthetic_replay_only=True))
        START=dt.datetime.fromisoformat(json.loads((OUT/'CLOCK_BASE.json').read_text())['start_utc'])
    GEN.mkdir(parents=True,exist_ok=True)
    if args.stage=='eye':recount()
    elif args.stage=='eye-cached':recount_cached()
    elif args.stage in ['pilot','reference']:synth(args.stage)
    elif args.stage=='analysis':analysis()
    elif args.stage=='validate':validate()
    else:manifest()
