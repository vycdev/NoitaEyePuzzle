"""Regenerate missing tiny oracle input packets without rerunning any solver."""
from common916 import *
def run():
    rows=[]
    for i in range(2):
        key=KEY.build_key(91608200+i,13,6);rng=random.Random(91608300+i)
        pt=[[rng.randrange(6) for _ in range(16)] for _ in range(2)]
        p=dict(id='full_fixed'+str(i),N=13,A=6,cipher=[ENC.encode(key,b) for b in pt],solver_seed=i,language='toy')
        for wrong in [False,True]:
            crib=[b[:] for b in pt]
            if wrong:crib[0][-1]=(crib[0][-1]+1)%6
            name=p['id']+('_wrong' if wrong else '')+'.json'
            write(G/'full_controls'/name,dict(packet=p,crib=crib,fixed=key,regenerated_from_exact_control_code_seeds=True));rows.append(pin(G/'full_controls'/name))
    key=KEY.build_key(91608400,13,6);pt=[[0,1,2,3,4,5,0,1],[5,4,3,2,1,0,5,4]]
    p=dict(id='full_unknown_tiny',N=13,A=6,cipher=[ENC.encode(key,b) for b in pt],solver_seed=1,language='toy')
    write(G/'full_controls/full_unknown_tiny.json',dict(packet=p,crib=pt,regenerated_from_exact_control_code_seeds=True));rows.append(pin(G/'full_controls/full_unknown_tiny.json'))
    write(D/'TINY_INPUT_REGENERATION.json',dict(rows=rows,qualification='Oracle packets were not originally exported by extra_controls916.py. These exact input seeds/code reconstruct them after the controls; no solver is rerun and no outcome is regraded.'))
if __name__=='__main__':run()
