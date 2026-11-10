"""Collect only the finished job's approved RESULT and log, then stop own menu."""
from cw1237_common import *
def main():
 setup();clock('finished_transport_collect');status=job_status('finished_collect');assert 'transport_recap_job_1235 finished,'in status
 source=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-transport_recap_job_1235/results/transport_recap_job_1235/generated/RESULT.json');raw=source.read_bytes();result=json.loads(raw);assert result['phase']=='FINISHED'and result['completed']==result['planned']==7 and result['remaining']==0
 logpath=Path.home()/'eyeloop/longjob/job.log';log=logpath.read_text();rows=[]
 for line in log.splitlines():
  if line.startswith('{'):
   x=json.loads(line)
   if x.get('event')=='completed':rows.append(x)
 expected=read(ROOT/'results/cribrecap_1235_20261109/FREEZE_TRANSPORT1235.json')['calls'];assert [x['id']for x in rows]==[x['id']for x in expected];assert dict(collections.Counter(x['status']for x in rows))==result['statuses'];eye=rows[0];assert eye['status']=='UNSAT'
 write(G/'collected_transport_RESULT.json',result);(G/'collected_transport_job.log').write_text(log)
 dump('TRANSPORT_COLLECTION1237',dict(utc=utc(),status='COLLECTED_RESULT_AND_LOG_ONLY',source=pin(source),result=pin(G/'collected_transport_RESULT.json'),log=pin(G/'collected_transport_job.log'),rows=rows,finished=result['utc'],Eye_R='UNSAT',parents23='UNSAT',contrasts='4SAT, allworkerA27v3rejected',contrast_SAT_output_replay='BLOCKED_BY_RESULT_ONLY_SCOPE: approvedRESULTsummariesomitoutputhashes,recoveredkeysandplaintexts;rawSAToutputsareoutsidetheexplicitRESULT-onlyallowlist. Noomittedoutputwasopened. Workerreportedindependentreplayisnotrepresentedasanewcollectorverification.',completed_job_code_or_checkpoint_reads=0,unapproved_job_output_reads=0))
 state=read(G/'menu_state.json');stop_index=max(x['index']for x in state.values())+2;tag=f'menu_real_{stop_index:04}';rp=G/f'logs/{tag}.resource.json';ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not rp.exists()and not ip.exists()and not op.exists();sentinel=dict(administrative_stop=True,no_numerical_child_launched=True,reason='Finished frozen ciphertext-only EyeR isUNSAT. EveryadditionalC12constraintisthereforeUNSATbyimplication. Stopbeforethiscallusingtheexistingno-overwriteguard;nootherprocesssignalorinspection.',id=tag,stop_index=stop_index,Eye_verdict_source=pin(R/'TRANSPORT_COLLECTION1237.json'))
 with rp.open('x')as fd:fd.write(json.dumps(sentinel,indent=2)+'\n')
 dump('MENU_STOP_REQUEST1237',dict(utc=utc(),**sentinel,sentinel=pin(rp),current_calls_finish_normally=True,all_remaining_Eye_real_and_decoy_entries_implied_UNSAT=True,implied_real_entries=597,implied_decoy_entries=597,actual_direct_results_not_regraded=True))
 print(json.dumps(dict(Eye_R='UNSAT',stop_before=tag,synthetic_contrast_replay='RESULT-only scope blocker',no_submission=True)),flush=True)
if __name__=='__main__':main()
