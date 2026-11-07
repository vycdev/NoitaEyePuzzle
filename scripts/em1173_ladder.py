"""Push freeze before fresh draws; always attempt both plants and nulls."""
from em1173_search import *
def spec_for(row,rung,null=False):
 obj=read(ROOT/row['null' if null else 'input']['path']);truth=read(ROOT/row['answer']['path']);sp=dict(ciphertext=obj.get('ciphertext',[]),model='M1',search_seed=1173000000+row['case'])
 if null and obj['status']!='PASS':return None
 if rung.startswith('C'):sp['crib']=[body[:min(int(rung[1:]),OPEN[b])] for b,body in enumerate(truth['plaintext'])]
 return sp

def grade(row,out,sp,null=False):
 from em1173_score import score
 result=out['result'];ans=dict(seed=row['null_seed' if null else 'seed'],case=row['case'],status=result['status'],correct=None,success=False,readable=False,proposal_readable=False)
 for p in out.get('candidates',[]):
  if p.get('whole_packet_reencrypted'):ans['proposal_readable']|=bool(score(p['plaintext'])['accepted_v3'])
 if result['status']!='SAT':return ans
 verify(result['key'],result['plaintext'],sp['ciphertext'],sp.get('crib'));ans.update(exact_reencryption=True,readable=bool(score(result['plaintext'])['accepted_v3']))
 if not null:
  truth=read(ROOT/row['answer']['path']);verify(truth['key'],truth['plaintext'],sp['ciphertext']);cc=sum(a==b for a,b in zip(sum(result['plaintext'],[]),sum(truth['plaintext'],[])));ans.update(correct=cc,success=cc>=1007,residual_equivalence_certified=True,equivalence='Both legal keys reencrypt complete identical ciphertext; no uniqueness assertion.')
 return ans

def freeze():
 clock('stage2_freeze_before');pilot=read(R/'PILOT1173.json');powered=pilot['powered_rungs'];rungs=[]
 if powered and read(R/'UNIFORM_LM1173.json')['status']=='PASS':
  lowest=next(r for r in ('R','C12','C24') if r in powered);rungs=[lowest];below={'C24':'C12','C12':'R'}.get(lowest)
  if below:rungs.append(below)
 write(R/'DECODER_FREEZE1173.json',dict(status='FROZEN_BEFORE_FRESH_PLANTS',model='M1 scaled additiveZ83,r1..56,injective83glyphnaming',LM=pin(ROOT/'results/emdec_1170_20261107/LM_FREEZE1170.json'),LM_table=pin(G/'lm.npz'),sources=pin(R/'SOURCES1173.json'),seeds=pin(R/'RESERVATIONS1173.json'),rungs=rungs,pilot_powered=powered,controls=pin(R/'CONTROLS1173.json'),uniform_mutant=pin(R/'UNIFORM_LM1173.json'),proposal=dict(call_cap=200,search_seconds_per_engine=20,linear_seconds=45,engines=['S1crib_affine_anneal','S2four_serial_temperatures_1_4_16_64'],exact_objective='Whole-packet hard-key forward likelihood, zero mass stays negative infinity. Earliest maximum wins ties; no prefix optimization.',blocks='Reoptimize one r via all56choices and Hungarian naming. Full hard posterior is a point mass when valid; at zero mass crib-only expected counts define a proposal, never the score.',certifier='Unchanged1170executable; both final hard keys are soft branch order, never clamped; split remaining cap equally.'),success='>=1007of1027 correct, legal both-key exact nine-body reencryption proves residual equivalence; unique plaintext requires1027. Both plants and both clean nulls at eachselectedrung. >=3/4 freshgate successes, fourcleannulls;3/4marginal.',scorer_report_only='A27v3 cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69; never objective/restart selector',null_rule='No certified or complete-proposal readable text; cappednullmeans no output withinbudget only.',code=[pin(p) for p in sorted((ROOT/'scripts').glob('em1173_*'))],executables=[pin(G/'certifier'),pin(G/'search')],no_rungs_reason=None if rungs else 'No exposed naming-hidden recovery powered a rung, or language mutant control did not establish power. Stage2fresh draws withheld; Stage3Frequired.'))
 checkpoint('stage2 decoder freeze pushed before any fresh draws')

def main():
 clock('stage2_before');fr=read(R/'DECODER_FREEZE1173.json');rows=[]
 if fr['rungs']:
  m=child('scripts/em1173_inputs.py',['ladder'],120,'generate_ladder');assert m['reason']=='EXIT';cases=read(R/'LADDER_INPUT_SEAL1173.json')['rows']
  for rung in fr['rungs']:
   assert clock('stage2_rung_before',rung=rung)+820<8400;outputs=[]
   for row in cases:
    for null in (False,True):
     sp=spec_for(row,rung,null);out,se=run(sp,200,f'ladder_{rung}_{row["case"]}'+('_null' if null else '')) if sp else (dict(result=dict(status='CAPPED',reason='NullConstructor')),None);outputs.append((row,null,sp,out,se))
   write(R/f'LADDER_{rung}_OUTPUT_SEAL1173.json',dict(seals=[x[4] for x in outputs],all_four_sealed_before_grading=True));plants=[grade(row,o,sp) for row,n,sp,o,se in outputs if not n];nulls=[grade(row,o,sp,True) for row,n,sp,o,se in outputs if n];power=all(x['success'] for x in plants) and all(x['status']!='SAT' and not x['readable'] and not x['proposal_readable'] for x in nulls) and all(sp is not None for row,n,sp,o,se in outputs);rows.append(dict(rung=rung,plants=plants,nulls=nulls,powered=power))
 Lstar=next((r for r in ('R','C12','C24') if any(x['rung']==r and x['powered'] for x in rows)),None);write(R/'LADDER1173.json',dict(rows=rows,Lstar=Lstar,omitted=[r for r in ('C24','C12','R') if r not in fr['rungs']],status='COMPLETE_SELECTED_RUNGS' if rows else 'NOT_RUN_PILOT_NOT_POWERED',fresh_draws_generated=bool(rows),both_plants_on_every_selected_rung=True));clock('stage2_complete',Lstar=Lstar);checkpoint('stage2 fresh ladder disposition and sealed grades')
if __name__=='__main__':freeze() if sys.argv[1]=='freeze' else main()
