from common723 import *
def run():
    clock('model_controls_before');t=time.monotonic();prototypes=load(G/'runtime/results/dice_parity_lock_20261030/PROTOTYPES.json')['prototypes'];checks=[]
    for p in prototypes:
        if p['id']!='DP24':continue
        assert p['N']==83 and p['A'] in (27,30) and p['initial']==[0,0,0,0]
        assert [v['n'] for v in p['voices']]==[24,24,24,11]
        offsets=[v['offset'] for v in p['voices']];assert offsets==[0,24,48,72]
        counts=[p['route'].count(j) for j in range(4)];assert sorted(counts[:3])==[8 if p['A']==27 else 9]*3 and counts[3]==3
        for j,v in enumerate(p['voices']):
            n=v['n'];mul=v['mul'];assert mul[0]==list(range(n)) and [row[0] for row in mul]==list(range(n))
            assert all(sorted(row)==list(range(n)) for row in mul)
            for a in range(n):
                for b in range(n):
                    for c in range(n):assert mul[mul[a][b]][c]==mul[a][mul[b][c]]
            readers=[p['read'][a] for a in range(p['A']) if p['route'][a]==j];assert len(set(readers))==len(readers)
            for a in range(p['A']):
                step=p['steps'][a][j];assert 0<step<n
                if j==3:assert 3<=step<=8
                if p['route'][a]==j:assert all(mul[step][r]!=p['read'][a] for r in readers)
        checks.append(dict(A=p['A'],replica=p['replica'],route_counts=counts,identity_reset=True,latin_associative_tables=True,universal_routed_no_double_guard=True))
    assert len(checks)==8;save(D/'MODEL_CONTROLS.json',dict(status='PASS',prototypes=checks,seconds=time.monotonic()-t,proof='Injective distinct reader coordinates in disjoint voice blocks decode uniquely. Right-update guard excludes last emitted coordinate from next bank. Shared identity reset and shared bijective labels across9 bodies are preserved. K0 has a separate legal key.'))
    clock('model_controls_checkpoint')
if __name__=='__main__':run()
