"""Owned closeout only after all owned numerical children are reaped."""
from cg1226_common import *
def close():
 clock('closeout_start');events=[json.loads(s)for s in (G/'logs/runtime_CHILDREN1226.jsonl').read_text().splitlines()];active=set()
 for e in events:
  if e['action']=='launch':active.add(e['pid'])
  elif e['action']=='reaped':active.remove(e['pid'])
 assert not active,'OWNED_NUMERICAL_CHILDREN_STILL_ACTIVE'
 # Complete reviewable requests remain local and unsubmitted. Never extend an
 # exposed partial gate; its next attempt requires a fresh four-case freeze.
 p=R/'REQUEST_DRAFT_1226.json'
 if p.exists():
  req=read(p);from cg1226_gate import QUEUE,candidate
  req['protocols']=[];req['comparison_requests']=[]
  for ep in R.glob('EYE1226_*.json'):
   eye_result=read(ep);variant=ep.stem.removeprefix('EYE1226_');freeze_path=R/('FREEZE1226_'+variant+'.json');freeze=read(freeze_path)
   for row in eye_result['rows']:
    if row['status']!='UNRUN_TIME_LIMIT':continue
    tag=row['tag'];old=ROOT/'results/s2chost_1223_20261109'
    if '_parent'in tag:
     j=int(tag.rsplit('_parent',1)[1]);source=read(old/'PARENTS1223.json')['rows'][j]['input'];field='ct'
    else:
     j=int(tag.rsplit('_contrast',1)[1]);source=next(x['artifact']for x in read(old/('CONTROLS1223_'+variant+'.json'))['contrasts']if x['case']==j);field='ciphertext'
    req['comparison_requests'].append(dict(tag=tag,cap_seconds=3600,status='UNSUBMITTED',freeze=pin(freeze_path),host=freeze['host'],source=source,ciphertext_field=field,solver=freeze['solver'],independent=freeze['independent'],rule='Exportonlyhost+cttoinput-onlysolver. Onlythisunstartedfrozenparent/contrast;neverretryEye. IndependentreencryptionofeverySAT.Nogatecredit.'))
  for gp in R.glob('GATE1226_*.json'):
   result=read(gp)
   if result['status']=='FAIL'and any(x['status']=='UNRUN_TIME_LIMIT'for x in result['plants']+result['nulls']):
    req['requests'].append(dict(name=result['name'],status='PARTIAL_GATE_TIME_LIMIT_NO_PASS',gate_cap=result['cap_seconds'],fresh_replacement_cases_required=True,reason='Some fullcallsdidnotfit. Preservefailedgate; do notextend orregradeit. Anewattemptrequiresfourfreshplantsandfourfreshnulls.'))
  for i,r in QUEUE:
   name,d,cap=candidate(i,r)
   rows=[x for x in req['requests']if x.get('name')==name]
   if not rows:continue
   renewal=any(x.get('fresh_replacement_cases_required')for x in rows)
   req['protocols'].append(dict(name=name,host=d,cap_seconds=cap,unused_seed_base=1226001000000+r*10000+i*100+(500000 if renewal else 0),plant_languages=['EN','FI','EN','FI'],source_pin=pin(R/'SOURCES1226.json'),solver=pin(ROOT/'scripts/cg1226_transport_solver.py'),null=pin(ROOT/'scripts/cg1226_matched.py'),success='Atleast3/4>=1007/1027withcertifiedciphertextequivalenceandindependentexactallbodyreencryption; all4nullsUNSAT. Threeplantpassismarginal.',sealing='Pushnewjobfreeze beforeplantgeneration; input-onlysolver; all8outputssealedbeforeanswers.',Eye='OnPASS,separatepushedfreeze;oneEyeRplus4parents4contrastsat3600each;allSATindependentlyreencrypt;A27v3+textreview;readablestopforTier2.'))
  req.update(closeout_utc=utc(),no_job_submission=True);write(p,req)
 import importlib.metadata as md,platform
 packages={}
 for n in ['numpy','scipy','ortools','z3-solver','python-sat']:
  try:packages[n]=md.version(n)
  except md.PackageNotFoundError:packages[n]='not present; not installed by this task'
 dump('ENVIRONMENT1226',dict(utc=utc(),python=sys.version,machine=platform.machine(),packages=packages,installations_this_task=0,observation='Closeoutversions; no claimof anindependentlylockedsharedvenv.'))
 (G/'HANDOFF.txt').write_text('Run numerical stages completed. Final receipts and notes are authoritative. No Eye or gate retry is authorized.\n')
 from cg1226_verify import replay,verify
 replay();verify()
 from cg1226_report import report
 report(True)
 dump('FINAL1226',dict(utc=utc(),status='FINISHED_WITH_REPORTED_FULL_CAP_DEFERRALS',elapsed_seconds=clock('final_receipt'),free_bytes=disk('final',False),readable=(R/'STOP_READABLE1226.json').exists(),scope_qualification=pin(R/'SCOPE_QUALIFICATION1226.json'),unsubmitted_request=pin(R/'REQUEST_DRAFT_1226.json')if p.exists()else None))
 checkpoint('final CONTGATE report receipts preservation seed replay and artifact budget')
if __name__=='__main__':close()
