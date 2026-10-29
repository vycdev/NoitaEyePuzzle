"""Exact conditional transfer prediction. Never accesses S/values/count fields.

JSON parsing necessarily consumes whole synthetic records; this is a logical
outcome-field restriction, not separate-file technical blinding. The predictor
uses only the supplied source path and fixed key, not saved ciphertext.
"""
from common import *
import itertools
import numpy as np

def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def prediction(pt,key):
    U = np.array(key['actions'],dtype=np.int64)
    r = np.array(key['read'],dtype=np.int64)
    N = U.shape[1]
    assert all(sorted(x)==list(range(N)) for x in U.tolist())
    inv = np.argsort(U,axis=1)
    assert all(U[a,x]!=r[a] for a in range(len(r)) for x in r)
    count = [0]*64
    opp = [0]*64
    source_same = [0]*64
    rows = []
    for i,j in itertools.combinations(range(len(pt)),2):
        d = lcp(pt[i],pt[j])
        if not 0<d<min(len(pt[i]),len(pt[j])):
            continue
        # Common prefix cancels from D_i^-1 D_j. Apply the differing fork.
        delta = inv[pt[i][d],U[pt[j][d]]]
        hits=[]
        for ell in range(1,65):
            t=d+ell
            if t>=min(len(pt[i]),len(pt[j])):
                break
            a,b=pt[i][t],pt[j][t]
            yes=int(delta[r[b]]==r[a])
            count[ell-1]+=yes
            opp[ell-1]+=1
            source_same[ell-1]+=a==b
            if yes: hits.append(ell)
            delta=inv[a,delta[U[b]]]
        rows.append(dict(i=i,j=j,divergence=d,hits=hits))
    # One-path transfer on site coordinates suffices for label concentration.
    C=[]
    for i,word in enumerate(pt):
        v=np.arange(N)
        c=np.zeros(N,dtype=np.int64)
        for t,a in enumerate(word):
            if t>=OPEN[i]: c[v[r[a]]]+=1
            v=v[U[a]]
        C.append(c)
    C=np.array(C)
    lens=C.sum(axis=1)
    total=C.sum(axis=0)
    M=int(lens.sum())
    b_num=int(N*(total@total)-M*M)
    cross=sum(int(C[i]@C[j])*N-int(lens[i])*int(lens[j])
              for i,j in itertools.combinations(range(len(pt)),2))
    return dict(lag_counts=count,opportunities=opp,source_same=source_same,
                bins=[sum(count[a-1:b]) for a,b in BINS],
                S2=sum(count[:32]),b_fraction=[b_num,M],
                C6_fraction=[2*cross,M],pairs=rows)

def main():
    clock('Stage2 before saved prediction, outcomes unopened')
    finite=json.loads((OUT/'FINITE.json').read_text())
    assert finite['status']=='PASS' and finite['disagreements']==0
    protocol=json.loads((OUT/'PROTOCOL.json').read_text())
    for x in json.loads((OUT/'PROTOCOL_SEAL.json').read_text())['pins']:
        assert pin(x['path'])==x
    path=SAVED/'generated/main_v2_packets.jsonl'
    manifest=json.loads((SAVED/'GENERATED_MANIFEST_V2.json').read_text())
    expected=next(x for x in manifest['files'] if x['path']=='results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl')
    actual=pin(path)
    assert all(actual[k]==expected[k] for k in ('bytes','sha256'))
    selected=[]
    with path.open() as f, (GEN/'predictions.jsonl').open('x') as out, (GEN/'inputs.jsonl').open('x') as inputs:
        for line in f:
            q=json.loads(line)
            if q['id']!='TB3': continue
            # No outcome access before the prediction seal.
            x={k:q[k] for k in ('id','trial','source_trial','key_trial','language','pt','key')}
            p=prediction(x['pt'],x['key'])
            p.update({k:x[k] for k in ('id','trial','source_trial','key_trial','language')})
            out.write(json.dumps(p)+'\n')
            inputs.write(json.dumps(x)+'\n')
            selected.append({k:x[k] for k in ('id','trial','source_trial','key_trial','language')})
            if len(selected)==protocol['saved_validation_packets']:break
    assert len(selected)==64
    dump('SAVED_INPUT.json',dict(packet_file=actual,expected=expected,
         selected=selected,scope='first 64 TB3 in file order; outcome fields not accessed'))
    seal('PREDICTION_SEAL.json',[GEN/'predictions.jsonl',GEN/'inputs.jsonl',
         OUT/'predict.py',OUT/'PROTOCOL.json'],
         outcomes_read=False,prediction='exact conditional full-source-path transfer',
         caveat='not a key-free or ensemble-average prediction; JSON records contain outcomes but code does not access them')
    clock('Stage2 prediction sealed checkpoint')

if __name__=='__main__':main()
