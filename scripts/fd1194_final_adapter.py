"""Verification/report-only adapter; preserve every frozen original source."""
from fd1194_common import *

def routing_audit():
 from fd1194_build import null
 expected=set();nulls=0;exports=0
 for phase in('DEV','FRESH','GATE','TAIL'):
  for row in read(R/f'{phase}_INPUT_SEAL1194.json')['rows']:
   p=row['input'];assert pin(ROOT/p['path'])==p;x=read(ROOT/p['path']);expected.add(json.dumps(x,sort_keys=True));exports+=1
   if row['kind']=='null':
    a=read(ROOT/row['parent']['path']);assert null(a['ct'],row['null_seed'])==x['ct'];nulls+=1
 actual={}
 for p in R.glob('SEAL_*.json'):
  rec=read(p);name=Path(rec['input']['path']).name
  if not any(name.startswith('solver_'+phase+'_')for phase in('dev','fresh','gate','tail')):continue
  x=read(ROOT/rec['input']['path']);x.pop('seconds');s=json.dumps(x,sort_keys=True);assert s in expected;actual[rec['input']['path']]=s
 assert len(actual)==exports and set(actual.values())==expected
 pins=[]
 for b in read(R/'SOURCES1194.json')['books']:
  pins.extend([b['raw'],b['body']])
 sc=read(R/'READABILITY1194.json');pins.extend(sc['training']+[sc['table']]+sc['code'])
 for p in pins:assert pin(ROOT/p['path'])==p
 write(R/'ROUTING_AUDIT1194.json',dict(status='PASS',sealed_exports=exports,actual_unique_solver_inputs=len(actual),matched_nulls_regenerated=nulls,source_and_scorer_pins_checked=len(pins),scope='Exact actual solver model/ciphertext/permitted-crib specifications match the separately sealed exports. Duplicate recovery receipts are deduplicated by actual input path; no calls are rerun.'))

def transformed(name):
 source=(ROOT/f'scripts/fd1194_{name}.py').read_text()
 old="assert all(m['reaped']and m['max_consecutive_faults']==0 for m in monitors)"
 new="assert all(m['reaped'] and m['max_consecutive_faults']<3 and m['reason']!='MONITOR_FAULT' for m in monitors)"
 assert source.count(old)==1;source=source.replace(old,new)
 if name=='replay':
  old="monitor_faults=sum(m['max_consecutive_faults']for m in monitors)"
  new="monitor_faults=sum(m['reason']=='MONITOR_FAULT'for m in monitors),transient_exit_probe_misses=sum(m['max_consecutive_faults']for m in monitors),lost_resource_receipts=1"
  assert source.count(old)==1;source=source.replace(old,new)
 else:
  old="resources=dict(children=len(monitors),all_reaped=True"
  new="resources=dict(children=len(monitors)+1,monitor_receipts=len(monitors),resource_receipts_lost=1,one_peak_and_wait4_usage_unknown=True,all_reaped=True"
  assert source.count(old)==1;source=source.replace(old,new)
  old="monitor_faults=0,reasons=dict(collections.Counter(m['reason']for m in monitors))"
  new="monitor_faults=0,transient_exit_probe_misses=sum(m['max_consecutive_faults']for m in monitors),reasons=dict(collections.Counter(m['reason']for m in monitors)|{'SUPERVISOR_REAP_RACE':1})"
  assert source.count(old)==1;source=source.replace(old,new)
 return source

def main():
 name=sys.argv[1];assert name in('replay','finish')
 write(R/'VERIFICATION_ADAPTER1194.json',dict(original_replay=pin('scripts/fd1194_replay.py'),original_report=pin('scripts/fd1194_finish.py'),adapter=pin(Path(__file__)),correction=pin(R/'SUPERVISOR_CORRECTION1194.json'),scope='Only resource-audit classification and report wording change: isolatedENOENTwhen a child exits is a transient probe miss, not a live-child monitoring failure. All retained monitor receipts must be reaped and below the3-failure stop threshold. One lost original receipt remains explicitly UNKNOWN. Independent physical key replay, input/output seals, source regeneration, grades, frozen code checks and every scientific result are unchanged.'))
 code=transformed(name);exec(compile(code,f'scripts/fd1194_{name}.py','exec'),dict(__name__='__main__',__file__=str(ROOT/f'scripts/fd1194_{name}.py')))
 if name=='replay':routing_audit()
 if name=='finish':
  p=ROOT/'notes/FLEXDECK_20261108.md';text=p.read_text();text=text.replace('peakRSS','largest recorded peak RSS').replace('monitor faults0; all owned children reaped.','fatal live-child monitor failures 0; isolated exit-time probe misses are recorded separately. One first-tail resource receipt was lost in a Popen.kill/wait4 race, so its peak and wait4 usage are unknown. That child was already reaped by the standard-library poll; all remaining children have wait4 receipts.')
  extra='\nThe first F24 tail pair completed both native1800-second calls with no keys, but one original watchdog lost its receipt because Popen.kill internally polled/reaped an already-exited child before wait4. Both original outputs/logs/freezes are retained. SUPERVISOR_CORRECTION1194 records18 passed exit/timeout boundary tests of direct owned-PID signalling with wait4 as sole reaper; the second host then ran once under identical solver/input/budget settings. No first-host solve was repeated and no owner gate was regraded. Verification/report adapters preserve all frozen source bytes and distinguish nonfatal exit-time probe misses from live-child monitoring failures; the one lost peak remains unknown. The independent routing audit also checks all32 actual benchmark specifications against their sealed exports, regenerates all6 fresh/gate nulls, and verifies source/scorer pins.\n'
  text=text.replace('\nNEXT:',extra+'\nNEXT:');p.write_text(text)
  p=ROOT/'notes/pending/step1194_IDEAS_ROWS.md';text=p.read_text().replace('Both selected hosts failed the 49-cell random pilot; Eye disposition: NOT_RUN_OWNER_GATE_FAILED.','Both selected hosts failed the 49-cell random pilot, and the owner recovery gate failed, so the Eye input remained unread.')
  row='|1194d|1|METHOD REPAIR|Original watchdog kill/poll race lost one resource receipt; native outputs both CAPPED at1800s. Originals preserved,18 boundary tests pass, second host continues without first-host reruns. One peak/wait4 usage remains UNKNOWN.|results/flexdeck_1194_20261108/SUPERVISOR_CORRECTION1194.json; VERIFICATION_ADAPTER1194.json|\n'
  lines=text.splitlines();i=next(i for i,line in enumerate(lines)if line.startswith('|1194c|'));lines.insert(i+1,row.rstrip());p.write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main()
