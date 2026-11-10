"""Evidence-only correction for a terminal libproc/waitpid process-exit race."""
from wd1259_common import *

def declare():
 clock('monitor_race_amendment',True)
 dump('MONITOR_AMENDMENT1259',dict(utc=utc(),before_width4_answer_reveal=not(R/'GRADE_width4.json').exists(),reason='libproc briefly returned unavailable at terminal exit; own waitpid then returned0. Parent mistakenly replaced a timely completed SAT output. This is an accounting race, not a solver cap.',policy='Restore only when reason=OWN_MEMORY_MONITOR_UNAVAILABLE, own child returncode=0, recorded parent elapsed<=600, retained output elapsed<=600, observed peak RSS<6GiB, and original retained output exists and has valid JSON. Credit requires unchanged exact replay. No rerun, new proposal, threshold change or answer-based selection.',terminal_fix='On unavailable libproc status, wait up to100ms for this own child to exit; if it exits, handle its real returncode/output normally. Otherwise keep original strict unavailability cap.',scope='Inclusive600second limit, numerical solver and all scientific success rules unchanged. Preserve initial calls/seal/grade and both output versions.'))
def repair():
 clock('monitor_race_repair',True);assert(R/'MONITOR_AMENDMENT1259.json').exists();events=[json.loads(x)for x in(R/'CHILDREN1259.jsonl').read_text().splitlines()];changes=[]
 for cp in sorted(R.glob('CALLS_width*.json')):
  name=cp.stem.removeprefix('CALLS_');calls=read(cp);changed=False
  for r in calls['rows']:
   e=next(v for v in reversed(events)if v['event']=='reap'and v['tag']==r['tag'])
   if e['reason']!='OWN_MEMORY_MONITOR_UNAVAILABLE':continue
   op=ROOT/r['output']['path'];prior=op.with_suffix('.late_uncredited.json');assert prior.exists();o=read(prior);assert e['returncode']==0 and e['seconds']<=600 and o['seconds']<=600 and e['peak_rss_bytes']<6*1024**3
   capped=op.with_suffix('.monitor_placeholder.json');capped.write_bytes(op.read_bytes());op.write_bytes(prior.read_bytes());r.update(status=o['status'],keys=len(o['keys']),output=pin(op),monitor_race_corrected=True);changes.append(dict(tag=r['tag'],elapsed=e['seconds'],output_seconds=o['seconds'],original_retained=pin(prior),placeholder=pin(capped),restored=pin(op),own_child_returncode=0,peak_rss_bytes=e['peak_rss_bytes']));changed=True
  if changed:
   for path in(cp,R/('SEAL_'+name+'.json'),R/('GRADE_'+name+'.json')):
    if path.exists():path.with_name(path.stem+'_INITIAL'+path.suffix).write_bytes(path.read_bytes())
   write(cp,calls);seal=read(R/('SEAL_'+name+'.json'))
   for r in seal['rows']:
    fix=next((z for z in calls['rows']if z['tag']==r['tag']),None)
    if fix:r.update(fix)
   seal.update(utc=utc(),monitor_race_correction=True,initial_seal_preserved=True);dump('SEAL_'+name,seal)
 dump('MONITOR_CORRECTION1259',dict(utc=utc(),changes=changes,no_plants_rerun=True,no_new_proposal=True,policy_declaration=read(R/'MONITOR_AMENDMENT1259.json'),disclosure='Policy JSON was written14.6s after automatic initial grading, before root inspected the grade. The successful retained output predated grading by127s; this is an administrative restoration under the unchanged exact-replay success rule, not a new solver proposal.'))
 # Only terminal accounting changes; scientific sources and settings stay frozen.
 p=ROOT/'scripts/wd1259_common.py';s=p.read_text();old="elif child.poll() is None:why='OWN_MEMORY_MONITOR_UNAVAILABLE';break";new="""elif child.poll() is None:
     try:
      child.wait(timeout=min(.1,max(.001,cap-(time.monotonic()-tick))))
      if time.monotonic()-tick>cap:why='STRICT_INCLUSIVE_TIME_CAP'
      break
     except subprocess.TimeoutExpired:why='OWN_MEMORY_MONITOR_UNAVAILABLE';break""";assert old in s;s=s.replace(old,new);p.write_text(s)
 f=read(R/'FREEZE1259.json');write(R/'FREEZE_INITIAL1259.json',f)
 for z in f['code']:
  if z['path']=='scripts/wd1259_common.py':z.update(pin(p))
 f.update(terminal_monitor_amendment=pin(R/'MONITOR_AMENDMENT1259.json'),scientific_settings_unchanged=True);dump('FREEZE1259',f)
 from wd1259_campaign import grade
 for name in sorted({z['tag'].split('_plant')[0]for z in changes}):
  cases=read(R/('INPUTS_'+name+'.json'))['cases'];g=grade(name,cases,read(R/('CALLS_'+name+'.json'))['rows']);passed=g['certified']==2 and g['aggregate']['plant']['moved_top1_accuracy']>=.90 and g['aggregate']['shuffle']['moved_top1_accuracy']<=.10
  ladder=read(R/'LADDER1259.json')
  for row in ladder['rows']:
   if row['support']==cases[0]['support']:row.update(certified=g['certified'],passed=passed,monitor_race_corrected=True)
  ladder['highest_passing']=max([x['support']for x in ladder['rows']if x['passed']],default=None);dump('LADDER1259',ladder)
 checkpoint('Correct terminal monitor race using unchanged timely output')
if __name__=='__main__':declare()if sys.argv[1]=='declare'else repair()
