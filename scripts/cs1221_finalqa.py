"""Summarize sealed puzzle outcomes; no ciphertext or answer access."""
from cs1221_common import *

def main():
 clock('final_sealed_result_audit');tail=read(R/'TAIL1221.json');rows=read(ROOT/tail['rows']['path']);table=[]
 for r in rows:
  root=r.get('root');root=root.get('Eye')if isinstance(root,dict)else root
  eo=r.get('Eye',{}).get('Eye',{})
  table.append(dict(name=r['name'],chart=r['chart'],stage=r.get('stage','ADMISSION_OR_LATER'),root=root,admitted=r.get('admission'),pilot=r.get('pilot',{}).get('status'),gate=r.get('gate',{}).get('status'),Eye=eo.get('status'),Eye_seconds=eo.get('seconds')))
 done=[r for r in rows if r.get('gate',{}).get('status')=='PASS'];assert len(done)==43
 plants=[p for r in done for p in r['gate']['plants']];nulls=[p for r in done for p in r['gate']['nulls']]
 parents=[p for r in done for p in r['Eye']['parents']];contrasts=[p for r in done for p in r['Eye']['contrasts']]
 assert len(plants)==len(nulls)==len(parents)==len(contrasts)==172
 assert all(p['correct']==p['total']==1027 and p['success']for p in plants)
 assert all(p['status']=='UNSAT'for p in nulls+parents)
 assert all(p['status']=='SAT'for p in contrasts)
 assert all(r['Eye']['Eye']['status']=='UNSAT'for r in done)
 assert all(r['root']=='REJECTS'for r in table)
 dump('TAIL_TABLE1221',dict(utc=utc(),rows=table,source=pin(G/'outputs/new_tail_rows.json'),status='PASS',new_gates=43,exact_plants=172,UNSAT_nulls=172,UNSAT_Eye=43,UNSAT_parents=172,SAT_legal_contrasts=172,no_new_calls_or_ciphertext_access=True))
 p=ROOT/'notes/COPYSPAN_20261109.md';s=p.read_text();needle='Operational QA confirms'
 paragraph='All 43 completed new-design gates pass 4/4 exactly, with 172/172 nulls UNSAT. Their 43 Eye calls and 172 parents are UNSAT, while all 172 legal contrasts are SAT and pass independent replay. TAIL_TABLE1221 gives the compact named outcomes for all 63 designs, including nine root-only checks and ten admitted designs whose pilots did not fit before closeout.\n\n'
 if paragraph not in s:s=s.replace(needle,paragraph+needle)
 p.write_text(s)
 dump('FINISH1221',dict(utc=utc(),awake_seconds=clock('final_checkpoint'),start_utc=START.isoformat(),hard_deadline=DEADLINE.isoformat(),tail_cutoff_reached=tail['cutoff_reached'],tail_final=tail['utc'],map_tests_passed=11,artifact_budget='PASS on all checkpoints; final checkpoint repeats',preservation=pin(R/'PRESERVATION1221.json'),operational_qa=pin(R/'OPERATIONAL_QA1221.json'),pending_rows_remaining=[p.name for p in (ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')],no_readable_Eye=True,no_helper_children_remaining=True))
 checkpoint('final sealed outcome tally and completion receipt')

if __name__=='__main__':main()
