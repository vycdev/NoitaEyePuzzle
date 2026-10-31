"""Serial fixed-law cohorts; source pairing within dials, key pairing across dials."""
from base766 import *
import reduce766 as V
LOW=None

def low_keys():
 global LOW
 if LOW is not None:return LOW
 z={'en':[],'fi':[]}
 for q in rows(SAVED751/'packets.jsonl'):
  if q['id']=='K0_LOW'and not q['control']:z[q['language']].append(dict(saved_trial=q['trial'],key=q['key']))
 assert all(len(v)>=512 for v in z.values());LOW=z;return z

def specs(i,a):
 out=list(PRIMARY)
 for k,n in a.get('report',{}).items():
  if i<n:out.append(k)
 return out

def run(stage,n,base,a):
 clock(stage+'_before_draws',n=n,allocation=a);native();folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'packets.jsonl').exists();kk=keys([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(n)],folder/'keys');timer=collections.Counter();counts=collections.Counter();start=time.monotonic();lowassign=[]
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  for i in range(n):
   t=base+i;ss={}
   for arm in specs(i,a):
    machine,w,mode=SPECS[arm];dial=arm.split('_')[-1]
    if dial not in ss:
     c=time.monotonic();ss[dial]=make_source(t,i,dial);timer['source_'+dial]+=time.monotonic()-c;sf.write(canon(ss[dial])+'\n')
    s=ss[dial]
    if machine=='K0_LOW':
     k=low_keys()[s['language']][i//2]['key'];lowassign.append(dict(trial=t,id=arm,index=i,saved_trial=low_keys()[s['language']][i//2]['saved_trial'],key_hash=digest(k)))
    elif machine=='TWIN41_R6C3':k=ODD.make_key(machine,kk[t]['keys']['R_6_3'],t)
    else:k=kk[t]['keys'][machine]
    c=time.monotonic();q=packet(s,k,arm,stage);timer['codec']+=time.monotonic()-c;c=time.monotonic();r=measured(q);timer['counter']+=time.monotonic()-c;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
    if i<a.get('nulls',{}).get(arm,0):
     c=time.monotonic();qn=null_packet(q);timer['null_channel']+=time.monotonic()-c;c=time.monotonic();rn=measured(qn);timer['null_counter']+=time.monotonic()-c;pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');counts[rn['id']]+=1
   if(i+1)%32==0:pf.flush();rf.flush();sf.flush();clock(stage+'_progress',trials=i+1,seconds=time.monotonic()-start,counts=dict(counts))
 elapsed=time.monotonic()-start;save(stage.upper()+'_TIMING.json',dict(n=n,seconds=elapsed,components=dict(timer),counts=dict(counts)));save(stage.upper()+'_LOW_ASSIGNMENTS.json',dict(assignments=lowassign));rs=list(rows(folder/'rows.jsonl'));V.validate(rs,stage);z=V.tables(rs,stage);save(stage.upper()+'_TABLES.json',z);(D/(stage.upper()+'_TABLES.md')).write_text(V.renderer(z,'PILOT_DESCRIPTIVE'if stage=='pilot'else'MEASURED_PENDING_VALIDATION'));clock(stage+'_draws_complete',seconds=elapsed,counts=dict(counts));return rs,z

def pilot():
 clock('stage2_start');assert state()['controls_done'];assert all(c['status']=='DONE'and(D/c['receipt']).exists()for c in read(D/'CONTROL_CHECKLIST.json')['controls']);save('PRECOHORT_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cpp','.cjs']},ledger_sha256=sha(D/'CONTROL_LEDGER.json'),checklist_sha256=sha(D/'CONTROL_CHECKLIST.json'),before_first_cohort=True))
 rs,z=run('pilot',256,766100000,dict(nulls={'R_6_3_W2':64},report={}))
 saved=read(D/'SAVED_COUNTS.json')['cells']['759']['K0_w1'];targets={'R_6_3_W2':{'S2':(57,4),'largest':(16,6)},'K0_W2':{'S2':(64,4),'largest':(40,8)},'K0_F1':{'S2':(36,3),'largest':(13,4)},'K0_W1':{'S2':(saved['S2']['median'],4),'largest':(saved['largest']['median'],4)}};checks=[]
 for arm,fs in targets.items():
  for f,(target,tol)in fs.items():
   actual=z['groups'][arm+'/all']['scalar'][f]['median'];checks.append(dict(arm=arm,field=f,target=target,tolerance=tol,actual=actual,pass_check=abs(actual-target)<=tol))
 passed=all(x['pass_check']for x in checks);save('PILOT_GATE.json',dict(passed=passed,checks=checks,no_rare_count_gate=True))
 if not passed:
  s=state();s['failed_control']=True;seal(s);save('MAIN_STATUS.json',dict(status='NOT_RUN',reason='pilot reproduction miss: pipeline diagnosis required before further draw'));clock('stage2_complete',pilot_pass=False);return
 tt=read(D/'PILOT_TIMING.json')['components'];n=read(D/'POWER.json')['primary'];alloc=dict(n=n,nulls={'R_6_3_W2':n//2,'K0_W1':n,'K0_F1':n},report=read(D/'PROTOCOL.json')['report_only'],shrink=[])
 def forecast(a):
  orig=4*a['n']+sum(a['report'].values());null=sum(a['nulls'].values());out={k:a['n']*tt['source_'+k]/256 for k in['W2','W1','F1']};out.update(codec=orig*tt['codec']/1024,counter=orig*tt['counter']/1024,null_channel=null*tt['null_channel']/64,null_counter=null*tt['null_counter']/64);return out
 for change in[None,'report','primary3584']:
  if change=='report':alloc['report']={k:0 for k in alloc['report']};alloc['shrink'].append('all report-only cells NOT_RUN')
  if change=='primary3584':alloc['n']=3584;alloc['nulls']={'R_6_3_W2':1792,'K0_W1':3584,'K0_F1':3584};alloc['shrink'].append('primary3584/nulls proportional')
  comp=forecast(alloc);doubled=2*sum(comp.values());now=clock('forecast',doubled_seconds=doubled)
  # Remaining work reserves origin15, validation20, delivery25 minutes.
  if doubled<=min(7800,14400-now['awake_seconds']-3600):break
 alloc.update(component_forecast_seconds=comp,forecast_doubled_seconds=doubled)
 if alloc['n']!=n:
  import control766 as T
  old=state();powered=T.power(alloc['n']);old['powered']=powered;seal(old);alloc['power_receipt']='POWER_'+str(alloc['n'])+'.json'
 save('MAIN_ALLOCATION.json',alloc);clock('stage2_complete',pilot_pass=True,allocation=alloc)

def main():
 clock('stage3_start');s=state()
 if s['failed_control']or not s['powered']:save('MAIN_STATUS.json',dict(status='NOT_RUN',reason='FAILED_CONTROL'if s['failed_control']else'UNPOWERED'));clock('stage3_complete',status='NOT_RUN');return
 a=read(D/'MAIN_ALLOCATION.json');rs,z=run('main',a['n'],766200000,a);expected={k:a['n']for k in PRIMARY};expected.update({k+'_NULL':v for k,v in a['nulls'].items()});expected.update({k:v for k,v in a['report'].items()if v});actual=dict(collections.Counter(r['id']for r in rs));assert actual==expected
 repair=read(D/'REPAIRS.json');s=state();s.update(complete=a['n']>=3072 and actual==expected,logic_repairs=repair['logic_repairs'],no_value_repairs=repair['no_value_repairs'],formatting_repairs=repair['formatting_repairs']);seal(s);label=V.finalizer(z['decision']);save('MEASURED_COMPLETION.json',dict(expected=expected,actual=actual,ledger=s,not_fixture_defaults=True));save('FINAL_LABEL.json',dict(label=label,K0_best=V.best(z['decision']),scoreboard_for_lead_review_only={'CLEAN_CONTEXT':[1,-1],'CLEAN_EVEN':[-2,2],'CLEAN_K0_LEADS':[-3,3]}.get(label,[0,0])));(D/'MAIN_TABLES.md').write_text(V.renderer(z,label));clock('stage3_complete',label=label)
