"""Bind final soft-priority build and latent frontend before benchmarks."""
from jp1088_common import *
from jp1088_calls import call
from jp1088_physical import physical
from jp1088_geometry import input_plan
def main():
    clock('stage2_final_controls_before');rows=[]
    for i in range(2):
        p=read(OLD/f'generated/inputs/KL_plant{i}.json');t=read(OLD/f'generated/answers/plant{i}.json')
        p['fixed']=t['key'];p['cube']=dict(origin=t['key']['read'][0],path=[],depth=0)
        p['soft_passages']=[dict(i=0,j=1,start=30,other_start=35,length=24,end=54,other_end=59)]
        assert t['source']['pt'][0][30:54]!=t['source']['pt'][1][35:59]
        z,s=call(p,f'final_soft_witness_{i}',60)
        assert z['status']=='SAT' and z['soft_priority_uses']==48
        assert physical(z['key'],z['plaintext'])==p['cipher']
        rows.append(dict(name=f'final_soft_witness_{i}',status='PASS',call=s,binary=pin(G/'solver')))
    import jp1088_smt as S
    key=dict(N=5,A=2,read=[0,2],D=[3,1,4,0,2],swaps=[[[0,2],[1,3]],[[0,2],[3,4]]])
    word=[1,0,1,1,0,1,0];pt=[[0]+word,[1,1]+word]
    cipher=S.encrypt(key,pt)
    p=dict(N=5,A=2,K=1,cipher=cipher,crib=[[-1]*len(row) for row in pt],tree=[],
           passages=[dict(i=0,j=1,start=4,other_start=5,length=4,end=8,other_end=9)],
           solver_seed=1088003000,truth_control=dict(key=key,plaintext=pt))
    p['class_digest']=digest(input_plan(p))
    for rep in range(2):
        q=copy.deepcopy(p)
        if rep:q['cipher'][0][-1]=(q['cipher'][0][-1]+1)%5
        z=S.solve(q,30,expected=q['class_digest'])
        assert z['status']==('UNSAT' if rep else 'SAT'),('LATENT_CONTROL',rep,z)
        op=G/'control'/f'latent_small_{rep}.output.json';write(op,z)
        rows.append(dict(name=f'latent_small_{rep}',status='PASS',expected=z['status'],output=pin(op)))
    write(R/'FINAL_CONTROLS1088.json',dict(passed=True,rows=rows,soft_passage_is_not_a_constraint=True,
          latent_guard_positive_and_negative=True))
    files=[pin(p) for p in sorted((ROOT/'scripts').glob('jp1088_*')) if p.is_file()]
    write(R/'CODE_FREEZE1088.json',dict(before_any_benchmark=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),
          files=files,binary=pin(G/'solver'),formulations=pin(R/'FORMULATIONS1088.json'),
          full_controls=pin(R/'FULL_CONTROLS1088.json'),final_controls=pin(R/'FINAL_CONTROLS1088.json'),
          oracles=pin(R/'ORACLES1088.json'),fresh=pin(R/'FRESH1088.json'),workers=1,
          distinction='Original full controls precede the ranking-only input extension; final two full-size soft-witness checks bind the final native binary. Hard constraints are unchanged.'))
    clock('stage2_checkpoint',passed=True,formulations=1,ready_for_benchmark=True)
if __name__=='__main__':main()
