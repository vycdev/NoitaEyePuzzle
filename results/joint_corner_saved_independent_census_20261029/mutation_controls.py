"""32 distinct single-position controls with analytic return-count predictions."""
import hashlib,json
from pathlib import Path
from measures import returns
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated/main_packets.jsonl')
OUT=Path(__file__).resolve().parent/'generated'/'mutation_controls.json'
def main():
    result=[];seen=set()
    for line in SRC.open():
        q=json.loads(line)
        if q['id']!='TB3-S0' or q['control']:continue
        S=q['S'];base=returns(S); chosen=None
        for i in range(len(S)):
            relevant=[r for r in base['rows'] if i in (r['i'],r['j'])]
            if not relevant:continue
            start=max(r['divergence'] for r in relevant)+1
            for t in range(start,len(S[i])):
                affected=[r for r in relevant if r['divergence']<t<=r['divergence']+32 and t<min(len(S[r['i']]),len(S[r['j']]))]
                if not affected:continue
                for value in range(83):
                    if value==S[i][t]:continue
                    early=total=0
                    for row in affected:
                        other=row['j'] if row['i']==i else row['i'];delta=int(value==S[other][t])-int(S[i][t]==S[other][t]);total+=delta
                        if t-row['divergence']<=8:early+=delta
                    if total or early:chosen=(i,t,value,early,total);break
                if chosen:break
            if chosen:break
        assert chosen is not None
        i,t,v,early,total=chosen;T=[s[:] for s in S];T[i][t]=v
        digest=hashlib.sha256(json.dumps(T,separators=(',',':')).encode()).hexdigest();assert digest not in seen;seen.add(digest)
        actual=returns(T)
        assert actual['S2']-base['S2']==total
        assert sum(actual['lag_counts'][:8])-sum(base['lag_counts'][:8])==early
        result.append({'trial':q['trial'],'mutation':[i,t,v],'predicted_early_delta':early,'predicted_S2_delta':total,'ciphertext_sha256':digest})
    assert len(result)==32
    OUT.write_text(json.dumps({'status':'PASS','controls':result},indent=2)+'\n')
    print('PASS: 32 distinct ciphertext mutations, predicted early and S2 deltas')
if __name__=='__main__':main()
