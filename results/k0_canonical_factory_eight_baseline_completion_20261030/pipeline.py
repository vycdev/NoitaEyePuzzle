"""Step410 end-to-end reconstruction, serialized validator, comparator and report.
No historical payload read except in compare_history(), after a verified seal.
"""
import copy
import datetime as dt
import hashlib
import itertools
import json
import math
import random
import statistics
import time
from pathlib import Path
import factory as F
import measurement as M
P=Path(__file__).resolve().parent
PROD=F.PRODUCER_ROOT/'results/k0_source_side_lateness_20261030'
START=dt.datetime.fromisoformat('2026-10-30T02:13:26+00:00')

class Incomplete(Exception):pass
class Discrepancy(Exception):
    def __init__(self,trace):self.trace=trace;super().__init__(str(trace))

def now():return dt.datetime.now(dt.timezone.utc)
def clock(stage):
    elapsed=(now()-START).total_seconds()
    q=dict(stage=stage,utc=now().isoformat(),charged_awake_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (P/'generated/CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if elapsed>=9900:raise Incomplete('research time cap reached: delivery reserve of 900 seconds')
    return q

def save(path,x):
    Path(path).write_bytes(F.canonical(M.clean(x))+b'\n')
def rows(path):return [json.loads(line) for line in Path(path).read_bytes().splitlines() if line]
def stream(path,qs):Path(path).write_bytes(b''.join(F.canonical(M.clean(q))+b'\n' for q in qs))
def digest(path):
    b=Path(path).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inventory(dest):return [dict(path=str(p.relative_to(dest)),**digest(p)) for p in sorted(dest.rglob('*')) if p.is_file()]

def divergence(a,b,path='$'):
    if type(a)!=type(b):
        # JSON numeric types are semantically compatible; canonical bytes below
        # still distinguish finite integer/float spellings where present.
        if isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool) and a==b:return None
        return dict(field=path,reason='type',reconstructed=a if not isinstance(a,(list,dict)) else type(a).__name__,reference=b if not isinstance(b,(list,dict)) else type(b).__name__)
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:return dict(field=path+'.'+k,reason='missing field',in_reconstruction=k in a,in_reference=k in b)
            z=divergence(a[k],b[k],path+'.'+k)
            if z:return z
    elif isinstance(a,list):
        for i,(x,y) in enumerate(zip(a,b)):
            z=divergence(x,y,f'{path}[{i}]')
            if z:return z
        if len(a)!=len(b):return dict(field=path,reason='length',reconstructed=len(a),reference=len(b))
    elif a!=b:return dict(field=path,reason='value',reconstructed=a,reference=b)
    return None

def equal(a,b,layer):
    z=divergence(a,b)
    if z:raise Discrepancy(dict(layer=layer,**z))
    if F.canonical(a)!=F.canonical(b):raise Discrepancy(dict(layer=layer,field='$',reason='canonical JSON byte difference despite numeric semantic equality'))

def projection(q):return {k:q[k] for k in ['trial','pt','key','S']}

def independent_returns(S):
    hits=[0]*64;opp=[0]*64
    for i in range(len(S)):
        for j in range(i):
            mismatches=[k for k,(a,b) in enumerate(zip(S[i],S[j])) if a!=b]
            if not mismatches or mismatches[0]==0:continue
            d=mismatches[0]
            for t in range(d+1,min(len(S[i]),len(S[j]),d+65)):
                opp[t-d-1]+=1;hits[t-d-1]+=int(S[i][t]==S[j][t])
    return hits,opp

def validate(qs,ss,ids,books,expected_H=None):
    if len(set(q['trial'] for q in qs))!=len(qs) or len(set(s['trial'] for s in ss))!=len(ss):raise Discrepancy(dict(layer='inventory',reason='duplicate ID'))
    if len(qs)!=len(ids) or len(ss)!=len(ids):raise Incomplete('missing packet/score count')
    equal([q['trial'] for q in qs],ids,'packet ID/order')
    equal([s['trial'] for s in ss],ids,'score ID/order')
    chars=0
    for ix,(q,s) in enumerate(zip(qs,ss)):
        original,_=F.packet(q['trial'],books,q['stage'])
        equal({k:q[k] for k in original},original,'regenerated source/key/physical fields')
        if expected_H is not None:equal(q['H'],expected_H[ix],'redetected passages')
        F.legal(q['key'])
        for pt,ct in zip(q['pt'],q['S']):
            equal(F.location_codec(q['key'],ct,True)['out'],pt,'inverse-location decode')
            equal(F.location_codec(q['key'],pt)['out'],ct,'inverse-location reencryption')
            chars+=len(pt)
        h,o=independent_returns(q['S'])
        equal(h,s['lag_counts'],'independent lag recount');equal(o,s['opportunities'],'independent opportunities')
        equal(s,M.score(q),'recomputed score')
        if s['S2']!=sum(h[:32]) or s['E8']!=(sum(h[:8])/s['S2'] if s['S2'] else None):raise Discrepancy(dict(layer='E8/S2',reason='ratio'))
    return dict(status='MATCH',groups=len(qs),bodies=len(qs)*9,characters=chars,all_36_prefix_lengths_per_group=True,source_key_regenerated_from_books=True,independent_location_decode_and_reencrypt=True,independent_64lag_recount=True,shared_score_recomputed=True)

def distribution(xs):
    a=sorted(float(x) for x in xs if isinstance(x,(int,float)) or x in ('+Infinity','-Infinity'))
    if not a:return dict(n=0,missing=len(xs),median=None,central95=[None,None])
    n=len(a);return dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[max(0,math.ceil(.025*n)-1)],a[math.ceil(.975*n)-1]])

def bootstrap(ss,name):
    r=random.Random(398050000);pools=[[s for s in ss if s['language']==l] for l in ('en','fi')];est=[]
    for _ in range(2000):
        draw=[r.choice(pool) for pool in pools for _ in pool]
        vals=[s[name] for s in draw if isinstance(s.get(name),(int,float))]
        if vals:est.append(statistics.median(vals))
    return distribution(est)['central95']

def summary(ss):
    names=['E8','S2','b',*M.MARG,*M.FLOORS,'triangle_failures']
    c=dict(n=len(ss),joint=sum(s['joint'] is True for s in ss),floors={k:sum(s['hits'][k] is True for s in ss) for k in M.FLOORS},unknowns={k:sum(s['hits'][k] is None for s in ss) for k in M.FLOORS},conflicts=sum(s['triangle_failures'] for s in ss),doubles=sum(s['doubles'] for s in ss))
    for k in names:c[k]=dict(**distribution([s.get(k) for s in ss]),bootstrap95_median=bootstrap(ss,k))
    c['lag_counts']=[sum(s['lag_counts'][k] for s in ss) for k in range(64)]
    c['opportunities']=[sum(s['opportunities'][k] for s in ss) for k in range(64)]
    c['lag_windows']=[dict(count=sum(c['lag_counts'][u:v]),opportunities=sum(c['opportunities'][u:v]),rate=sum(c['lag_counts'][u:v])/sum(c['opportunities'][u:v]) if sum(c['opportunities'][u:v]) else None) for u,v in M.C.EDGES]
    c['Q_rate']=[sum(s['Q']['rate'][k] for s in ss)/len(ss) for k in range(64)]
    c['source_occupancy_rate']=[sum(s['Q']['occupancy'][k] for s in ss)/(36*len(ss)) for k in range(64)]
    return M.clean(c)

def scientific_report(status,qs,ss,comparison):
    n=len(qs);c=summary(ss) if ss else None
    lines=['# Step430 canonical Python factory finite reconstruction','',f'Status: {status}. Synthetic supplied-key NAT groups only. No unknown readable text appeared or was sought.','',f'Complete reconstructed groups: {n}; bodies: {9*n}; characters: {1027*n}.','Source, parent key, ordered eight-swap replacement, tapes, K0 bank and ciphertext were regenerated in Python from the nine pinned public books. The mechanical laws are shared with the JS specification.','The canonical detector and scalar/graph floor scorers are SHARED measurement components; matching their outputs is not an independent scorer validation.','']
    if c:
        lines += [f"E8 median {c['E8']['median']}; S2 median {c['S2']['median']}; joint six-floor pass {c['joint']}/{n}; doubles {c['doubles']}; conflicts {c['conflicts']}.",'','|Trial|Language|E8|S2|Joint|Physical comparison|','|---|---|---:|---:|---|---|']
        by={r['trial']:r for r in comparison.get('rows',[])}
        for q,s in zip(qs,ss):lines.append(f"|{q['trial']}|{q['language']}|{s['E8']}|{s['S2']}|{s['joint']}|{by.get(q['trial'],{}).get('status',status)}|")
    lines += ['','The original 398 baseline .37840670859538783 remains FAILED_CONTROL; this reconstruction supplies no new source study, null, family exclusion, readable Eye text or recovery-gate credit.','']
    return '\n'.join(lines)

def construct(dest,ids,books,stage='pilot'):
    if dest.exists():raise Incomplete('destination must be empty/nonexistent: '+str(dest))
    dest.mkdir(parents=True)
    qs=[];audits=[]
    for trial in ids:
        q,a=F.packet(trial,books,stage);qs.append(q);audits.append(dict(trial=trial,**a))
    hs=M.detector(qs,dest,'generate')
    for q,h in zip(qs,hs):q['H']=h
    stream(dest/'sources.jsonl',[{k:q[k] for k in ['trial','book','pt','source_hash','base_source_hash','Q']} for q in qs])
    stream(dest/'keys.jsonl',[dict(trial=q['trial'],key=q['key'],key_hash=q['key_hash']) for q in qs])
    stream(dest/'ciphertexts.jsonl',[dict(trial=q['trial'],S=q['S']) for q in qs])
    stream(dest/'factory_traces.jsonl',audits)
    stream(dest/'physical_fields.jsonl',[projection(q) for q in qs])
    stream(dest/'packets.jsonl',qs)
    # Measure the serialized carrier, not an unexported in-memory value.
    qs=rows(dest/'packets.jsonl');ss=[M.score(q) for q in qs];stream(dest/'scores.jsonl',ss)
    hs2=M.detector(qs,dest,'validate')
    check=validate(rows(dest/'packets.jsonl'),rows(dest/'scores.jsonl'),ids,books,hs2)
    save(dest/'validation.json',check);save(dest/'summary.json',summary(ss))
    save(dest/'SEAL.json',dict(before_historical_payload_access=True,ids=ids,products=inventory(dest)))
    return qs,ss,check

def verify_seal(dest):
    z=json.loads((dest/'SEAL.json').read_bytes())
    assert z['before_historical_payload_access'] is True
    for pin in z['products']:assert digest(dest/pin['path'])=={k:pin[k] for k in ('bytes','sha256')}
    return z

def selected_history(path,ids):
    # Stream carrier bytes for the pinned file digest; interpret only the exact
    # NAT rows selected by task. Other arms and all nulls are never JSON-decoded.
    import re
    pattern=re.compile(rb'"id":"NAT","trial":([0-9]+),')
    out=[];h=hashlib.sha256();size=0
    with path.open('rb') as f:
        for line in f:
            h.update(line);size+=len(line);m=pattern.match(line)
            if m and int(m.group(1)) in ids:out.append(json.loads(line))
    manifest=json.loads((P/'CONTRACT.json').read_bytes())['historical_expected_inventory']
    expected=next(z for z in manifest if z['path']==str(path))
    if (size,h.hexdigest())!=(expected['bytes'],expected['sha256']):raise Incomplete('historical carrier differs from frozen manifest '+str(path))
    return out

def compare_rows(qs,ss,hq,hs,ids):
    if len(hq)!=len(ids) or len(hs)!=len(ids):raise Incomplete('historical selected NAT count incomplete')
    equal([q['trial'] for q in hq],ids,'historical packet ID/order')
    equal([s['trial'] for s in hs],ids,'historical score ID/order')
    out=[]
    for q,s,r,t in zip(qs,ss,hq,hs):
        # Ordered source -> parent named key fields -> core/tapes -> physical
        # machine -> shared measurements gives earliest-layer attribution.
        equal(q['book'],r['book'],'source RNG/normalization')
        equal(q['pt'],r['pt'],'source RNG/edits output (historical internal states unavailable)')
        parent_fields=['deck','read','S','pairs','attempts','favorites','regionF','regionN','shuffleCross','trial','m','c','family','declared_family','guard_universally_inactive']
        equal({k:q['key'][k] for k in parent_fields},{k:r['key'][k] for k in parent_fields},'parent key')
        core_fields=['actions','core_pairs','core_attempts','tapes','id','H']
        equal({k:q['key'][k] for k in core_fields},{k:r['key'][k] for k in core_fields},'RA12 eight-swap bank/K0 tapes')
        equal(q['key'],r['key'],'full named key')
        equal(q['S'],r['S'],'K0 physical machine')
        equal(projection(q),projection(r),'canonical physical projection bytes')
        for field in ['book','language','source_hash','base_source_hash','histograms','base_histograms','key_hash','gap','source_attempts','Q']:
            equal(q[field],r[field],'source/key companion '+field)
        equal(q['H'],r['H'],'SHARED detector')
        equal(s,t,'SHARED full score projection')
        out.append(dict(trial=q['trial'],status='MATCH',layers={k:'MATCH' for k in ['source','parent_key','eight_swap_bank','physical_machine','SHARED_detector','SHARED_scores']},physical_fields=4,physical_bytes=len(F.canonical(projection(q))),source_hash=q['source_hash'],key_hash=q['key_hash'],cipher_canonical_sha256=hashlib.sha256(F.canonical(q['S'])).hexdigest(),E8=s['E8'],S2=s['S2'],joint=s['joint'],six_floors=s['hits']))
    return dict(status='MATCH',groups=len(ids),rows=out,physical_fields_exact=4*len(ids),whole_record_packet_byte_match_claimed=False,presentation='Canonical selected fields only; producer whole-record JSON uses insertion order and ASCII escaping, our carrier is sorted UTF8. Whole-record bytes are not compared or called a packet-byte match.')

def finish_comparison(dest,qs,ss,comparison):
    save(dest/'comparison.json',comparison)
    (dest/'report.md').write_text(scientific_report(comparison['status'],qs,ss,comparison))

def compare_history(dest,qs,ss,ids,full=False):
    verify_seal(dest)
    hq=selected_history(PROD/'generated/pilot/packets.jsonl',ids)
    hs=selected_history(PROD/'generated/pilot/scores.jsonl',ids)
    try:
        comparison=compare_rows(qs,ss,hq,hs,ids)
        if full:
            # Open summary only after all eight physical/score rows matched.
            raw=json.loads((PROD/'PILOT.json').read_bytes())
            equal(summary(ss),raw['cells']['NAT'],'independent NAT medians/floors/summary')
            for language in ('en','fi'):
                equal(summary([s for s in ss if s['language']==language]),raw['strata'][language]['NAT'],'NAT '+language+' summary')
            comparison['NAT_summary']='MATCH including both language strata and bootstrap/undefined conventions'
        finish_comparison(dest,qs,ss,comparison)
        return comparison
    except Discrepancy as e:
        trace=dict(status='DISCREPANCY',stage='historical comparison',trace=e.trace,stop_remaining_ids=True,no_repair=True)
        save(dest/'DISCREPANCY.json',trace)
        finish_comparison(dest,qs,ss,trace)
        raise

def deterministic_rebuild(a,b):
    ia=inventory(a);ib=inventory(b)
    equal(ia,ib,'empty-destination inventory/products')
    return dict(status='MATCH',actual_files=len(ia),total_bytes=sum(z['bytes'] for z in ia),inventory=ia)
