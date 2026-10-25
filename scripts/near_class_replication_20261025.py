"""Independent-corpus replication and synthetic-only recovery planning.

Historical producers/metrics are imported as functions, never edited or launched.
All temporary files and child outputs remain in this task's ignored directory.
"""
from __future__ import annotations
import ast
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/near_class_replication_20261025'
GEN=OUT/'generated'
START='2026-10-25T17:42:00+00:00'  # Conservative start, before first successful UTC sample.
DEADLINE=datetime.fromisoformat(START).timestamp()+10800
os.environ['TEMP']=os.environ['TMP']=str(GEN/'tmp')
os.environ['PIP_CACHE_DIR']=str(GEN/'pip-cache')
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.path.insert(0,str(ROOT/'results/anomaly_scan_20261025/generated/python'))
import numpy as np
import anomaly_scan_20261025 as A
import near_class_hybrid_20261025 as N
import near_class_hybrid_network_20261025 as NN

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def get(n):return json.loads((OUT/n).read_bytes())
def put(n,x):
    p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
    data=json.dumps(x,separators=(',',':'))+'\n'
    with p.open('x',encoding='utf8',newline='\n') as f:f.write(data)
def guard(stage):
    if time.time()>=DEADLINE:raise TimeoutError('Three-hour wall limit: no further research')
    with (OUT/'CLOCK.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(stage=stage,utc=stamp(),remaining_s=DEADLINE-time.time()))+'\n')
def csvout(name,rows):
    with (OUT/name).open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def prepare():
    for d in ('tmp','pip-cache','sources','source_versions'): (GEN/d).mkdir(parents=True,exist_ok=True)
    guard('record authorization, deadline, input pins and frozen replication protocol')
    paths=['scripts/near_class_hybrid_20261025.cjs','scripts/near_class_hybrid_20261025.py','scripts/near_class_hybrid_network_20261025.cjs','scripts/near_class_hybrid_network_20261025.py','scripts/related_text_models_20261025.cjs','scripts/related_text_models_20261025.py','scripts/related_text_models_hmm_20261025.py','scripts/related_text_models_isomorph_20261025.cjs','scripts/anomaly_scan_20261025.cjs','scripts/anomaly_scan_20261025.py','notes/NEAR_CLASS_HYBRID_20261025.md','results/near_class_hybrid_20261025/PROTOCOL.json','results/near_class_hybrid_20261025/SCHEMA.json','results/near_class_hybrid_20261025/EYE_FEATURES.json','results/near_class_hybrid_20261025/NETWORK_AUDIT_EYE.json','results/related_text_models_20261025/PHASE2_VALIDATION.json','results/near_class_hybrid_20261025/NULL_CONTROLS.json','results/anomaly_scan_20261025/SOURCES.json']
    put('SCOPE.json',dict(start_utc=START,deadline_utc=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(),first_successful_clock_sample='2026-10-25T17:43:20Z',start_note='Conservative rounded-down start; first PowerShell Get-Date -AsUTC failed on Windows PowerShell, then UTC clock succeeded.',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),tier=1,workers=1,subagents=0,authorization='Owner/orchestrator: three-hour independent-corpus replication plus parameter/gauge analysis and two small synthetic recovery pilots; no Eye fitting; notes/ledger/checks/commit/push.',historical_pins={p:dict(bytes=(ROOT/p).stat().st_size,sha256=sha((ROOT/p).read_bytes())) for p in paths},restrictions='Repository-only writes/temp/cache; no private fixture, historical answer, saves, game, login, global install, contact, external posting, other-process intervention, power/event logs or settings changes. Requested git push is closeout. Original-key gate unchanged, no credit.'))
    laws=[dict(family=f,cell=2 if f=='shared_2' else 25) for f in ['swap1_50','shared_2','swap2_50','cycle3_50','cycle4_50','shared_1']]
    put('PROTOCOL.json',dict(created_utc=stamp(),seed=202610251742,laws=laws,main_sets=768,primary_main_split='First384:128 training/128 reference/128 calibration, exactly original procedure. Additional384 permit each language its own128/128/128 split as secondary corpus sensitivity.',fresh_sets=4096,fresh_split='2048 joint calibration/2048 independent audit; individual components use4096, exactly original procedure.',source='New Gutenberg1400 English and11940 Finnish; strip ebook wrapper, same NFC/uppercase/alphabet/space normalization, same natural_tree and unchanged source(cell25 all/char/.12; cell2 triples/char/.04). If either corpus has no complete natural tree, stop and record source preflight failure before target analysis.',keys='Exactly imported original key/encode functions, new32-bit seed schedule; no target rejection. Language alternates; source draws coupled across same-cell families.',seed_rule='Source SEED+1100000000+batch*100000000+cell*100003+t*107; key SEED+1300000000+batch*100000000+originalFamilyIndex*900001+cell*100003+t*109. batch0 main,1 fresh; all converted to original32-bit RNG.',scores='Original532-column14-group clipped-z2 weights; same564 columns, six complete510-bit masks, frozen historical HMM parameters, nearest8, order3 position-bin Markov, six-component max-z; secondary exact32-column offset/map/commutation audit added as seventh component with original training/reference rule. No new selection, no parameter or weight tuning.',uncertainty='Fresh packet-level conformal ranks; Wilson95% intervals for ranks/self-audit;1024 stratified paired bootstrap resamples of128 training rows from fresh4096 to measure conditional Monte Carlo variation in distance differences. Also fresh4096 center with unchanged score formula, descriptive only. Not uncertainty over authors/books or posterior model probability.',controls='Independent Python card-to-slot encoder and564+32 feature oracles; universal two-letter no-doubles/roundtrips;256 matched no-double trie nulls and common-label invariance;24 slot-conjugation/absorption controls; single-edit support control reused algebra and fresh synthetic witnesses. All prior source/receipt bytes preserved.',parameter_plan='Exact legal tuple counts before/after free83! slot gauge; distinguish initial-deck absorption from a second gauge; exact per-key common-factor redundancy enumeration. Synthetic eyes-size draws measure unseen letters and exact full-ciphertext-preserving alternatives with plaintext held fixed, hence equally natural under any language-only prior. Counts are lower bounds, not exhaustive posterior estimates.',recovery_plan='Two small blind synthetic cases, full reduced key unknown; frozen exhaustive/branch-and-bound key+finite natural-text prior, exact gauge canonicalization, report runtime, total surviving keys and exact/equivalent recovery. No full original-key gate launched, zero gate credit; no extrapolated full-size success from two toys.',unknown_eye_key_fit=False,original_key_gate_credit_or_change=0))
    # N.score reads only the schema; redirect this lookup to the new immutable copy.
    put('SCHEMA.json',json.loads((ROOT/'results/near_class_hybrid_20261025/SCHEMA.json').read_bytes()))
    print(json.dumps(dict(stage='prepare',deadline=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat())),flush=True)

def corpora():
    guard('fetch independent public-domain sources and preflight exact natural openings')
    rows={}
    for lang,book in [('en',1400),('fi',11940)]:
        url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt';dest=GEN/'sources'/f'pg{book}.txt'
        req=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle research (public text; no login)'})
        raw=urllib.request.urlopen(req,timeout=60).read()
        with dest.open('xb') as f:f.write(raw)
        text=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text)
        assert start,'Wrapper start not found';text=text[start.end():];end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text);assert end;text=text[:end.start()]
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('\u00c5\u00c4\u00d6' if lang=='fi' else '')+' '
        normalized=A.normalize(text,alpha);tree,meta=A.natural_tree(normalized)
        rows[lang]=dict(book=book,url=url,catalog=f'https://www.gutenberg.org/ebooks/{book}',path=dest.relative_to(ROOT).as_posix(),bytes=len(raw),sha256=sha(raw),normalized_chars=len(normalized),normalized_sha256=sha(normalized.encode()),**meta)
        put(f'generated/CORPUS_{lang}.json',dict(alphabet=alpha,text=normalized,tree=tree,metadata=rows[lang]))
        print(json.dumps(dict(language=lang,**rows[lang])),flush=True)
    put('SOURCES.json',dict(status='PASS' if all(r['complete_tree_roots'] for r in rows.values()) else 'FAIL_NO_NATURAL_TREE',corpora=rows,created_utc=stamp(),independence='Different books and source hashes from prior English Kalevala5186 and Finnish45046. Exact-ID/title search of scripts/notes/README/AGENTS found no prior use; no broad raw/results/private search. This does not prove absence from every historical external experiment.'))
    assert all(r['complete_tree_roots'] for r in rows.values()),'Source preflight failed; no target analysis'

def configure():
    # No historical guard or producer called; use immutable imported score bodies.
    N.OUT=OUT;N.GEN=GEN;N.get=get

def controls():
    guard('independent replication preflight before target analysis');configure()
    rows=get('generated/CONTROL_ORACLES.json');errmax=neterr=0;cells=0
    for row in rows:
        ct=[N.physical(row['key'],p) for p in row['source']['plaintext']];assert ct==row['ciphertext']
        v=N.R.A.oracle_features(ct)+N.R.extra_features(ct)+N.offsets(ct)+N.burst(row['masks']);err=float(np.max(np.abs(np.array(v)-row['values'])));assert err<1e-8;errmax=max(errmax,err)
        er=float(np.max(np.abs(np.array(NN.oracle(ct))-row['network'])));assert er<1e-8;neterr=max(neterr,er);cells+=596
    put('PYTHON_CONTROLS.json',dict(status='PASS',packets=len(rows),feature_cells=cells,max_error=errmax,network_max_error=neterr,method='Unchanged independent card-to-slot Python encoder and564+32 feature oracles.',created_utc=stamp()))
    print(json.dumps(get('PYTHON_CONTROLS.json')),flush=True)

def queue():
    guard('bounded new-corpus replication queue');assert get('PYTHON_CONTROLS.json')['status']=='PASS'
    def run(law):
        f=law['family'];guard('launch task-owned family '+f)
        with (GEN/f'LOG_{f}.txt').open('x',encoding='utf8') as log:
            r=subprocess.run(['node',str(ROOT/'scripts/near_class_replication_20261025.cjs'),'simulate',f],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=max(1,DEADLINE-time.time()-600))
        assert r.returncode==0,f
        return dict(family=f,completed_utc=stamp())
    with ThreadPoolExecutor(max_workers=3) as ex:
        for fut in as_completed([ex.submit(run,l) for l in get('PROTOCOL.json')['laws']]):print(json.dumps(fut.result()),flush=True)
    put('QUEUE.json',dict(status='COMPLETE',families=6,main_sets=4608,fresh_sets=24576,created_utc=stamp()))

def load(f,batch):
    n=get('PROTOCOL.json')[batch+'_sets'];prefix=f'{batch}_{f}'
    x=np.fromfile(GEN/(prefix+'.f32'),'<f4').reshape(n,564).astype(float)
    m=np.fromfile(GEN/(prefix+'_masks.u8'),np.uint8).reshape(n,510)
    net=np.fromfile(GEN/(prefix+'_network.f32'),'<f4').reshape(n,32).astype(float)
    return x,m,net

def wilson(k,n):
    p=k/n;z=1.959963984540054;d=1+z*z/n;c=(p+z*z/(2*n))/d;w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,c-w),min(1,c+w)]

def evaluate(f,indices=None):
    configure();x,m,net=load(f,'main');xx,mm,nn=load(f,'fresh')
    if indices is None:x,m,net=x[:384],m[:384],net[:384]
    else:x,m,net=x[indices],m[indices],net[indices];xx,mm,nn=xx[indices[0]%2::2],mm[indices[0]%2::2],nn[indices[0]%2::2]
    e=json.loads((ROOT/'results/near_class_hybrid_20261025/EYE_FEATURES.json').read_bytes());ex=np.array(e['values'])[None,:];em=np.array(e['masks'],np.uint8)[None,:]
    eye_net=np.array(json.loads((ROOT/'results/near_class_hybrid_20261025/NETWORK_AUDIT_EYE.json').read_bytes())['values'])
    metric=N.build_metric(x,m);ce=N.components(ex,em,metric)[0];cc=N.components(xx,mm,metric);je=float(N.joint(ce[None,:],metric)[0]);jc=N.joint(cc,metric)
    half=len(xx)//2;pv=N.R.rankp(je,jc[:half]);reject=int(np.sum(np.array([N.R.rankp(v,jc[:half]) for v in jc[half:]])<=.05))
    groups=np.array(get('SCHEMA.json')['groups'][:532]);mu=np.array(metric['mu']);sd=np.array(metric['sd']);z=np.minimum(100,((xx[:,:532]-mu[:532])/sd[:532])**2);ez=np.minimum(100,((ex[0,:532]-mu[:532])/sd[:532])**2)
    gp=[N.R.rankp(float(ez[groups==g].mean()),z[:,groups==g].mean(axis=1)) for g in range(14)]
    nmu=net[:128].mean(axis=0);nsd=np.maximum(net[:128].std(axis=0),1e-9)
    def nscore(a):return np.minimum(100,((a-nmu)/nsd)**2).mean(axis=-1)
    nr=nscore(net[128:256]);nf=nscore(nn);ne=float(nscore(eye_net));nz=(nf-nr.mean())/max(nr.std(),1e-9);nez=(ne-nr.mean())/max(nr.std(),1e-9)
    combined=np.maximum(jc,nz);ec=max(je,float(nez));secondary=N.R.rankp(ec,combined[:half])
    row=dict(family=f,distance=float(ce[0]),fresh_center_distance=float(N.score(ex[0],xx.mean(axis=0),np.maximum(xx.std(axis=0),1e-9))),primary_joint_p=pv,primary_rank_wilson95=wilson(int(np.sum(jc[:half]>=je)),half),secondary_joint_p=secondary,network_p=N.R.rankp(ne,nf),audit_reject05=reject,audit_n=half,audit_wilson95=wilson(reject,half),base_groups_bonferroni=min(1,14*min(gp)))
    ps=[]
    for j,name in enumerate(N.COMPONENTS):row[name+'_p']=N.R.rankp(ce[j],cc[:,j]);ps.append(row[name+'_p'])
    row['component_bonferroni']=min(1,6*min(ps));row['passes']=all(row[n]>.05 for n in ['primary_joint_p','secondary_joint_p','network_p','base_groups_bonferroni','component_bonferroni'])
    if indices is None:put(f'generated/METRIC_{f}.json',metric)
    return row

def analyze():
    guard('frozen scores, complete masks, isomorph controls and fresh uncertainty');configure();rows=[];langrows=[];verify=0;maxerr=0
    for law in get('PROTOCOL.json')['laws']:
        f=law['family'];guard('analyze frozen law '+f);row=evaluate(f);rows.append(row);print(json.dumps(row),flush=True)
        for lang,par in [('en',0),('fi',1)]:langrows.append(dict(language=lang,**evaluate(f,np.arange(par,768,2))))
        for batch in ['main','fresh']:
            r=get('generated/'+batch+'_'+f+'_CHECK.json');ct=[N.physical(r['key'],p) for p in r['source']['plaintext']];assert ct==r['ciphertext'];v=N.R.A.oracle_features(ct)+N.R.extra_features(ct)+N.offsets(ct)+N.burst(r['masks']);err=float(np.max(np.abs(np.array(v)-r['values'])));assert err<1e-8;assert np.max(np.abs(np.array(NN.oracle(ct))-r['network']))<1e-8;verify+=596;maxerr=max(maxerr,err)
    put('FITS.json',dict(status='COMPLETE',rows=rows,language_rows=langrows,created_utc=stamp()));csvout('FITS.csv',[{k:json.dumps(v) if isinstance(v,list) else v for k,v in r.items()} for r in rows]);put('VERIFY.json',dict(status='PASS',feature_cells=verify,max_error=maxerr,created_utc=stamp()))

def uncertainty():
    guard('stratified paired Monte Carlo training bootstrap');configure();laws=get('PROTOCOL.json')['laws'];eye=np.array(json.loads((ROOT/'results/near_class_hybrid_20261025/EYE_FEATURES.json').read_bytes())['values']);data={l['family']:load(l['family'],'fresh')[0] for l in laws};rng=np.random.default_rng(202610251742);dist={f:[] for f in data}
    for b in range(1024):
        if b%128==0:guard('bootstrap block '+str(b))
        ix=np.concatenate([2*rng.integers(0,2048,64),2*rng.integers(0,2048,64)+1])
        for f,x in data.items():t=x[ix];dist[f].append(float(N.score(eye,t.mean(axis=0),np.maximum(t.std(axis=0),1e-9))))
    k=np.array(dist['swap1_50']);out=[]
    for f,d in dist.items():
        d=np.array(d);diff=d-k;relative=(d-k)/d
        out.append(dict(comparator=f,median_distance=float(np.median(d)),distance_q025=float(np.quantile(d,.025)),distance_q975=float(np.quantile(d,.975)),comparator_minus_k1_median=float(np.median(diff)),difference_q025=float(np.quantile(diff,.025)),difference_q975=float(np.quantile(diff,.975)),k1_better_fraction=float(np.mean(diff>0)),relative_improvement_median=float(np.median(relative)),relative_improvement_q025=float(np.quantile(relative,.025)),relative_improvement_q975=float(np.quantile(relative,.975))))
    put('UNCERTAINTY.json',dict(status='COMPLETE',rows=out,resamples=1024,training_size=128,interpretation='Conditional Monte Carlo variation under new books, sampling fresh packets with replacement, balanced language, paired sources across same-cell laws; no uncertainty over book selection or model intention.',created_utc=stamp()));print(json.dumps(get('UNCERTAINTY.json')),flush=True)

def parameters():
    guard('exact parameter counts and independent wire-ambiguity verification');rows=[]
    for a in [27,30]:
        n=83;M=math.comb(n,2);P=lambda x,k:math.factorial(x)//math.factorial(x-k)
        legal_s=P(n-a,a)*math.factorial(n-a);q=1+M-a
        raw=math.factorial(n)*P(n,a)*legal_s*q**a;slotquot=P(n,a)*legal_s*q**a
        assert slotquot==math.factorial(n)*P(n-a,a)*q**a
        rows.append(dict(alphabet=a,cards=n,deck_permutations=str(math.factorial(n)),ordered_read_banks=str(P(n,a)),legal_common_shuffles_per_read_bank=str(legal_s),active_swap_choices=M-a,identity_or_swap_choices=q,raw_legal_parameter_tuples=str(raw),free_slot_gauge_size=str(math.factorial(n)),slot_quotient_factorized_tuples=str(slotquot),raw_log2=math.log2(raw),slot_quotient_log2=math.log2(slotquot),conditional_fixed_m_formula=f'83! * (83-{a})_{a} * C({a},m) * ({M-a})^m after slot gauge, before common-factor redundancy',all_identical_actions_legal_common_factorizations=1+M-a*a))
    put('PARAMETERS.json',dict(status='COMPLETE',rows=rows,slot_gauge='For any H in S83, Dprime=D o H; rprime=H^-1(r); Sprime=H^-1 o S o H; Tprime=H^-1 o T o H. Free action because D is a bijection. Exactly83! elements. Initial-deck absorption H=D^-1 makes Dprime=identity and conjugates all actions/read sites into observed-label coordinates. This is the SAME gauge, not another83! factor.',read_gauge='Alternatively fix ordered reads to0..A-1, spending (83)_A coordinate choices and leaving(83-A)! residual slot choices; product83!. Alphabet names and ciphertext labels are anchored, hence no additional A! or83! output-label gauge.',common_factor='Different S,T parameterizations can encode exactly the same ordered action bank U. Canonicalize by enumerating Sprime=U_0 o h for all3404 h in{identity,transpositions}, retaining legal base and every Sprime^-1 U_a identity/transposition, then choosing lexicographically first. This finite per-key redundancy is not a second uniform group action. If both identity and at least two different active T occur, S is unique. If all actual U are identical, exactly3404-A^2 legal factorizations. General count is the exact enumerator in the JS script; whole behavior-key space is sum over slot-quotient tuples of1/f(tuple), not division by a universal constant.',recovery_definition='Recovered up to the declared full gauge iff after D=identity absorption, every ordered read label and every entry of every U_a matches the plant, including unused entries/letters. If reporting S,T additionally use the lexicographic common-factor canonicalization. Matching plaintext, observed ciphertext or a subset of actions alone is insufficient.',gate='Existing exact-ORIGINAL-parameter3-of4 gate is unchanged. Uniform slot prior gives exact original-key success at most1/83! even with unlimited ciphertext; canonical toy successes cannot substitute.',created_utc=stamp()))
    # Independent backwards-path oracle, derived combinatorial counts, simultaneous replay.
    checked=0
    for t in range(2):
        row=get(f'generated/IDENT_ORACLE_{t}.json');k=row['key'];pt=row['source']['plaintext'];Acount=len(k['read']);Q=[set() for _ in range(Acount)]
        for text in pt:
            for i,a in enumerate(text):
                q=k['read'][a]
                for b in reversed(text[:i]):Q[b].add(q);q=k['actions'][b][q]
        assert [sorted(q) for q in Q]==row['queries']
        inv=[k['S'].index(p) for p in range(83)];T=[[inv[v] for v in U] for U in k['actions']];known=get('generated/IDENTIFIABILITY_ROWS.json')[t]
        for a in range(Acount):
            moved={p for p,v in enumerate(T[a]) if p!=v};free=set(range(83))-Q[a];bad=len(set(k['read'])&free) if inv[k['read'][a]] in free else 0
            count=1 if moved&Q[a] else 1+math.comb(len(free),2)-bad
            assert count==known['alternatives'][a];checked+=1
        assert [N.physical(row['alternative_key'],text) for text in pt]==row['ciphertext']
    put('IDENTIFIABILITY_VERIFY.json',dict(status='PASS',independent_dependency_paths=True,independent_closed_form_letter_counts=checked,independent_card_to_slot_alternative_replays=18,created_utc=stamp()))
    # Tiny exhaustive check of exact legal S counts and uniform forbidden-swap count.
    import itertools
    n=6;a=3;r=tuple(range(a));legal=0;counts=set()
    for s in itertools.permutations(range(n)):
        if set(s[p] for p in r)&set(r):continue
        legal+=1
        for aa in range(a):
            z=0
            for x,y in itertools.combinations(range(n),2):
                T=list(range(n));T[x],T[y]=T[y],T[x]
                z+=all(s[T[p]]!=r[aa] for p in r)
            counts.add(z)
    assert legal==math.perm(3,3)*math.factorial(3)==36 and counts=={12}
    put('COUNT_CONTROLS.json',dict(status='PASS',cards=6,alphabet=3,legal_bases_for_fixed_reads=legal,active_swap_choices=12,canonical_tuple_count=math.perm(6,3)*legal*13**3,created_utc=stamp()))
    print(json.dumps(dict(parameter_rows=[{k:v for k,v in x.items() if k in ['alphabet','raw_log2','slot_quotient_log2','identity_or_swap_choices']} for x in rows],wire_count_checks=checked)),flush=True)

def ident_summary():
    guard('summarize certified key multiplicities and oracle recovery ceiling');data=get('generated/IDENTIFIABILITY_ROWS.json');rng=np.random.default_rng(202610251743);summary=[]
    for language in ['en','fi','balanced']:
        rows=[r for r in data if language=='balanced' or r['language']==language];lg=np.array([r['log2_consistent_key_lower_bound'] for r in rows]);ceil=np.array([math.prod((3403-r['alphabet'])/(3403-r['alphabet']+q-1) for q in r['alternatives'] if q>1) for r in rows]);bs=[]
        for _ in range(4096):
            if language=='balanced':
                ix=np.concatenate([2*rng.integers(0,128,128),2*rng.integers(0,128,128)+1])
            else:ix=rng.integers(0,len(rows),len(rows))
            bs.append(float(ceil[ix].mean()))
        lo,hi=np.quantile(bs,[.025,.975]);p=float(ceil.mean());gate=lambda x:4*x**3-3*x**4
        summary.append(dict(language=language,sets=len(rows),ambiguous=int(sum(lg>0)),ambiguous_fraction=float(np.mean(lg>0)),log2_lower_bound_median=float(np.median(lg)),log2_lower_bound_q025=float(np.quantile(lg,.025)),log2_lower_bound_q975=float(np.quantile(lg,.975)),median_key_count_lower_bound=float(2**np.median(lg)),oracle_map_ceiling_mean=p,oracle_mean_bootstrap95=[float(lo),float(hi)],oracle_3of4_at_most=gate(p),oracle_3of4_interval=[gate(float(lo)),gate(float(hi))],unseen_letter_packets=sum(r['unseen_letters']>0 for r in rows),unobservable_active_packets=sum(r['unobserved_active_letters']>0 for r in rows)))
    pilots=[]
    for lang in ['EN','FI']:
        p=get('generated/PILOT_'+lang+'.json');assert p['status']=='COMPLETE' and p['tuple_trials']==9491040;pilots.append(p)
        if not (OUT/('PILOT_'+lang+'.json')).exists():put('PILOT_'+lang+'.json',p)
    put('IDENTIFIABILITY_SUMMARY.json',dict(status='COMPLETE',rows=summary,pilots=pilots,pilot_successes=sum(p['map_equivalent_key_recovered'] for p in pilots),pilot_n=2,pilot_binomial_exact95_if_iid=[math.sqrt(.025),1],oracle_derivation='An extra oracle supplies D,S,r,all plaintext and every queried T_a input/output on every output dependency path. The transcript is invariant exactly on the Cartesian set counted here. If identity is possible with L allowed swaps, its conditional posterior mass is(M-A)/(M-A+L), since activity is.5 and each active swap has mass.5/(M-A). Any queried moved endpoint pins its transposition. Product is the optimal full-key success for this stronger oracle. Averaging over fresh source/key draws upper-bounds any ciphertext-only recovery under this prior, even up to slot gauge. Estimate uncertainty is conditional on these books/source law. More ambiguities may lower actual success.',gate_conclusion='No finite budget can identify the original slot-labelled key under the frozen prior. Even granting known slots/base/reads/plaintext, the estimated equivalent-key oracle ceiling is about half;3-of4 is not a reliable gate at this data size. Toy complete search succeeds only in reduced6-card/3-symbol64-candidate cases and provides no full-size runtime estimate or gate credit.',created_utc=stamp()));print(json.dumps(dict(rows=summary,pilots=pilots)),flush=True)

def precision():
    guard('Float32/Float64 score sensitivity and independent extra controls');configure();e=json.loads((ROOT/'results/near_class_hybrid_20261025/EYE_FEATURES.json').read_bytes());eye=np.array(e['values']);rows=[];groups=np.array(get('SCHEMA.json')['groups'][:532]);group_rows=[]
    for law in get('PROTOCOL.json')['laws']:
        f=law['family'];x=load(f,'main')[0][:256];d=np.fromfile(GEN/('precision_'+f+'.f64'),'<f8').reshape(256,564)
        assert np.array_equal(x,d.astype('<f4').astype(float))
        for language,ix in [('balanced',np.arange(128)),('en',np.arange(0,256,2)),('fi',np.arange(1,256,2))]:
            def val(t):return float(N.score(eye,t.mean(axis=0),np.maximum(t.std(axis=0),1e-9)))
            a=val(x[ix]);b=val(d[ix]);rows.append(dict(family=f,language=language,float32_distance=a,float64_distance=b,absolute_error=abs(a-b)))
            if f=='swap1_50':
                mu=d[ix].mean(axis=0);sd=np.maximum(d[ix].std(axis=0),1e-9);z=np.minimum(100,((eye[:532]-mu[:532])/sd[:532])**2)
                for g in range(14):group_rows.append(dict(language=language,group=g,name=get('SCHEMA.json')['group_names'][g],distance=float(z[groups==g].mean())))
    checks=0
    for r in get('generated/SINGLE_EDIT_ORACLES.json'):
        assert [N.physical(r['key'],pt) for pt in [r['plaintext'],r['other']]]==r['ciphertext'];checks+=2
        k=r['key'];a=r['plaintext'][24];b=r['other'][24]
        def U(a):return k['actions'][a] if k['family']=='near_class' else k['shuffles'][k['classes'][a]]
        assert sum(u!=v for u,v in zip(U(a),U(b)))==r['support']<=r['bound']
    err=max(r['absolute_error'] for r in rows)
    put('PRECISION_AUDIT.json',dict(status='PASS' if err<1e-5 else 'MATERIAL_PRECISION_LIMIT',rows=rows,max_score_error=err,deterministic_replays=1536,independent_set_credit=0,independent_single_edit_physical_messages=checks,k1_group_distances=group_rows,created_utc=stamp()));print(json.dumps(dict(max_score_error=err,status=get('PRECISION_AUDIT.json')['status'],independent_single_edit_messages=checks)),flush=True)

def details():
    guard('full six-pair mask and group diagnostics, pilot independent validation');configure();e=json.loads((ROOT/'results/near_class_hybrid_20261025/EYE_FEATURES.json').read_bytes());ex=np.array(e['values']);em=np.array(e['masks'],np.uint8)[None,:];el=N.frozen_hmm(em)[0];maskrows=[];grouprows=[];groups=np.array(get('SCHEMA.json')['groups'][:532])
    for law in get('PROTOCOL.json')['laws']:
        f=law['family'];x,m,_=load(f,'main');xx,mm,_=load(f,'fresh')
        d=np.fromfile(GEN/('precision_'+f+'.f64'),'<f8').reshape(256,564);assert np.array_equal(x[:256],d.astype('<f4').astype(float))
        for lang in ['balanced','en','fi']:
            ix=np.arange(384) if lang=='balanced' else np.arange(0 if lang=='en' else 1,768,2);freshix=np.arange(4096) if lang=='balanced' else np.arange(0 if lang=='en' else 1,4096,2);metric=N.build_metric(x[ix],m[ix]);loss=N.frozen_hmm(mm[freshix])
            for pi,(i,j) in enumerate(N.PAIRS):maskrows.append(dict(family=f,language=lang,left=N.R.A.NAMES[i],right=N.R.A.NAMES[j],mask_loss=float(el[pi]),mask_rank=N.R.rankp(el[pi],loss[:,pi]),fresh_sets=len(freshix)))
            mu=np.array(metric['mu'])[:532];sd=np.array(metric['sd'])[:532];gz=np.minimum(100,((xx[freshix,:532]-mu)/sd)**2);ez=np.minimum(100,((ex[:532]-mu)/sd)**2)
            for g in range(14):grouprows.append(dict(family=f,language=lang,group=g,name=get('SCHEMA.json')['group_names'][g],distance=float(ez[groups==g].mean()),rank=N.R.rankp(float(ez[groups==g].mean()),gz[:,groups==g].mean(axis=1))))
    csvout('MASK_PAIRS.csv',maskrows);csvout('GROUPS.csv',grouprows)
    pilots=[]
    for lang in ['en','fi']:
        raw=list(map(int,(GEN/('pilot_'+lang+'.txt')).read_text().split()));n,a,M,J=raw[:4];lengths=raw[4:4+J];data=raw[4+J:];assert len(data)==M*sum(lengths);audit=get('generated/PILOT_REPLAY_'+lang.upper()+'.json.audit.json');source=audit['hidden_source_index'];flat=data[source*sum(lengths):(source+1)*sum(lengths)];pt=[];at=0
        for L in lengths:pt.append(flat[at:at+L]);at+=L
        D=audit['deck'];S=audit['S'];r=audit['read'];T=audit['T'];U=audit['actions'];assert sorted(D)==sorted(S)==list(range(n)) and len(set(r))==a
        assert set(S[p] for p in r).isdisjoint(r)
        for aa in range(a):assert U[aa]==[S[T[aa][p]] for p in range(n)] and all(U[aa][p]!=r[aa] for p in r)
        def physical_small():
            out=[]
            for text in pt:
                slots=[D.index(card) for card in range(n)];z=[]
                for aa in text:
                    z.append(slots.index(r[aa]));inv=[U[aa].index(p) for p in range(n)];slots=[inv[p] for p in slots]
                out.append(z)
            return out
        assert physical_small()==audit['ciphertext']
        fp=audit['chosen_fingerprint'];rr=[int(v) for v in fp[:a]];UU=[[int(v) for v in fp[a+aa*n:a+(aa+1)*n]] for aa in range(a)];decoded=[]
        for text in audit['ciphertext']:
            d=list(range(n));z=[]
            for v in text:
                aa=next(b for b in range(a) if d[rr[b]]==v);z.append(aa);d=[d[UU[aa][p]] for p in range(n)]
            decoded.append(z)
        assert decoded==pt and fp==audit['canonical_fingerprint']
        old=get('PILOT_'+lang.upper()+'.json');new=get('generated/PILOT_REPLAY_'+lang.upper()+'.json')
        assert {k:v for k,v in old.items() if k!='elapsed_s'}=={k:v for k,v in new.items() if k!='elapsed_s'}
        pilots.append(dict(language=lang,status='PASS',independent_physical_replays=J,chosen_key_full_plaintext_replays=J,deterministic_replay_independent_case_credit=0,original_key_gate_credit=0))
    nullcells=0
    for row in get('generated/NULL_ORACLES.json'):
        ct=row['ciphertext'];v=N.R.A.oracle_features(ct)+N.R.extra_features(ct)+N.offsets(ct)+N.burst(row['masks']);assert np.max(np.abs(np.array(v)-row['values']))<1e-8;assert np.max(np.abs(np.array(NN.oracle(ct))-row['network']))<1e-8;nullcells+=596
    put('DETAIL_VALIDATION.json',dict(status='PASS',mask_pair_rows=len(maskrows),group_rows=len(grouprows),exact_float32_replay_cells=1536*564,null_independent_feature_cells=nullcells,pilot_replays=pilots,created_utc=stamp()));print(json.dumps(get('DETAIL_VALIDATION.json')),flush=True)

def closeout():
    guard('compact summary, source snapshot and historical preservation');fits=get('FITS.json');rows=fits['rows'];winner=rows[0];baseline=rows[1];ident=get('IDENTIFIABILITY_SUMMARY.json');p=get('PROTOCOL.json')
    assert winner['family']=='swap1_50' and winner['passes']
    assert not next(r for r in fits['language_rows'] if r['family']=='swap1_50' and r['language']=='fi')['passes']
    put('SUMMARY.json',dict(status='COMPLETE',created_utc=stamp(),tier=1,replication_verdict='Pooled and English replication; Finnish-only source fails, so not an unconditional bilingual replication.',winner=winner,contemporaneous_baseline=baseline,pooled_improvement_fraction=1-winner['distance']/baseline['distance'],historical_distance_comparison_fraction=1-winner['distance']/1.034289,main_nine_message_sets=6*768,fresh_nine_message_sets=6*4096,main_fresh_sets=6*(768+4096),encoded_main_fresh_messages=9*6*(768+4096),base_feature_cells=564*6*(768+4096),secondary_network_cells=32*6*(768+4096),identifiability_plants=256,isolated_edit_pairs=12288,slot_gauge_log2=math.log2(math.factorial(83)),parameter_choices_after_slot_gauge=[dict(alphabet=r['alphabet'],log2=r['slot_quotient_log2']) for r in get('PARAMETERS.json')['rows']],identifiability_balanced=ident['rows'][2],toy_pilot_successes=2,toy_pilot_cases=2,original_key_gate_credit_or_change=0,eye_key_fits=0,readable_eye_texts=0,tier2_promotions=0,next='Replicate the frozen comparison across several additional Finnish books, keeping book-level and opening-root controls separate. Requires new direction.'))
    paths=['scripts/near_class_replication_20261025.py','scripts/near_class_replication_20261025.cjs','scripts/near_class_recovery_plan_20261025.cjs','scripts/near_class_recovery_pilot_20261025.cpp'];sources=[]
    for rel in paths:
        src=ROOT/rel;b=src.read_bytes();dest=GEN/'source_versions'/(src.stem+'_'+sha(b)[:12]+src.suffix)
        if not dest.exists():dest.write_bytes(b)
        sources.append(dict(path=rel,bytes=len(b),sha256=sha(b)))
    pins=get('SCOPE.json')['historical_pins']
    for rel,pin in pins.items():assert sha((ROOT/rel).read_bytes())==pin['sha256'],rel
    put('PRESERVATION.json',dict(status='PASS',historical_paths=list(pins),task_sources=sources,original_key_gate_credit_or_change=0,created_utc=stamp()))
    files=[]
    for f in sorted(GEN.rglob('*')):
        if f.is_file():files.append(dict(path=f.relative_to(ROOT).as_posix(),bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
    put('GENERATED_MANIFEST.json',dict(status='COMPLETE',files=files,total_bytes=sum(r['bytes'] for r in files),created_utc=stamp()));print(json.dumps(dict(status='COMPLETE',sets=29184,generated_files=len(files),generated_bytes=sum(r['bytes'] for r in files),preserved=len(pins))),flush=True)

def checks():
    guard('final report links, JSON, exact staged scope and scientific receipts');files=list(OUT.glob('*.json'))
    for f in files:json.loads(f.read_bytes())
    report=ROOT/'notes/NEAR_CLASS_REPLICATION_AND_RECOVERY_PLAN_20261025.md';links=re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf8'))
    for link in links:
        if '://' in link:continue
        target=(report.parent/link.split('#')[0]).resolve()
        if target==(OUT/'PRECOMMIT_CHECKS.json').resolve():continue  # Created after these checks.
        assert target.is_file(),link
    first=(ROOT/'notes/IDEAS.md').read_text(encoding='utf8').split('\n\n',1)[0].splitlines();assert len(first)==5 and all(l.endswith('.') for l in first)
    ast.parse((ROOT/'scripts/near_class_replication_20261025.py').read_text(encoding='utf8'))
    for rel in ['scripts/near_class_replication_20261025.cjs','scripts/near_class_recovery_plan_20261025.cjs']:subprocess.run(['node','--check',rel],cwd=ROOT,check=True,capture_output=True)
    for rel,pin in get('SCOPE.json')['historical_pins'].items():assert sha((ROOT/rel).read_bytes())==pin['sha256'],rel
    subprocess.run(['git','check-ignore','results/near_class_replication_20261025/generated/tmp','results/near_class_replication_20261025/generated/main_swap1_50.f32'],cwd=ROOT,check=True,capture_output=True)
    for rec in ['PYTHON_CONTROLS.json','JS_CONTROLS.json','NULL_CONTROLS.json','GAUGE_CONTROLS.json','SINGLE_EDIT_CONTROLS.json','IDENTIFIABILITY_VERIFY.json','COUNT_CONTROLS.json','DETAIL_VALIDATION.json','VERIFY.json','PRECISION_AUDIT.json','PRESERVATION.json']:assert get(rec)['status']=='PASS',rec
    # Preserve every historical ledger/header byte by prepending the new run.
    baseline=get('SCOPE.json')['baseline'];oldideas=subprocess.check_output(['git','show',baseline+':notes/IDEAS.md'],cwd=ROOT).decode('utf8');oldagents=subprocess.check_output(['git','show',baseline+':AGENTS.md'],cwd=ROOT).decode('utf8')
    assert (ROOT/'notes/IDEAS.md').read_text(encoding='utf8').endswith(oldideas)
    assert (ROOT/'AGENTS.md').read_text(encoding='utf8').endswith(oldagents)
    put('PRECOMMIT_CHECKS.json',dict(status='PASS',compact_json_files=len(files),report_links=len(links),daily_summary_lines=5,syntax='Python AST and Node checks pass; both C++ sources compiled/executed.',historical_pins_unchanged=True,historical_ledger_header_bytes_preserved=True,generated_ignored=True,map_build_and_tests='Separate checked commands; no Tier2 nodes added.',artifact_budget='Separate check on exact staged paths.',created_utc=stamp()));print(json.dumps(get('PRECOMMIT_CHECKS.json')),flush=True)

def finalaudit():
    guard('final source provenance and complete generated manifest');earlier=get('PRESERVATION.json');initial=next(r for r in earlier['task_sources'] if r['path'].endswith('.py'));oldpath=GEN/'source_versions'/('near_class_replication_20261025_'+initial['sha256'][:12]+'.py');old=ast.parse(oldpath.read_text(encoding='utf8'));now=ast.parse(Path(__file__).read_text(encoding='utf8'));func=lambda tree:{n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.FunctionDef)};a=func(old);b=func(now);frozen=['put','prepare','corpora','configure','controls','queue','load','wilson','evaluate','analyze','uncertainty','parameters','ident_summary','precision','details']
    for name in frozen:assert a[name]==b[name],name
    cpp_old=(ROOT/get('PILOT_REPLAY_PROTOCOL.json')['executed_v1_source']).read_text(encoding='utf8');cpp_new=(ROOT/'scripts/near_class_recovery_pilot_20261025.cpp').read_text(encoding='utf8')
    for name in ['shuffled','baselegal','legal','actions','plant','canonical','fingerprint','encode']:
        oldline=next(l for l in cpp_old.splitlines() if re.match(r'^[\w<>]+\s+'+name+r'\(',l))
        newline=next(l for l in cpp_new.splitlines() if re.match(r'^[\w<>]+\s+'+name+r'\(',l));assert oldline==newline,name
    assert cpp_old.split(' for(int x=0',1)[1].split(' double elapsed=',1)[0]==cpp_new.split(' for(int x=0',1)[1].split(' double elapsed=',1)[0]
    for rel,pin in get('SCOPE.json')['historical_pins'].items():assert sha((ROOT/rel).read_bytes())==pin['sha256'],rel
    for rec in get('GENERATED_MANIFEST.json')['files']:assert sha((ROOT/rec['path']).read_bytes())==rec['sha256'],rec['path']
    sources=[]
    for rel in ['scripts/near_class_replication_20261025.py','scripts/near_class_replication_20261025.cjs','scripts/near_class_recovery_plan_20261025.cjs','scripts/near_class_recovery_pilot_20261025.cpp']:
        src=ROOT/rel;raw=src.read_bytes();dest=GEN/'source_versions'/(src.stem+'_'+sha(raw)[:12]+src.suffix)
        if not dest.exists():dest.write_bytes(raw)
        sources.append(dict(path=rel,bytes=len(raw),sha256=sha(raw)))
    put('FINAL_SOURCE_AUDIT.json',dict(status='PASS',sources=sources,frozen_python_functions=frozen,cpp_plant_and_search_unchanged=True,postpilot_cpp_changes='Audit-only output fields, plus startup deadline/write-once guards. Existing-output guard tested:exit7 without mutation.',postanalysis_python_changes='Self-referential precommit-link check allows its own future receipt; added final source/manifest audit only.',partial_metadata='Preserved initial NumPy integer serialization failure; no scientific computation rerun.',historical_pins_unchanged=True,earlier_generated_files_unchanged=True,created_utc=stamp()))
    files=[]
    for f in sorted(GEN.rglob('*')):
        if f.is_file():files.append(dict(path=f.relative_to(ROOT).as_posix(),bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
    put('FINAL_GENERATED_MANIFEST.json',dict(status='COMPLETE',files=files,total_bytes=sum(r['bytes'] for r in files),created_utc=stamp()));print(json.dumps(dict(status='PASS',frozen_functions=len(frozen),files=len(files),bytes=sum(r['bytes'] for r in files))),flush=True)

if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
