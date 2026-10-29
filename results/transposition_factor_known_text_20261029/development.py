from harness import *

def main():
 clock('before Stage4 eligibility and freeze')
 capability=json.loads((O/'CAPABILITY.json').read_text());assert capability['eligible'],'pilot stop prohibits Stage4'
 pilot=json.loads((O/'PILOT.json').read_text())
 def score(enc):
  rows=[r for r in pilot['cases'] if r['encoding']==enc and 'corrupt' not in r['label']]
  return (sum(r['fit'] for r in rows if '_m8_L' in r['label']),sum(r['fit'] for r in rows),-sum(r['process_seconds'] for r in rows),enc=='F2')
 winner=max(capability['eligible'],key=score)
 protocol=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),encoding=winner,cap_seconds=1200,one_worker=True,threads=1,components='S and readers supplied; actions unknown',historical_cases=4,fresh_cases=4,fresh_namespace=344200000,fresh_trials=[344200000,344200001,344200005,344200006],fresh_source='step123/288 Q.source(trial,A), first three bodies; independent fresh Python random exact-m8 keys',success='at least3/4 legal exact fits in EACH set, independent replay and exact re-encryption',seed=344000000,conflict_slice=500,memory_hard_bytes=8*1024**3,rss_watchdog_bytes=int(7.5*1024**3),construction_included=True,seal_rule='seal all completed outputs before evaluation',selection_rule='lexicographic: m8 pilot fits, all positive fits, total positive time, F2 tie break',code_pins=[dict(path=x,sha256=sha(O/x)) for x in ('compact.py','common.py','worker.py','harness.py','replay.py','development.py','fresh_source.cjs')],historical_inputs=json.loads((O/'STAGE0.json').read_text())['inputs'][:8],global_time_rule='12600s hard task cap; admit a 1200s case only with120s delivery reserve')
 save('DEVELOPMENT_PROTOCOL.json',protocol);save('DEVELOPMENT_PROTOCOL_SEAL.json',dict(sha256=sha(O/'DEVELOPMENT_PROTOCOL.json')))
 subprocess.run(['node',str(O/'fresh_source.cjs')],env=ENV,check=True,timeout=120)
 jobs=[]
 for i in range(4):jobs.append((f'dev_old_{i}',json.loads((G/f'pilot_{i}.packet.json').read_text()),json.loads((G/f'components_{i}.json').read_text())))
 for i,trial in enumerate(protocol['fresh_trials']):
  src=json.loads((G/f'fresh_source_{i}.json').read_text());p,k=full_key(trial,A=len(src['alphabet']),uniform=True)
  p.update(id=f'fresh_{i}',trial=trial,book=src['book'],alphabet=src['alphabet'],source='same source adapter as288; new source window and fresh action key')
  p['known']=[dict(pt=pt,ct=encrypt(k,pt)) for pt in src['pt']];replay(k,p)
  save(f'generated/fresh_key_{i}.json',k)
  jobs.append((f'dev_fresh_{i}',p,dict(S=k['S'],r=k['r'])))
 records=[];skipped=[]
 for label,p,fixed in jobs:
  remaining=clock('before Stage4 case admission '+label)['remaining_seconds']
  if remaining<1322:skipped.append(dict(label=label,reason='hard task time limit: less than1200s case plus122s delivery reserve'));continue
  for pin in protocol['code_pins']:assert sha(O/pin['path'])==pin['sha256']
  records.append(run_case(label,p,fixed,winner,1200,'DEVELOPMENT'));save('DEVELOPMENT_RECORDS.json',records)
 result=finalize(json.loads((O/'DEVELOPMENT_RECORDS.json').read_text()),'DEVELOPMENT.json');table(result,'DEVELOPMENT_TABLE.md')
 old=[r for r in result['cases'] if 'dev_old_' in r['label']];fresh=[r for r in result['cases'] if 'dev_fresh_' in r['label']]
 result.update(planned=8,skipped=skipped,historical_solved=sum(r['fit'] for r in old),historical_attempted=len(old),fresh_solved=sum(r['fit'] for r in fresh),fresh_attempted=len(fresh),pass_comparison=len(old)==len(fresh)==4 and sum(r['fit'] for r in old)>=3 and sum(r['fit'] for r in fresh)>=3)
 save('DEVELOPMENT.json',result);clock('checkpoint Stage4 frozen comparison finalized')
 if result['pass_comparison']:
  save('OPTIONAL.json',dict(status='TIME_ASSESSED_AFTER_PASS',remaining_seconds=clock('before optional descriptive rung')['remaining_seconds']))
 else:save('OPTIONAL.json',dict(status='NOT_RUN_PREREQUISITE',reason='ACTIONS-TRACTABLE comparison did not pass'))

if __name__=='__main__':main()
