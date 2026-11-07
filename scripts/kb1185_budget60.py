"""Exposed synthetic verification of the native search's full60second minimum."""
from kb1185_stage1 import *
def main():
 clock('native_minimum60_before');assert read(R/'LEGALITY1185.json')['complete'];old=read(R/'FALLBACK1185.json')['rows'];jobs=[r for r in old if r['status']=='CAPPED'];assert len(jobs)==8 and all(r['status']!='CAPPED' for r in read(R/'PILOT1185.json')['rows']);dev={r['seed']:r for r in read(R/'DEV_INPUT_SEAL1185.json')['rows']};write(R/'BUDGET_PRECISION1185.json',dict(before_reruns=True,nominal_original_call_seconds=60,original_native_search_seconds=59,reason='Adapter reserves1second for IO. All48beam and all16beam-bisection cases finish before this cap; only8fallbackcalls were capped.',correction='Rerun every capped exposed fallback case at61seconds nominal, yielding60seconds native search. No code, source, LM, width, discrepancy rule or evaluator changes. Original outputs remain preserved. No Eye LM call or fresh-gate credit.',jobs=[dict(seed=r['seed'],host=r['host'],rung=r['rung']) for r in jobs],caller=pin(Path(__file__))))
 rows=[]
 def one(r):
  a=read(ROOT/dev[r['seed']]['answer']['path']);o=call_engine(a['model'],a['ciphertext'],f'min60_{r["host"]}_{r["seed"]}_{r["rung"]}',cap=61,width=1000,mode=1,truth=a['plaintext'],crib={'C24':24,'C12':12}.get(r['rung'],0));return dict(seed=r['seed'],host=r['host'],rung=r['rung'],**thin(o))
 with ThreadPoolExecutor(max_workers=2) as p:
  fs=[p.submit(one,j) for j in jobs]
  for f in as_completed(fs):rows.append(f.result());write(R/'MINIMUM60_RESULTS1185.json',dict(rows=rows,complete=len(rows)==len(jobs),exposed_only=True))
 assert not any(r.get('correct') is not None and r['correct']>=1007 for r in rows),'Full60second correction powers recovery; fresh ladder required.'
 clock('native_minimum60_complete',reruns=len(rows));checkpoint('stage4 verify full60second native budget on capped synthetic fallback calls')
if __name__=='__main__':main()
