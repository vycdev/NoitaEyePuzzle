"""Freeze the exact widened decoder, then fresh ladder and owner gate."""
from pw1176_packets import *
def main():
 clock('stage3_start');cfg=read(R/'W_MODEL1176.json');name=cfg['base'];books=[b['book'] for b in read(R/'SOURCES1176.json')['books']]
 protocol=dict(model=cfg,code=[pin(ROOT/f'scripts/{n}.py') for n in ('pw1176_wide','pw1176_packets','pw1176_common')],rungs=['C24','C12','M24','R'],crib='C24/C12 first24/12 source letters per body; M24 only t<24 cells with all9ciphertexts equal; R no cribs or naming.',caps=dict(crib=600,R=900),FULL_POWERED='Both freshplants >=1007/1027 with all residuals certified and exact reencryption; both nulls UNSAT.',Lstar_order=['R','M24','C12','C24'],gate_rule='At least3of4 >=1007/1027 and every residual proven legal ciphertext-equivalence by two complete reencryption witnesses; all4 strict matched nulls UNSAT. Unique plaintext requires exact recovery.',source='Same finite public-window source as development; held uniform mechanical tuple and independentS83naming. Fresh seeds/books; no decoder-based source conditioning.',sealing='Separate answers/inputs/outputs; all gate8outputs sealed before grading. Procedural single-executor separation, no OS-enforced or independent-evaluator blindness.',seeds=pin(R/'RESERVATIONS1176.json'),report_only_readability='Frozen A27v3 and accepted_v3, never solver selection.',search='Exact global parameter enumeration then bodywise offset enumeration with domain intersection and perfect matching. No score-guided search.')
 protocol['readability_pins']=[pin(ROOT/'results/marathon101_1175_20261107/READABILITY1175.json'),pin(ROOT/'scripts/m101_1175_readability.py'),pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py'),pin(ROOT/'generated/m101_1175/lm27.npy')]
 protocol['code'] += [pin(ROOT/'scripts/pw1176_cpp.py'),pin(ROOT/'scripts/pw1176_solver.cpp')]
 protocol['binary']=pin(G/'pw1176_solver') if cfg.get('engine')=='CPP' else None
 write(R/'EXTENSION_FREEZE1176.json',dict(before_new_ladder_and_Eye=True,controls='Up to128 iid and64 opening-conditioned strings, interleaved2:1; same finalWdecoder and exactfirstdeath.',iid_seeds=list(range(1176601000,1176601128)),conditioned_seeds=list(range(1176602000,1176602064)),cap_each=300,stop='Stop launching new control if fewer320seconds remain before START+10800seconds; reserve30minutes for final replay/ledger/push. No outcome-dependent stop, model adjustment, new Eye call or label regrading.',code=pin(ROOT/'scripts/pw1176_extend.py')))
 write(R/'DECODER_FREEZE1176.json',protocol);checkpoint('DECODER_FREEZE1176 before fresh widened ladder')
 packets=[produce(name,1176100000+i,1176150000+i,books[4+i],f'w_ladder_{i}',True) for i in range(2)];write(R/'W_LADDER_INPUT_SEAL1176.json',dict(packets=packets,before_decode=True));rows=[]
 for rung in ('C24','C12','M24','R'):
  pp=[rung_call(name,rung,p,f'w_ladder_{rung}_{i}',wide=True) for i,p in enumerate(packets)];nn=[rung_call(name,rung,p,f'w_ladder_{rung}_{i}_null',True,True) for i,p in enumerate(packets)]
  for i,r in enumerate(pp):r['grade']=grade_row(r,packets[i],True)
  powered=all(r['grade']['success'] for r in pp) and all(r['status']=='UNSAT' for r in nn);rows.append(dict(rung=rung,status='FULL_POWERED' if powered else 'WALL',plants=pp,nulls=nn));write(R/'W_LADDER1176.json',dict(rows=rows))
 Lstar=next((h for h in ('R','M24','C12','C24') if any(r['rung']==h and r['status']=='FULL_POWERED' for r in rows)),None);write(R/'W_LADDER1176.json',dict(rows=rows,Lstar=Lstar))
 if Lstar is None:gate=dict(status='NOT_POWERED',fresh_cases=0)
 else:
  write(R/'GATE_FREEZE1176.json',protocol|dict(selected=name,rung=Lstar));checkpoint('GATE_FREEZE1176 fresh widened owner gate '+Lstar)
  gp=[produce(name,1176410000+i,1176460000+i,books[6+i],f'w_gate_{i}',True) for i in range(4)];write(R/'W_GATE_INPUT_SEAL1176.json',dict(packets=gp,before_decode=True));outputs=[rung_call(name,Lstar,gp[i],f'w_gate_{i}'+('_null' if isnull else ''),isnull,True) for isnull in (False,True) for i in range(4)];write(R/'W_GATE_OUTPUT_SEAL1176.json',dict(outputs=outputs,before_any_grade=True))
  for i,r in enumerate(outputs[:4]):r['grade']=grade_row(r,gp[i],True)
  good=sum(r['grade']['success'] for r in outputs[:4]);passed=good>=3 and all(r['status']=='UNSAT' for r in outputs[4:]);gate=dict(status='PASS' if passed else 'FAIL',rung=Lstar,successes=good,correct=[r['grade']['correct'] for r in outputs[:4]],outputs=outputs,packets=gp,all8sealed_before_grading=True)
 write(R/'W_GATE1176.json',gate);clock('stage3_complete',Lstar=Lstar,gate=gate['status']);checkpoint('stage3 full widened ladder and sealed owner gate results')
if __name__=='__main__':main()
