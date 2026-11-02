"""Input-only power pilot. Width frozen before generation; separate grading."""
from a30_legal4_939_native import *
def freeze_width():
 clock('pilot_width_before');manifest=read(R/'TIMING_INPUTS.json');fc=read(R/'FORECAST.json')['forecasts'];estimates={};two={}
 for rule in RULES:
  if fc[rule]['label']=='LEGAL_GATE_TOO_BIG':continue
  rr=[r for r in manifest['rows']if r['rule']==rule]
  estimates[rule]=4*max(r['one_symbol_words']for r in rr)/fc[rule]['rate_min']
  two[rule]=4*max(r['two_symbol_words']for r in rr)/fc[rule]['rate_min']
 widths={r:1 for r in estimates};selected=estimates.copy()
 for rule in sorted(estimates,key=lambda r:(-estimates[r],RULES.index(r))):
  if sum(selected.values())<=3000:break
  widths[rule]=2;selected[rule]=two[rule]
 assert sum(selected.values())<=3000,'PILOT_COST_EXCEEDS_FROZEN_BUDGET'
 write(R/'PILOT_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),LEGAL_sha256=sha(R/'LEGAL4.md'),engine_sha256=sha(ROOT/'scripts/a30_legal4_939_engine.cpp'),supplied_symbols=widths,predicted_one_symbol_serial_seconds=estimates,predicted_two_symbol_serial_seconds=two,predicted_selected_total=sum(selected.values()),predicted_one_symbol_total=sum(estimates.values()),decision='ONE_ALL'if all(w==1 for w in widths.values())else'TWO_COSTLIEST',seeds=dict(plant_base=939500000,wrong_rule_base=939510000,rule_offset=20000,plant_offset=5000,structural_offset=7000),cost_rule='Slowest observed serial rate; full-gate forecast retains1.5 safety factor',solver_cap_total_seconds=3000,outputs_sealed_before_grade=True,owner_gate_credit=False))
 clock('pilot_width_checkpoint',supplied_symbols=widths,predicted_seconds=sum(selected.values()))
def solve():
 clock('pilot_solve_before');t=time.monotonic();freeze=read(R/'PILOT_FREEZE.json');assert sha(ROOT/'scripts/a30_legal4_939_engine.cpp')==freeze['engine_sha256'];assert sha(R/'LEGAL4.md')==freeze['LEGAL_sha256'];manifest=read(R/'PILOT_INPUTS.json');e=Engine();seals=[]
 try:
  for row in manifest['rows']:
   elapsed=time.monotonic()-t;cap=min(3000-elapsed,5700-used()-elapsed)
   if cap<=0:break
   clock('pilot_'+row['case']+'_before');inp=read(G/row['input']);assert sha(G/row['input'])==row['input_sha256'];w=freeze['supplied_symbols'][row['rule']];s=e.search(inp,row['rule'],inp['supplied'][:w]+[-1]*(6-w),cap=cap)
   op=G/f'pilot/outputs/{row["case"]}.json';write(op,s);seals.append(dict(case=row['case'],output=str(op.relative_to(G)),sha256=sha(op),input_sha256=row['input_sha256'],complete=not bool(s['stats']['capped'])));write(R/'PILOT_PROGRESS.json',seals)
   clock('pilot_'+row['case']+'_checkpoint',tested=s['stats']['tested'],accepted=len(s['hits']),capped=s['stats']['capped'])
  growth=[]
  for row in manifest['rows']:
   if freeze['supplied_symbols'][row['rule']]!=2 or row['kind']!='PLANT':continue
   elapsed=time.monotonic()-t;cap=min(3000-elapsed,5700-used()-elapsed)
   if cap<=0:break
   inp=read(G/row['input']);assert sha(G/row['input'])==row['input_sha256'];clock('growth_'+row['case']+'_before')
   ss=e.search(inp,row['rule'],inp['supplied'][:1]+[-1]*5,cap=cap);op=G/f'pilot/growth/{row["case"]}.json';write(op,ss);growth.append(dict(case=row['case'],output=str(op.relative_to(G)),sha256=sha(op),input_sha256=row['input_sha256'],complete=not bool(ss['stats']['capped'])));clock('growth_'+row['case']+'_checkpoint',accepted=len(ss['hits']),capped=ss['stats']['capped'])
  write(R/'PILOT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=seals,growth_outputs=growth,all_outputs_sealed_before_answers=True))
 finally:charge('pilot_solving',time.monotonic()-t);clock('pilot_solve_checkpoint',machine_seconds=used())
if __name__=='__main__':{'freeze':freeze_width,'solve':solve}[sys.argv[1]]()
