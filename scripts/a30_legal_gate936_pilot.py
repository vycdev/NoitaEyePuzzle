"""Input-only power-pilot solve; grading lives in a separate collector."""
from a30_legal_gate936_native import *
def freeze_width():
 manifest=read(R/'TIMING_INPUTS.json');fc=read(R/'FORECAST.json')['forecasts'];estimates={}
 for rule in ['B2','H3']:
  # Four cases charged at the maximum empirical one-symbol workload/rule.
  mx=max(r['one_symbol_words']for r in manifest['rows']if r['rule']==rule)
  estimates[rule]=4*mx/fc[rule]['rate_min']
 width=1 if sum(estimates.values())<=2400 else 2
 write(R/'PILOT_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),LEGAL_sha256=sha(R/'LEGAL.md'),engine_sha256=sha(ROOT/'scripts/a30_legal_gate936_engine.cpp'),supplied_symbols=width,predicted_one_symbol_serial_seconds=estimates,predicted_total=sum(estimates.values()),decision='ONE'if width==1 else'TWO_COST_LIMIT',seeds=dict(plant_base=938310000,wrong_rule_base=938350000,rule_offset=100000,plant_offset=10000,structural_offset=7000),cost_rule='Slowest observed serial rate; the separate full-gate forecast retains the1.5 safety factor',solver_cap_total_seconds=2400,outputs_sealed_before_grade=True,owner_gate_credit=False))
 clock('pilot_width_frozen',supplied_symbols=width,predicted_seconds=sum(estimates.values()))
def solve():
 clock('pilot_solve_before');t=time.monotonic();freeze=read(R/'PILOT_FREEZE.json');assert sha(ROOT/'scripts/a30_legal_gate936_engine.cpp')==freeze['engine_sha256'];assert sha(R/'LEGAL.md')==freeze['LEGAL_sha256'];manifest=read(R/'PILOT_INPUTS.json');e=Engine();seals=[]
 try:
  for row in manifest['rows']:
   elapsed=time.monotonic()-t;cap=min(2400-elapsed,5300-used()-elapsed)
   if cap<=0:break
   clock('pilot_'+row['case']+'_before');inp=read(G/row['input']);assert sha(G/row['input'])==row['input_sha256'];w=freeze['supplied_symbols'];s=e.search(inp,row['rule'],inp['supplied'][:w]+[-1]*(6-w),cap=cap)
   op=G/f'pilot/outputs/{row["case"]}.json';write(op,s);seals.append(dict(case=row['case'],output=str(op.relative_to(G)),sha256=sha(op),input_sha256=row['input_sha256'],complete=not bool(s['stats']['capped'])));write(R/'PILOT_PROGRESS.json',seals)
   clock('pilot_'+row['case']+'_checkpoint',tested=s['stats']['tested'],accepted=len(s['hits']),capped=s['stats']['capped'])
  write(R/'PILOT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=seals,all_outputs_sealed_before_answers=True))
 finally:charge('pilot_solving',time.monotonic()-t);clock('pilot_solve_checkpoint',machine_seconds=used())
if __name__=='__main__':{'freeze':freeze_width,'solve':solve}[sys.argv[1]]()
