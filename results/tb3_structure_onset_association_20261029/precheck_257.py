#!/usr/bin/env python3
"""Metadata authentication and fixed eight-packet exact scoring precheck.

No full-population outcome is calculated. Source files are read-only.
"""
import collections, datetime, hashlib, itertools, json
from fractions import Fraction
from pathlib import Path
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029')
O=Path(__file__).resolve().parent
G=P/'generated'
def lines(p):
    with p.open() as f:
        for s in f:
            yield json.loads(s)
def sha(x):return hashlib.sha256(x).hexdigest()
def exact(S):
    starts=(24,24,24,5,9,5,20,20,20)
    counts=[collections.Counter(s[n:]) for s,n in zip(S,starts)]
    lengths=[len(s)-n for s,n in zip(S,starts)]; N=sum(lengths)
    total=sum(counts,collections.Counter())
    b=Fraction(83*sum(v*v for v in total.values())-N*N,N)
    # Expand the centered cross product with integer operations.
    cross=sum(83*83*sum(counts[i][a]*counts[j][a] for a in range(83))-83*lengths[i]*lengths[j] for i in range(9) for j in range(i+1,9))
    c6=Fraction(2*cross,83*N)
    lags=[0]*64
    for a,z in itertools.combinations(S,2):
        d=next((i for i,(x,y) in enumerate(zip(a,z)) if x!=y),min(len(a),len(z)))
        if d==0 or d==min(len(a),len(z)):continue
        for k in range(1,65):
            if d+k<len(a) and d+k<len(z):lags[k-1]+=a[d+k]==z[d+k]
    s2=sum(lags[:32]);early=sum(lags[:8])
    return b,c6,s2,early,lags

def main():
    seal=json.loads((P/'CLOSED_OUTPUT_SEAL_V2.json').read_text())
    for row in seal['files']:
        data=Path(row['path']).read_bytes(); assert len(data)==row['bytes'] and sha(data)==row['sha256']
    definition=Path('results/canonical_saved_card_census_20261029/DEFINITIONS.md').read_bytes()
    assert sha(definition)=='b534696c70f895a717ffbfbf5f9bfd517cb89d1ba6dec8c53092840f44ad3014'
    jobs=[x for x in json.loads((G/'main_v2_jobs.json').read_text()) if x['id']=='TB3']
    assert len(jobs)==256
    ps={x['trial']:x for x in lines(G/'main_v2_packets.jsonl') if x['id']=='TB3'}
    assert len(ps)==256 and set(ps)=={j['trial'] for j in jobs}
    for j in jobs:
        q=ps[j['trial']]
        for field in ('trial','source_trial','key_trial','id','stage'):assert q[field]==j[field]
    for field in ('source_trial','key_trial','source_hash','baseline_source_hash','key_hash'):
        assert len({q[field] for q in ps.values()})==256,field
    counts=collections.Counter(q['language'] for q in ps.values());assert counts=={'en':128,'fi':128}
    fixed=[]
    for lang in ('en','fi'):
        fixed.extend([j['trial'] for j in jobs if ps[j['trial']]['language']==lang][:4])
    scores={x['trial']:x for x in lines(G/'main_v2_scores.jsonl') if x['id']=='TB3' and x['trial'] in fixed}
    assert len(scores)==8
    dev=[]
    for trial in fixed:
        q=ps[trial];r=scores[trial];b,c,s,e,l=exact(q['S'])
        assert b==Fraction(*r['b_fraction']) and c==Fraction(*r['C6_fraction'])
        assert s==r['S2'] and l==r['lag_counts']
        on=b>=Fraction('110.904') and s<=66 and c>=Fraction('32.5091324') and s>0 and 1000*e<=227*s
        assert on==r['onset']
        dev.append({'trial':trial,'language':q['language'],'book':q['book']['id'],'b':str(b),'C6':str(c),'S2':s,'early':e,'onset':on})
    joins=[{'trial':j['trial'],'source_trial':j['source_trial'],'key_trial':j['key_trial'],'language':ps[j['trial']]['language'],'book':ps[j['trial']]['book']['id'],'book_start':ps[j['trial']]['book']['start'],'source_hash':ps[j['trial']]['source_hash'],'baseline_source_hash':ps[j['trial']]['baseline_source_hash'],'key_hash':ps[j['trial']]['key_hash']} for j in jobs]
    (O/'JOIN_AND_PRECHECK.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n':256,'language_counts':dict(counts),'distinct_source_and_key_units':True,'joins':joins,'fixed_eight_exact_recounts':dev},indent=2)+'\n')
if __name__=='__main__':main()
