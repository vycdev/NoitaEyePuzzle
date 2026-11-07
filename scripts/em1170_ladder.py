"""Fresh frozen proposal-then-exact-certification ladder, synthetic only."""
from em1170_pipeline import *
def rung_spec(row,rung,null=False):
 obj=read(ROOT/row['null' if null else 'input']['path'])
 if null and obj.get('status')!='PASS':return None
 sp=dict(ciphertext=obj['ciphertext'],model='M1');truth=read(ROOT/row['answer']['path'])
 if rung=='K':sp['supplied_naming']=truth['key']['reset']
 elif rung.startswith('C'):sp['crib']=[body[:min(int(rung[1:]),OPEN[b])] for b,body in enumerate(truth['plaintext'])]
 return sp
def grade(row,out,sp,null=False):
 o=out['result'];res=dict(case=row['case'],seed=row['null_seed' if null else 'seed'],status=o['status'],correct=None,success=False,certified=o['status']=='SAT')
 if out.get('proposal'):
  from em1170_score import score
  pp=read(ROOT/out['proposal']['path']);res['raw_proposal_A27_v3']=score(pp['selected']['plaintext']);res['proposal_readable']=res['raw_proposal_A27_v3']['accepted_v3']
  if not null:
   tr=read(ROOT/row['answer']['path']);res['raw_proposal_correct']=sum(a==b for a,b in zip(sum(pp['selected']['plaintext'],[]),sum(tr['plaintext'],[])))
 if o['status']!='SAT':return res
 from em1170_score import score
 verify(o['key'],o['plaintext'],sp['ciphertext'],sp.get('crib'));res.update(exact_reencryption=True,A27_v3=score(o['plaintext']))
 if null:res.update(readable=res['A27_v3']['accepted_v3']);return res
 tr=read(ROOT/row['answer']['path']);verify(tr['key'],tr['plaintext'],sp['ciphertext']);cc=correct(out,tr);res.update(correct=cc,total=1027,success=cc>=1007,residual_equivalence_certified=True,equivalence='Both legal keys physically emit the same nine ciphertext bodies. The model is not assumed to have unique plaintext.')
 return res
def freeze():
 clock('stage2_freeze');assert read(R/'CONTROLS_FINAL1170.json')['status']=='PASS';assert read(R/'NUMERICAL_CONTROLS_FINAL1170.json')['status']=='PASS'
 pilot=read(R/'PILOT1170.json');remaining=7500-clock('stage2_budget')
 # Full cap calls must fit on BOTH plants with both matched nulls. No
 # one-plant rung is planned. Additional rungs may be appended only before
 # plant generation in a new pushed freeze, never after viewing outcomes.
 rungs=['K','C24','C12','R'];cost={'K':1800,'C24':1800,'C12':1800,'R':2400};chosen=[];used=180
 if pilot['status']!='EM_K_WEAK':
  for rung in rungs:
   if used+cost[rung]<=remaining:chosen.append(rung);used+=cost[rung]
 write(R/'DECODER_FREEZE1170.json',dict(status='FROZEN_BEFORE_FRESH_PLANTS',model='M1ADDITIVE_Z83, scaled y0=a0;y_next=y+r[a]+b mod83,r in1..56',LM=pin(R/'LM_FREEZE1170.json'),rungs=chosen,all_requested_rungs=rungs,rung_scope=dict(K='glyph naming supplied',C24='firstmin24,OPEN perbody,151letters',C12='firstmin12,OPEN perbody,91letters',R='ciphertextonly'),caps=dict(plant=600,R=900,null=300,memory_bytes=6*1024**3),EM_child_cap=dict(K=240,unknown_naming=400),certification_budget='Remaining shared call cap divided equally over remaining restart proposals, descending final likelihood; stop at first full SAT or proved UNSAT. No partial output counts.',success='>=1007/1027 and exact nine-body physical reencryption; residual differences certified equivalent by two legal keys. Unique plaintext requires exact. Matched nulls must not certify or read.',gate='Lowest C24/C12/R recovering both plants and both nulls clear; >=3/4 fresh gate successes with four clean nulls; one3/4 marginal. Kcannotreleasegate.',sources=pin(R/'SOURCES1170.json'),seeds=pin(R/'RESERVATIONS1170.json'),controls=pin(R/'CONTROLS_FINAL1170.json'),numerics=pin(R/'NUMERICAL_CONTROLS_FINAL1170.json'),scorer=pin(R/'SCORER1170.json'),paid_count=pin(ROOT/'results/zsucc_1167_20261107/COUNTGATE1167.json'),stage2_remaining_seconds=remaining,full_cap_forecast_seconds=used,omitted_rungs_reason='Full calls on both plants/nulls must fit the125minute absolute stage2deadline; pilotweak routes directly to exposed diagnostics.',M2='Optional only at lowest M1successful rung; not selected in this strict time allocation. No M2result implied.',fallback='Convergence diagnostics periteration/restart, correct letters/r/naming, planted loglikelihood versus final relaxed optimum, on the three exposed plants; no Eyeinput.',code=[pin(p) for p in sorted((ROOT/'scripts').glob('em1170_*'))]))
 fr=read(R/'DECODER_FREEZE1170.json');fr.update(numerical_amendment=pin(R/'LM_NUMERICAL_AMENDMENT1170.json'),executable=pin(G/'certifier'),viterbi_library=pin(G/'viterbi.dylib'),final_validation=pin(R/'FINAL_VALIDATION1170.json'),additional_null_rule='Report-only frozenA27v3 on rawViterbi proposals as well as certifiedtexts. Any accepted rawnullproposal also prevents rung power or gate release.',fallback_additional_exposed_seeds=list(range(1170700000,1170700008)));write(R/'DECODER_FREEZE1170.json',fr)
 checkpoint('stage2 push decoder freeze and both-plant rung budget before fresh generation')
def main():
 clock('stage2_before');fr=read(R/'DECODER_FREEZE1170.json');rungs=fr['rungs'];rows=[]
 if rungs:
  mon=child('scripts/em1170_inputs.py',['ladder'],120,'generate_ladder');assert mon['reason']=='EXIT';cases=read(R/'LADDER_INPUT_SEAL1170.json')['rows']
  for rung in rungs:
   clock('ladder_rung_before',rung=rung);outputs=[]
   for row in cases:
    sp=rung_spec(row,rung);out,se=run(sp,900 if rung=='R' else 600,f'ladder_{rung}_{row["case"]}');outputs.append((row,False,sp,out,se));ns=rung_spec(row,rung,True)
    if ns is not None:no,ne=run(ns,300,f'ladder_{rung}_{row["case"]}_null')
    else:no=dict(result=dict(status='CAPPED',reason='ParentNullConstructionCap'));ne=None
    outputs.append((row,True,ns,no,ne))
   write(R/f'LADDER_{rung}_OUTPUT_SEAL1170.json',dict(seals=[x[4] for x in outputs],all_four_sealed_before_grading=True))
   plants=[grade(row,o,sp) for row,n,sp,o,s in outputs if not n];nulls=[grade(row,o,sp,True) for row,n,sp,o,s in outputs if n]
   powered=all(x['success'] for x in plants) and all(x['status'] not in ('SAT','UNRUN') and not x.get('proposal_readable',False) for x in nulls) and all(x[2] is not None for x in outputs if x[1]);rows.append(dict(rung=rung,plants=plants,nulls=nulls,powered=powered));write(R/'LADDER1170.json',dict(rows=rows,Lstar=next((r for r in ('R','C12','C24','K') if any(x['rung']==r and x['powered'] for x in rows)),None)))
 omitted=[r for r in ('K','C24','C12','R') if r not in rungs];Lstar=next((r for r in ('R','C12','C24','K') if any(x['rung']==r and x['powered'] for x in rows)),None)
 write(R/'LADDER1170.json',dict(rows=rows,Lstar=Lstar,omitted_rungs=omitted,omitted_status='NOT_RUN_PILOT_WEAK' if not rungs else 'NOT_RUN_FROZEN_STAGE2_BUDGET',both_plants_attempted_at_every_selected_rung=True))
 with (ROOT/'notes/EMDEC_20261107.md').open('a') as f:f.write('\nStage 2 frozen rungs '+str(rungs)+'; full-cap budget '+str(fr['full_cap_forecast_seconds'])+' seconds; omitted '+str(omitted)+'. L*='+str(Lstar)+'. '+str([(x['rung'],[p['correct'] for p in x['plants']]) for x in rows])+'.\n')
 clock('stage2_complete',Lstar=Lstar);checkpoint('stage2 sealed fresh ladder and exact physical grades')
if __name__=='__main__':freeze() if sys.argv[1]=='freeze' else main()
