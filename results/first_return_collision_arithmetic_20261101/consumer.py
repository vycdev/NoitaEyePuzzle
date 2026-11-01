"""Independent object/report consumer: supplied tables are audited, not trusted.

This does not construct a further physical catalogue. It verifies hidden-run
coverage, derives all maps from certified runs, and checks every stored pair
at every supplied state. It has no import of either physical builder.
"""
import hashlib
import json
from collections import Counter

def encoded(value):
    return json.dumps(value,sort_keys=True,separators=(',',':')).encode()+b'\n'

def loads(raw):
    def unique(items):
        d={}
        for k,v in items:
            assert k not in d, 'duplicate key'
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique)

def witness_type(k,l):
    k,l=sorted((k,l))
    assert (k,l)!=(2,2), 'distinct double steps cannot agree'
    if k==1:
        assert l>=2
        return 'DIRECT_SINGLE' if l==2 else 'DIRECT_LONG'
    return 'SINGLE_LONG' if k==2 else 'BOTH_LONG'

def check_cell(cell):
    p=cell['p']; n=cell['n']; h=p-n
    assert p in (5,7,11,13,101) and 2<=n<p
    assert len(cell['maps'])==len(cell['hops'])==p-1
    assert cell['runs']==sorted(cell['runs'])
    coverage={b:set() for b in range(1,p)}
    derived=[[(x+b)%p for x in range(n)] for b in range(1,p)]
    derived_hops=[[1]*n for _ in range(p-1)]
    bucket_counts=Counter(); buckets={}
    seen_starts=set()
    for b,a,length,x,y in cell['runs']:
        assert 1<=b<p and 0<=a<p and 1<=length<=h
        assert 0<=x<n and 0<=y<n and x!=y
        assert x==b*(a-1)%p and y==b*(a+length)%p
        hidden=[b*(a+j)%p for j in range(length)]
        assert all(n<=z<p for z in hidden)
        assert not (coverage[b]&set(hidden))
        coverage[b].update(hidden)
        assert (b,x) not in seen_starts
        seen_starts.add((b,x))
        derived[b-1][x]=y; derived_hops[b-1][x]=length+1
        buckets.setdefault((x,y),[]).append([b,length+1])
    for b in range(1,p):
        assert coverage[b]==set(range(n,p)), 'omitted hidden run'
        assert len(cell['maps'][b-1])==len(cell['hops'][b-1])==n, 'omitted state'
        assert sorted(cell['maps'][b-1])==list(range(n))
        assert all(y!=x for x,y in enumerate(cell['maps'][b-1]))
    assert derived==cell['maps'] and derived_hops==cell['hops'], 'arithmetic map discrepancy'
    expected_pairs=[(b,d) for b in range(1,p) for d in range(b+1,p)]
    assert [(row[0],row[1]) for row in cell['pairs']]==expected_pairs, 'omitted/illegal pair'
    signatures=Counter(); length_pairs=Counter(); witnesses=0; edges=0
    pair_lookup={}
    for b,d,found in cell['pairs']:
        physical=[]
        for x in range(n):
            if cell['maps'][b-1][x]==cell['maps'][d-1][x]:
                physical.append([x,cell['maps'][b-1][x],cell['hops'][b-1][x],cell['hops'][d-1][x]])
        assert found==physical, 'collision/absence discrepancy'
        pair_lookup[b,d]=found
        if found:
            edges+=1
            signatures['+'.join(sorted({witness_type(k,l) for x,y,k,l in found}))]+=1
        for x,y,k,l in found:
            witnesses+=1; length_pairs[f'{min(k,l)},{max(k,l)}']+=1
            assert y==(x+k*b)%p==(x+l*d)%p
    orbits=[]; visited=set()
    for b,d in expected_pairs:
        if (b,d) in visited:
            continue
        neg=tuple(sorted((p-b,p-d)))
        orbit=sorted({(b,d),neg}); visited.update(orbit)
        assert bool(pair_lookup[b,d])==bool(pair_lookup[neg])
        orbits.append([list(q) for q in orbit])
    for b,d,found in cell['pairs']:
        nb,nd=sorted((p-b,p-d)); reverse_order=(p-b)>p-d
        negative={tuple(w) for w in pair_lookup[nb,nd]}
        original={tuple(w) for w in found}
        for x,y,k,l in found:
            kk,ll=(l,k) if reverse_order else (k,l)
            assert (y,x,kk,ll) in negative, 'step inverse symmetry'
            assert (n-1-x,n-1-y,kk,ll) in negative, 'fixed-S reflection'
            assert (n-1-y,n-1-x,k,l) in original, 'combined witness symmetry'
    for items in buckets.values():
        bucket_counts[str(len(items))]+=1
    assert witnesses==sum(int(m)*(int(m)+1)//2*c for m,c in bucket_counts.items())
    assert witnesses<=(p-1)*h*(h+1)//2
    assert sum(signatures.values())==edges
    return dict(p=p,n=n,map_states=(p-1)*n,pairs=len(expected_pairs),
                pair_states=len(expected_pairs)*n,edges=edges,absent=len(expected_pairs)-edges,
                runs=len(cell['runs']),witnesses=witnesses,buckets=dict(sorted(bucket_counts.items())),
                signature_partition=dict(sorted(signatures.items())),length_pairs=dict(sorted(length_pairs.items())),
                orbits=orbits)

def consume(object_raw,report_raw):
    obj=loads(object_raw)
    assert set(obj)=={'schema','scope','cells','summaries','decision','discrepancies'}
    assert obj['schema']=='collision827-v1' and obj['scope']=='prime/consecutive/fixed-S'
    assert obj['discrepancies']==[], 'suppressed discrepancy'
    summaries=[check_cell(c) for c in obj['cells']]
    assert summaries==obj['summaries'], 'classification discrepancy'
    decision=obj['decision']
    assert decision==dict(label='COLLISION_CHARACTERIZATION_COMPLETE',alpha=[42,52],
                          alpha_status='UNKNOWN',historical_search_capped=True,
                          eye_access=False,recovery_credit=False)
    # Independent strict report grammar; no producer renderer imported.
    lines=report_raw.decode().splitlines()
    assert lines[0]=='COLLISION_CHARACTERIZATION_COMPLETE'
    assert lines[1]=='scope=prime/consecutive/fixed-S; alpha=42..52; exact=UNKNOWN; cap=retained'
    assert len(lines)==len(summaries)+3
    for line,s in zip(lines[2:-1],summaries):
        expected=' '.join(f'{k}={s[k]}' for k in ('p','n','pairs','pair_states','runs','edges','absent','witnesses'))
        assert line==expected, 'altered report'
    digest=hashlib.sha256(encoded(obj)).hexdigest()
    assert lines[-1]=='object_sha256='+digest, 'altered report digest'
    return dict(accepted=True,object_sha256=digest,cells=len(summaries),
                pairs=sum(s['pairs'] for s in summaries),
                pair_states=sum(s['pair_states'] for s in summaries))
