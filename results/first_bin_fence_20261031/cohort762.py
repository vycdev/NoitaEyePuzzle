"""Serial pilot/main and frozen time-only allocation; no value-driven dial changes."""
from base762 import *
import fence762 as F
import decision762 as V
import study762 as W762
def run(stage,n,base,null_n=0,report_n=0,low_n=0,low_unfenced_n=0):
 clock(stage+'_before_draws',n=n,null_n=null_n,report_n=report_n,low_n=low_n,low_unfenced_n=low_unfenced_n)
 R.native();keys=W762.make_keys(stage,n,base);folder=G/stage;assert not (folder/'packets.jsonl').exists();timing=collections.defaultdict(float);counts=collections.Counter();started=time.monotonic();low_assignments=[]
 with (folder/'packets.jsonl').open('x') as pf,(folder/'rows.jsonl').open('x') as rf,(folder/'sources.jsonl').open('x') as sf:
  for index in range(n):
   t=base+index;sources={};specs=[('K0',2,'F4'),('R_6_3',2,'F4')]
   if index<report_n:specs += [('K0',1,'F4'),('K0',3,'F4'),('R_6_3',3,'F4')]
   if index<low_n:specs += [('K0_LOW',2,'F4')]
   if index<low_unfenced_n:specs += [('K0_LOW',2,'unfenced')]
   for machine,w,mode in specs:
    if (w,mode) not in sources:
     c=time.monotonic();sources[w,mode]=F.generate(t,index,w,mode);timing['source_'+mode+'_w'+str(w)]+=time.monotonic()-c;sf.write(canon(sources[w,mode])+'\n')
    s=sources[w,mode];arm=machine+('_F4' if mode=='F4' else '')+'_w'+str(w)
    if machine=='K0_LOW':
     k=W762.get_low(index)
     if not any(a['trial']==t for a in low_assignments):low_assignments.append(dict(trial=t,index=index,language=s['language'],saved_trial=W762.low_keys()[s['language']][index//2]['saved_trial'],key_hash=digest(k)))
    else:k=keys[t]['keys'][machine]
    c=time.monotonic();q=W762.packet(s,k,arm,stage);timing['codec']+=time.monotonic()-c;c=time.monotonic();r=W762.measured(q);timing['counter']+=time.monotonic()-c;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
    if index<null_n and arm in ['K0_F4_w2','R_6_3_F4_w2']:
     c=time.monotonic();qn=W762.null_packet(q);timing['null_channel']+=time.monotonic()-c;c=time.monotonic();rn=W762.measured(qn);timing['counter_null']+=time.monotonic()-c;pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');counts[rn['id']]+=1
   if (index+1)%32==0:
    pf.flush();rf.flush();sf.flush();clock(stage+'_progress',trials=index+1,seconds=time.monotonic()-started,counts=dict(counts))
 elapsed=time.monotonic()-started;save(stage.upper()+'_TIMING.json',dict(n=n,null_n=null_n,report_n=report_n,low_n=low_n,low_unfenced_n=low_unfenced_n,seconds=elapsed,timing=dict(timing),counts=dict(counts)));save(stage.upper()+'_LOW_ASSIGNMENTS.json',dict(assignments=low_assignments))
 rs=list(rows(folder/'rows.jsonl'));V.validate(rs,stage)
 if stage=='main':
  expected={'K0_F4_w2':n,'R_6_3_F4_w2':n,'K0_F4_w2_NULL':null_n,'R_6_3_F4_w2_NULL':null_n}
  if report_n:
   for arm in ['K0_F4_w1','K0_F4_w3','R_6_3_F4_w3']:expected[arm]=report_n
  if low_n:expected['K0_LOW_F4_w2']=low_n
  if low_unfenced_n:expected['K0_LOW_w2']=low_unfenced_n
  s=state();repairs=read(D/'REPAIRS.json');cc=read(D/'CONTROL_CHECKLIST.json')['controls']
  s.update(complete=dict(collections.Counter(r['id'] for r in rs))==expected and n>=2560,controls_done=all(x['status']=='DONE' and (D/x['receipt']).exists() for x in cc),logic_repairs=repairs['logic_repairs'],no_value_repairs=repairs['no_value_repairs'],formatting_repairs=repairs['formatting_repairs']);seal(s)
  save('MEASURED_COMPLETION.json',dict(expected=expected,actual=dict(collections.Counter(r['id'] for r in rs)),state=s,before_first_real_finalization=True))
 z=V.tables(rs);save(stage.upper()+'_TABLES.json',z);(D/(stage.upper()+'_TABLES.md')).write_text(V.renderer(z,'PILOT_DESCRIPTIVE' if stage=='pilot' else V.finalizer(z)))
 clock(stage+'_draws_complete',seconds=elapsed,counts=dict(counts));return rs,z
def freeze():
 # Called immediately before the first cohort, after every consumer is built.
 s=state();assert s['controls_done'];check=read(D/'CONTROL_CHECKLIST.json');assert all(c['status']=='DONE' and (D/c['receipt']).exists() for c in check['controls'])
 repairs=read(D/'REPAIRS.json');s.update(complete=False,logic_repairs=repairs['logic_repairs'],no_value_repairs=repairs['no_value_repairs'],formatting_repairs=repairs['formatting_repairs']);seal(s)
 save('SCIENCE_FREEZE.json',dict(code={p.name:sha(p) for p in D.iterdir() if p.suffix in ('.py','.cpp')},native_watchdog_sha256=sha(G/'watch762'),protocol_sha256=sha(D/'PROTOCOL.json'),inherited_pins=read(D/'INHERITED_PINS.json'),checklist_hash=digest(check),clock=clock('before_first_cohort'),no_cohort_yet=True))
def pilot():
 clock('stage2_start');freeze();rs,z=run('pilot',256,762100000,64)
 e=z['groups']['K0_F4_w2/all']['events']['joint_bin12'];kill=e['exact95'][1]<.15;s=state();s['pilot_kill']=kill;s['complete']=kill;seal(s)
 save('PILOT_KILL.json',dict(joint=e,kill=kill,rule='two-sided exact95 upper<.15'))
 tt=read(D/'PILOT_TIMING.json')['timing'];p=read(D/'POWER.json');n=p['primary'];alloc=dict(n=n,null_n=1024,report_n=768,low_n=1024,low_unfenced_n=1024,shrink=[])
 # Source and codec/counter times normalized independently; report-only source
 # cost conservatively uses the measured F4w2 time for w1,w3 and unfenced.
 def forecast(a):
  source_rate=tt['source_F4_w2']/256;orig=2*a['n']+3*a['report_n']+a['low_n']+a['low_unfenced_n'];src=a['n']+2*a['report_n']+a['low_unfenced_n']
  return dict(source=src*source_rate,codec=orig*tt['codec']/512,counter=orig*tt['counter']/512,null_channel=2*a['null_n']*tt['null_channel']/128,counter_null=2*a['null_n']*tt['counter_null']/128)
 changes=[dict(low_unfenced_n=0),dict(report_n=0,low_n=0),dict(n=2560,null_n=768)]
 for change in [None]+changes:
  if change:alloc.update(change);alloc['shrink'].append(change)
  components=forecast(alloc);double=2*sum(components.values())
  if double<=4500:break
 alloc.update(component_forecast=components,forecast_doubled_seconds=double,kill=kill)
 # Power must cover any time-shrunk primary; never run an allocation that misses.
 if alloc['n']!=n or alloc['null_n']!=1024:
  import controls762 as T
  old=state();passed=T.power(alloc['n'],alloc['null_n']);old['powered']=passed;seal(old);alloc['allocation_power_receipt']='POWER_'+str(alloc['n'])+'.json'
 save('MAIN_ALLOCATION.json',alloc);clock('stage2_complete',kill=kill,forecast_doubled_seconds=double,allocation=alloc)
def main():
 clock('stage3_start');a=read(D/'MAIN_ALLOCATION.json')
 if a['kill'] or not state()['powered']:
  save('MAIN_STATUS.json',dict(status='NOT_RUN',reason='pilot kill' if a['kill'] else 'UNPOWERED'));clock('stage3_not_run');return
 rs,z=run('main',a['n'],762200000,a['null_n'],a['report_n'],a['low_n'],a['low_unfenced_n']);save('FINAL_LABEL.json',dict(label=V.finalizer(z)));clock('stage3_complete',label=V.finalizer(z))
