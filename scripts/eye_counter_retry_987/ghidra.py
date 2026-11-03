"""Bounded, one-CPU saved-project Ghidra phases; default analysis never runs."""
import argparse,json,os,signal,subprocess,time
from common import *
TOOL=OLD/'generated/tools';GH=TOOL/'ghidra_12.2_PUBLIC';JAVA=TOOL/'jdk-25.0.5+8/Contents/Home'
def run(phase,timeout=1200,function_timeout=10,simplification='decompile',tag=None):
 name=tag or phase
 clock('stage2_before_'+name)
 if phase in ['rtti','functions','references','parameters'] and elapsed()>9900:raise RuntimeError('No new phase after 2:45 elapsed')
 env=os.environ.copy();env.update(GHIDRA_HEADLESS_MAXMEM='6G',JAVA_HOME=str(JAVA),JAVA_HOME_OVERRIDE=str(JAVA),TMPDIR=str(GEN/'tmp'),XDG_CONFIG_HOME=str(GEN/'home'),XDG_CACHE_HOME=str(GEN/'cache'),JAVA_TOOL_OPTIONS=f'-Duser.home={GEN / "home"} -Djava.io.tmpdir={GEN / "tmp"} -XX:ActiveProcessorCount=1 -XX:+UseSerialGC',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
 # The managed sandbox rejects taskpolicy/nice with EPERM; retain inherited
 # owner-loop scheduling and enforce one analysis CPU inside Ghidra instead.
 cmd=[str(GH/'support/analyzeHeadless'),str(GEN/'projects'),'counter_retry_october','-max-cpu','1','-scriptPath',str(ROOT/'scripts/eye_counter_retry_987'),'-log',str(GEN/(name+'_ghidra.log')),'-scriptlog',str(GEN/(name+'_scripts.log'))]
 cp=GEN/(name+'_checkpoint.json');opts=GEN/(name+'_options.json')
 if phase=='import':cmd+=['-import',str(GEN/'oct2020/noita.exe'),'-noanalysis']
 elif phase=='export':
  cmd+=['-process','noita.exe','-noanalysis','-preScript','CounterPhase.java','export',str(opts),'-postScript','CounterType.java',str(GEN),'october','-postScript','CounterReview.java',str(GEN/'review_requests.txt'),str(GEN/'ghidra_review.jsonl'),str(function_timeout),simplification]
  if (GEN/'review_sites.txt').exists():cmd+=['-postScript','CounterRaw.java',str(GEN/'review_sites.txt'),str(GEN/'ghidra_raw.jsonl')]
 elif phase=='checkpoint':cmd+=['-process','noita.exe','-noanalysis']
 else:
  cmd+=['-process','noita.exe','-preScript','CounterPhase.java',phase,str(opts)]
  if phase=='parameters':cmd+=['-preScript','CounterType.java',str(GEN),'october']
  cmd+=['-analysisTimeoutPerFile',str(min(timeout,1500))]
 cmd+=['-postScript','CounterCheckpoint.java',name,str(cp)]
 dest=GEN/(name+'_console.log');start=time.monotonic();p=None
 with dest.open('w') as f:
  p=subprocess.Popen(cmd,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  dump(GEN/'ghidra_own_child.json',dict(pid=p.pid,phase=phase,command=cmd))
  # The analyzer timeout is cooperative; a short outer allowance lets the export save partial state.
  try:rc=p.wait(timeout=min(1500,timeout+90,12600-elapsed()-600))
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
   rc=124
 checkpoint=None
 if cp.exists():
  raw=json.loads(cp.read_text());names=raw.get('Game_RTTI_vtable_symbols',[])
  checkpoint={k:v for k,v in raw.items() if k not in ('Game_RTTI_vtable_symbols','analyzer_options')}
  checkpoint['RTTI_vtable_symbol_count']=sum('RTTI' in r['name'] or 'vftable' in r['name'] for r in names)
  checkpoint['Game_symbols']=[r for r in names if 'Game' in r['name'] and not r['address'].startswith('0xEXTERNAL')]
  checkpoint['full_checkpoint']=str(cp.relative_to(ROOT))
 options=None
 if opts.exists():
  raw=json.loads(opts.read_text());options={k:v for k,v in raw.items() if k!='top_level_boolean_options'}
 row=dict(phase=name,analysis_group=phase,returncode=rc,seconds=time.monotonic()-start,command=cmd,checkpoint=checkpoint,options=options,console=str(dest.relative_to(ROOT)),outer_timeout=rc==124)
 out=OUT/'GHIDRA_PHASES.json';o=json.loads(out.read_text()) if out.exists() else dict(phases=[]);o['phases'].append(row);dump(out,o);clock('stage2_after_'+name,returncode=rc,seconds=row['seconds'],checkpoint=cp.exists());return rc
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('phase',choices=['import','rtti','functions','references','parameters','export','checkpoint']);p.add_argument('--timeout',type=int,default=1200);p.add_argument('--function-timeout',type=int,default=10);p.add_argument('--simplification',choices=['decompile','normalize'],default='decompile');p.add_argument('--tag');a=p.parse_args();raise SystemExit(run(a.phase,a.timeout,a.function_timeout,a.simplification,a.tag))
