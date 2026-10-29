from harness import *

def rehearsal():
 clock('before Stage3 serialized finalizer rehearsal')
 p,k=full_key(344000010,27,True,lengths=(10,11,12));rows=[]
 for enc in ('F1','F2'):
  rows.append(run_case('rehearsal_'+enc,p,k,enc,30,'REHEARSAL'))
 rows.append(run_case('rehearsal_timeout',p,dict(S=k['S'],r=k['r']),'F1',0.001,'REHEARSAL'))
 save('REHEARSAL_RECORDS.json',rows);closed=finalize(json.loads((O/'REHEARSAL_RECORDS.json').read_text()),'REHEARSAL.json');table(closed,'REHEARSAL_TABLE.md')
 assert closed['solved']==2 and closed['cases'][2]['search']['status']=='UNKNOWN'
 rejected=[]
 for defect in ('duplicate_row','missing_output','tampered_key'):
  bad=copy.deepcopy(rows)
  if defect=='duplicate_row':bad.append(copy.deepcopy(bad[0]))
  elif defect=='missing_output':bad[0]['seal']['path']='generated/absent_rehearsal_output.json'
  else:
   original=json.loads((O/bad[0]['seal']['path']).read_text());original['key']['U'][0][0]=original['key']['U'][0][1]
   path=G/'tampered_rehearsal.out.json';save(str(path.relative_to(O)),original)
   bad[0]['seal'].update(path=str(path.relative_to(O)),sha256=sha(path),bytes=path.stat().st_size)
  try:finalize(bad,'generated/rejected_finalizer.json')
  except (AssertionError,FileNotFoundError,ValueError):rejected.append(defect)
  else:raise AssertionError('finalizer accepted '+defect)
 assert len(rejected)==3
 save('REHEARSAL_AUDIT.json',dict(status='PASS',real_serialized_outputs=3,valid_replayed=2,timeout_exercised=True,tamper_rejections=rejected,report_written=True))
 clock('checkpoint Stage3 serialized rehearsal complete')

def plant(seed,m=8):
 p,k=full_key(seed,27,True,m=m)
 prefix=p['known'][0]['pt'][:24]
 for b in p['known']:
  b['pt'][:24]=prefix;b['ct']=encrypt(k,b['pt'])
 p['source']='fresh random known tokens; three bodies share 24 input characters, lengths98/102/117'
 return p,k

if __name__=='__main__':
 gate=json.loads((O/'ENCODING_GATE.json').read_text());assert gate['status']=='PASS'
 rehearsal();clock('before Stage3 power/scaling pilot')
 protocol=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),encodings=['F1','F2'],namespace=344100000,positive_caps_seconds=300,corruption_cap_seconds=300,threads=1,workers=1,N=83,A=27,declared_m=8,rungs=[120,200,317],rung_lengths=[[37,39,44],[62,64,74],[98,102,117]],shared_prefix=24,source='fresh random known tokens; planted m8 and m4 keys under exact-m8 support',components='S and readers supplied, all actions unknown',null='reset inconsistency in shared prefix, not arbitrary wrong-but-legal observations',advance='at least one SAT legal positive pilot (m8 or m4); conflicts-to-solution trend requires a solution, conflict rate alone is insufficient',code_pins=[dict(path=x,sha256=sha(O/x)) for x in ('compact.py','common.py','worker.py','harness.py','replay.py','pilot.py')])
 save('PILOT_PROTOCOL.json',protocol);save('PILOT_PROTOCOL_SEAL.json',dict(sha256=sha(O/'PILOT_PROTOCOL.json')))
 p,k=plant(344100000);p4,k4=plant(344100001,m=4);records=[]
 jobs=[]
 for length,lengths in zip((120,200,317),((37,39,44),(62,64,74),(98,102,117))):
  pp=copy.deepcopy(p)
  for b,L in zip(pp['known'],lengths):b['pt']=b['pt'][:L];b['ct']=b['ct'][:L]
  jobs.append((f'm8_L{length}',pp,dict(S=k['S'],r=k['r'])))
 jobs.append(('m4_under_m8',p4,dict(S=k4['S'],r=k4['r'])))
 corrupted=copy.deepcopy(p);corrupted['known'][1]['ct'][0]=(corrupted['known'][1]['ct'][0]+1)%83
 jobs.append(('corrupt_reset',corrupted,dict(S=k['S'],r=k['r'])))
 for label,pp,fixed in jobs:
  for enc in ('F1','F2'):
   for pin in protocol['code_pins']:assert sha(O/pin['path'])==pin['sha256']
   record=run_case('pilot_'+enc+'_'+label,pp,fixed,enc,300,'PILOT');records.append(record);save('PILOT_RECORDS.json',records)
 # Grade only after every pilot output is sealed. Rehearse the full serialized
 # finalizer/table on the actual pilot records before selecting/freezing.
 clock('before Stage3 pilot finalizer and report rehearsal')
 result=finalize(json.loads((O/'PILOT_RECORDS.json').read_text()),'PILOT.json');table(result,'PILOT_TABLE.md')
 again=finalize(json.loads((O/'PILOT_RECORDS.json').read_text()),'generated/PILOT_REAUDIT.json');assert result==again
 eligible=[];profile=[]
 for enc in ('F1','F2'):
  main=[x for x in result['cases'] if x['encoding']==enc and '_m8_L' in x['label']]
  lower=[x for x in result['cases'] if x['encoding']==enc and 'm4_under' in x['label']]
  null=[x for x in result['cases'] if x['encoding']==enc and 'corrupt_reset' in x['label']][0]
  assert null['search']['status']=='UNSAT'
  solved=sum(x['fit'] for x in main);small=sum(x['fit'] for x in lower);advance=solved+small>0
  if advance:eligible.append(enc)
  profile.append(dict(encoding=enc,m8_solved=solved,m8_attempted=3,m4_solved=small,m4_attempted=1,corrupt_status=null['search']['status'],advance=advance,conflicts_to_solution_trend='not inferred from capped conflict rates'))
 save('CAPABILITY.json',dict(status='ADVANCE' if eligible else 'STOP_CAPABILITY',eligible=eligible,profiles=profile,pilot_finalizer_rehearsal='PASS identical aggregate and table from serialized sealed records'))
 clock('checkpoint Stage3 pilot capability and finalizer complete')
