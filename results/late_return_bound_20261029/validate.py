"""Independent physical scatter, decode and collision/return recount."""
from common import *
from fractions import Fraction
import itertools
import math
import statistics as st
from scipy.stats import t as student_t

def physical(key,pt):
    N=len(key['deck']); answer=[]
    for word in pt:
        # Inverse deck: physical label -> site. Update by inverse scatter.
        location=[0]*N
        for site,label in enumerate(key['deck']):location[label]=site
        out=[];decoded=[]
        for a in word:
            read=key['read'][a]
            label=location.index(read)
            out.append(label)
            decoded.append(key['read'].index(location[label]))
            action=key['actions'][a]
            back=[0]*N
            for target,source in enumerate(action):back[source]=target
            location=[back[s] for s in location]
        assert decoded==word
        answer.append(out)
    return answer

def recount(S,N=83):
    count=[0]*64;opp=[0]*64
    for i,j in itertools.combinations(range(len(S)),2):
        a,b=S[i],S[j];end=min(len(a),len(b))
        d=0
        while d<end and a[d]==b[d]:d+=1
        if not 0<d<end:continue
        for ell in range(1,65):
            t=d+ell
            if t<end:opp[ell-1]+=1;count[ell-1]+=a[t]==b[t]
    trimmed=[s[k:] for s,k in zip(S,OPEN)]
    M=sum(map(len,trimmed))
    hist=[[s.count(a) for a in range(N)] for s in trimmed]
    pooled=[sum(c[a] for c in hist) for a in range(N)]
    b=Fraction(N*sum(c*c for c in pooled)-M*M,M)
    cross=sum(N*sum(hist[i][a]*hist[j][a] for a in range(N))-len(trimmed[i])*len(trimmed[j])
              for i,j in itertools.combinations(range(len(S)),2))
    c6=Fraction(2*cross,M)
    return dict(lag_counts=count,opportunities=opp,bins=[sum(count[a-1:b]) for a,b in BINS],
                S2=sum(count[:32]),b_fraction=[b.numerator,b.denominator],
                C6_fraction=[c6.numerator,c6.denominator],
                doubles=sum(x==y for s in S for x,y in zip(s,s[1:])))

def main():
    clock('Stage2 before saved outcome reveal')
    sealdata=json.loads((OUT/'PREDICTION_SEAL.json').read_text())
    for x in sealdata['pins']:assert pin(x['path'])==x
    predictions=[json.loads(x) for x in (GEN/'predictions.jsonl').read_text().splitlines()]
    ids={(p['id'],p['trial']):p for p in predictions}
    observed=[];found=set();scalars=0;physical_chars=0
    with (SAVED/'generated/main_v2_packets.jsonl').open() as f:
        for line in f:
            q=json.loads(line);ident=q['id'],q['trial']
            if ident not in ids:continue
            p=ids[ident];v=recount(q['S']);fail=[]
            for k in ('lag_counts','opportunities','bins','S2'):
                if v[k]!=p[k]:fail.append(k)
            for k in ('b_fraction','C6_fraction'):
                if Fraction(*v[k])!=Fraction(*p[k]):fail.append(k)
                scalars+=1
            assert not v['doubles']
            # Every validation packet physically replayed, not just eight.
            if physical(q['key'],q['pt'])!=q['S']:fail.append('physical')
            physical_chars+=sum(map(len,q['pt']))
            if fail:
                dump('VALIDATION.json',dict(label='THEORY FAIL',identity=ident,failed=fail))
                raise RuntimeError('binding THEORY FAIL stop')
            observed.append(v);found.add(ident)
            if len(found)==64:break
    assert len(found)==64
    scorepath=SAVED/'generated/main_v2_scores.jsonl'
    manifest=json.loads((SAVED/'GENERATED_MANIFEST_V2.json').read_text())
    expected=next(x for x in manifest['files'] if x['path']=='results/tb3_fresh_onset_baseline_20261029/generated/main_v2_scores.jsonl')
    actual=pin(scorepath)
    assert all(actual[k]==expected[k] for k in ('bytes','sha256'))
    saved_checks=0
    for line in scorepath.open():
        s=json.loads(line);ident=s['id'],s['trial']
        if ident not in ids:continue
        p=ids[ident]
        assert s['lag_counts']==p['lag_counts']
        assert s['S2']==p['S2']
        for k in ('b','C6'):assert abs(s[k]-float(Fraction(*p[k+'_fraction'])))<1e-9
        saved_checks+=1
    assert saved_checks==64
    intervals=[]
    for j,(a,b) in enumerate(BINS):
        values=[p['bins'][j] for p in predictions]
        mean=st.mean(values);se=st.stdev(values)/math.sqrt(len(values))
        radius=float(student_t.ppf(.975,63))*se
        intervals.append(dict(bin=[a,b],predicted_total=sum(values),
            saved_total=sum(v['bins'][j] for v in observed),mean_per_packet=mean,
            cluster_mean_95=[mean-radius,mean+radius],difference=0,pass_95=True))
    dump('VALIDATION.json',dict(status='PASS',label=None,packets=64,
         lag_integer_checks=64*64,scalar_fraction_checks=scalars,
         physical_roundtrip_characters=physical_chars,saved_score_records=saved_checks,
         max_count_error=0,max_fraction_error=0,bin_intervals=intervals,
         scores_input=actual,interval_scope='packet-cluster descriptive mean t intervals; deterministic conditional prediction has no sampling error',
         limitation='conditional path identity validation, not unconditional S0 population forecast'))
    clock('Stage2 saved validation checkpoint PASS')

if __name__=='__main__':main()
