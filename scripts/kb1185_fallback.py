from kb1185_stage1 import *
def main():
 clock('fallback_before');power=read(R/'POWER1185.json')
 if power['powered']:
  write(R/'FALLBACK1185.json',dict(status='NOT_TRIGGERED_POWERED'));return
 dev=read(R/'DEV_INPUT_SEAL1185.json')['rows'];rows=[]
 # Same four exposed plants, same exact certifier and unchanged LM. Increasing
 # discrepancy counts non-first legal choices, not letter distance to answers.
 with ThreadPoolExecutor(max_workers=2) as pool:
  fs=[pool.submit(run_one,r,l,1000,1,'lds') for r in dev for l in ('C24','C12','R')]
  for f in as_completed(fs):
   row=f.result();rows.append(row);write(R/'FALLBACK1185.json',dict(status='COMPLETE' if len(rows)==12 else 'RUNNING',rows=rows,max_discrepancy=8,cap_seconds=60));print('FALLBACK_RESULT',json.dumps({k:row[k] for k in ('host','seed','rung','status','correct','events_reached')}),flush=True)
 clock('stage2_disposition_before')
 assert not any(r.get('correct') is not None and r['correct']>=1007 for r in rows),'Fallback powered: run fresh ladder before Stage3.'
 write(R/'STAGE2_DISPOSITION1185.json',dict(status='NOT_RUN_UNPOWERED',fresh_ladder=0,gate_cases=0,gate_correct_counts=[],successes=0,reason='Neither KBEAM nor the exposed limited-discrepancy fallback meets POWERED harder than H.',Eye_decode='NOT_RUN_UNGATED'))
 clock('fallback_complete');checkpoint('stage1 fallback and unpowered stage2 disposition')
if __name__=='__main__':main()
