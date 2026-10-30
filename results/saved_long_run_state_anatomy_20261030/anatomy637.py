import json, pathlib, itertools, collections, time, datetime, hashlib, sys
from consumer637 import write_report, checked_report
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=pathlib.Path(__file__).resolve().parent; G=OUT/'generated'; G.mkdir(exist_ok=True)
ROLES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
PATHS={'597':ROOT/'results/qt_locked_cells_independent_replication_20261030/generated/main/packets.jsonl','598':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main/packets.jsonl')}
def packets(study):
 with PATHS[study].open() as f:
  for line in f: yield json.loads(line)
def stamp(stage,**v):
 with (G/'checkpoints.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic(),**v})+'\n')
def bounds(a,b):
 n=min(len(a),len(b));d=0
 while d<n and a[d]==b[d]:d+=1
 return (d,min(n,d+65)) if d>0 and d<n else None
def scan(a,b,mutant=None):
 z=bounds(a,b)
 if not z:return []
 d,end=z; i=d+(2 if mutant=='lag_shift' else 1); out=[]
 while i<end:
  if a[i]!=b[i]:i+=1;continue
  start=i
  while i<end and a[i]==b[i]:i+=1
  out.append((start,i-1))
 return out
def scan2(a,b):
 z=bounds(a,b)
 if not z:return []
 d,e=z; bits=[a[i]==b[i] for i in range(d+1,e)];return [(d+1+i,d+j) for i,j in ((i,next((j for j in range(i,len(bits)) if not bits[j]),len(bits))) for i in range(len(bits)) if bits[i] and (i==0 or not bits[i-1]))]
def allruns(p,scanner=scan,minimum=11):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  for a,b in scanner(p['S'][i],p['S'][j]):
   if b-a+1>=minimum: out.append({'study':p['_study'],'trial':p['trial'],'family':p['id'],'language':p['language'],'pair':[ROLES[i],ROLES[j]],'indices':[i,j],'fork':bounds(p['S'][i],p['S'][j])[0],'start':a,'end':b,'length':b-a+1})
 return out
# Pull-deck route. State is pre-emission. Every body starts from the same key.
def forward(k,source,mutant=None):
 D=k['deck'][:]; q=[None]*k['d']; h=[]; last=None; result=[]; A=len(k['read'])
 for letter in source:
  shift=0 if k['kind']=='K0' else sum(h) if k['kind']=='LF4' else sum(x+1 for x in q if x is not None)
  if mutant=='history' and k['kind']=='LF4': shift=0
  sites=[k['read'][(shift-a if k['kind']=='LF4' else shift+a)%A] for a in range(A)]
  faces=[D[s] for s in sites]; gi=faces.index(last) if k['guard'] and last in faces else -1
  effective=k['spare'] if gi==letter and mutant!='guard' else sites[letter]; c=D[effective]
  old=q[0] if k['kind']=='QT' else letter
  if mutant=='immediate' and k['kind']=='QT':old=letter
  move=k['S'] if old is None else k['actions'][old]
  result.append({'deck':D[:],'queue':q[:],'history':h[:],'last':last,'source':letter,'reader':sites[letter],'effective':effective,'guard_index':gi,'output':c,'committed':old})
  D=([D[move[i]] for i in range(len(D))] if mutant!='composition' else [move[D[i]] for i in range(len(D))])
  if k['kind']=='QT':q=q[1:]+[letter]
  if k['kind']=='LF4':h=(h+[letter])[-3:]
  last=c
 return result
# Inverse-location route: represent each label's physical location, update via inverse pull.
def inverse(k,source):
 loc=[0]*len(k['deck'])
 for site,label in enumerate(k['deck']):loc[label]=site
 q=[None]*k['d'];h=[];last=None; out=[]; A=len(k['read'])
 for a in source:
  shift=0 if k['kind']=='K0' else sum(h) if k['kind']=='LF4' else sum(x+1 for x in q if x is not None)
  sites=[k['read'][(shift-i if k['kind']=='LF4' else shift+i)%A] for i in range(A)]
  inv={site:label for label,site in enumerate(loc)}; j=next((i for i,s in enumerate(sites) if inv[s]==last),-1) if k['guard'] else -1
  eff=k['spare'] if j==a else sites[a]; c=inv[eff];old=q[0] if k['kind']=='QT' else a
  out.append({'deck':[inv[i] for i in range(len(loc))],'queue':q[:],'history':h[:],'last':last,'source':a,'reader':sites[a],'effective':eff,'guard_index':j,'output':c,'committed':old})
  pull=k['S'] if old is None else k['actions'][old]; back=[0]*len(pull)
  for site,previous_site in enumerate(pull):back[previous_site]=site
  loc=[back[x] for x in loc]
  if k['kind']=='QT':q=q[1:]+[a]
  if k['kind']=='LF4':h=(h+[a])[-3:]
  last=c
 return out
def check(p,route=forward):
 for source,cipher in zip(p['pt'],p['S']):
  t=route(p['key'],source)
  if [x['output'] for x in t]!=cipher: return False
 return True
def report(status, rows, note=''):
 cells=[{'study':s,'family':f,'language':l,'pair':[ROLES[i],ROLES[j]],'count':sum(r['study']==s and r['family']==f and r['language']==l and r['indices']==[i,j] for r in rows)} for s,fs in [('597',['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']),('598',['K0','LF4_TC6'])] for f in fs for l in ['en','fi'] for i,j in itertools.combinations(range(9),2)]
 return {'status':status,'note':note,'runs':rows,'cells':cells}
def controls():
 fixtures=[]
 for n in [10,11,12,13,14]:
  a=[0]*80;b=[0,1,1]+[0]*n+[1]* (77-n); fixtures.append((a,b,[(3,2+n)]))
 a=[0]*70;b=[0,1]+[0]*64+[1]*4;fixtures.append((a,b,[(2,65)]))
 a=[0]*8;b=[0,1,1,1,0,0,0,0];fixtures.append((a,b,[(4,7)]))
 fixtures.extend([([0]*10,[0]*10,[]),([0,1]+[0]*8,[0,2]+[1]*8,[]),([0]*9,[1]*9,[])])
 for a,b,e in fixtures:assert scan(a,b)==scan2(a,b)==e,(a,b,e,scan(a,b),scan2(a,b))
 # Mutation runs through the same scanner/checker, not a modified expected result.
 a=[0]*20;b=[0,1]+[0]*11+[1]*7;assert scan(a,b,'lag_shift')!=scan2(a,b)
 # Joining two pair streams improperly fabricates an eleven-run.
 a1=[0,1]+[0]*6;b1=[0,2]+[0]*6;a2=[0,1]+[0]*5;b2=[0,2]+[0]*5
 correct=scan(a1,b1)+scan(a2,b2); joined=scan(a1[:2]+a1[2:]+a2[2:],b1[:2]+b1[2:]+b2[2:]); assert not any(y-x+1>=11 for x,y in correct) and any(y-x+1>=11 for x,y in joined)
 sample=next(x for x in packets('598') if x['trial']==598100202 and x['id']=='LF4_TC6'); qt=next(x for x in packets('597') if x['id']=='QT_TC6_2')
 for p in [sample,qt]:assert check(p) and check(p,inverse) and all(forward(p['key'],s)==inverse(p['key'],s) for s in p['pt'])
 failures={}
 for m,p in [('history',sample),('guard',sample),('immediate',qt),('composition',sample)]:
  diff=sum(x['output']!=v for s,c in zip(p['pt'],p['S']) for x,v in zip(forward(p['key'],s,m),c));failures[m]=diff;assert diff>0
 # Tiny keyed machines distinguish equal decks from complete state, and differing reader sites from output equality.
 toy={'deck':[0,1,2],'read':[0,1],'d':1,'kind':'QT','guard':False,'spare':2,'S':[0,1,2],'actions':[[0,1,2],[0,1,2]]}
 left=forward(toy,[0,0]);right=forward(toy,[1,0]);assert left[1]['deck']==right[1]['deck'] and left[1]['queue']!=right[1]['queue']
 other={**toy,'deck':[1,0,2]}; x=forward(toy,[0])[0];y=forward(other,[1])[0];assert x['reader']!=y['reader'] and x['output']==y['output']
 fixture=G/'report_fixture'; fixture.mkdir(exist_ok=True); empty=fixture/'empty.json';empty.write_text('[]')
  # The actual report consumer is run for each status, including its missing-file branch.
 for status in ['EMPTY','PASS','DISCREPANCY','MISSING_INPUT','FAILED_CONTROL','BUDGET_STOP']:
  raw=fixture/('positive.json' if status in ['PASS','DISCREPANCY'] else 'empty.json');p=sample.copy();p['_study']='598'
  if status!='MISSING_INPUT':raw.write_text(json.dumps([trace_run(p,allruns(p)[0])] if status in ['PASS','DISCREPANCY'] else []))
  r=checked_report(fixture/status,fixture/'absent.json' if status=='MISSING_INPUT' else raw, expected=[(999,1000)] if status=='DISCREPANCY' else None,control_ok=status!='FAILED_CONTROL',budget_ok=status!='BUDGET_STOP')
  assert json.loads((fixture/status/'report.json').read_text())['status']==status
 return {'scanner_fixtures':len(fixtures),'fault_differences':failures,'scanner_lag_fault':'rejected','cross_pair_fault':'rejected','report_statuses':['EMPTY','PASS','DISCREPANCY','MISSING_INPUT','FAILED_CONTROL','BUDGET_STOP'],'witness_598100202':'physical forward and inverse pass'}
def trace_run(p,r):
 a,b=r['indices']; t=forward(p['key'],p['pt'][a]);u=forward(p['key'],p['pt'][b]);v=inverse(p['key'],p['pt'][a]);w=inverse(p['key'],p['pt'][b]);assert t==v and u==w
 d=r['fork']; pf=next((i for i,(x,y) in enumerate(zip(p['pt'][a],p['pt'][b])) if x!=y),None);end=min(len(t),len(u));ticks=[]
 for i in range(max(0,r['start']-1),min(end,r['end']+2)):
  x,y=t[i],u[i]; inv={v:k for k,v in enumerate(x['deck'])}; relative=[inv[z] for z in y['deck']]; fixed=[j for j,z in enumerate(relative) if j==z]; equation=relative[y['effective']]==x['effective'];assert equation==(x['output']==y['output']);assert x['output']==p['S'][a][i] and y['output']==p['S'][b][i]
  ticks.append({'position':i,'lag':i-d,'source_equal':x['source']==y['source'],'left':{k:z for k,z in x.items() if k!='deck'},'right':{k:z for k,z in y.items() if k!='deck'},'relative_deck':relative,'fixed_sites':fixed,'equality_equation':equation,'decks_equal':x['deck']==y['deck'],'queue_history_equal':x['queue']==y['queue'] and x['history']==y['history'],'full_state_equal':all(x[k]==y[k] for k in ['deck','queue','history','last'])})
 equal=[i for i in range(r['start'],r['end']+1) if p['pt'][a][i]==p['pt'][b][i]]
 shared_start=r['start']
 while shared_start>0 and p['pt'][a][shared_start-1]==p['pt'][b][shared_start-1]:shared_start-=1
 extent=r['start']
 while extent<end and p['pt'][a][extent]==p['pt'][b][extent]: extent+=1
 after=[{'position':i,'decks_equal':t[i]['deck']==u[i]['deck'],'queue_history_equal':t[i]['queue']==u[i]['queue'] and t[i]['history']==u[i]['history'],'full_state_equal':all(t[i][k]==u[i][k] for k in ['deck','queue','history','last'])} for i in range(r['end']+1,end)]
 return {**r,'plaintext_fork':pf,'ciphertext_fork':d,'shared_source_extent_from_run_start':extent-r['start'],'shared_source_interval':[shared_start,extent-1],'source_equal_ticks':len(equal),'source_different_ticks':r['length']-len(equal),'ticks':ticks,'after_run':after}
def runpilot():
 start=time.monotonic();rows=[]; inspected=0; fault_counts={'history':0,'guard':0,'immediate':0,'composition':0}
 for study in ['597','598']:
  ps=list(packets(study)); trials=list(dict.fromkeys(x['trial'] for x in ps))[:4]
  for p in ps:
   if p['trial'] not in trials:continue
   p['_study']=study;assert check(p) and check(p,inverse)
   for fault in fault_counts:
    if (fault in ('history','guard') and p['key']['kind']=='LF4') or (fault=='immediate' and p['key']['kind']=='QT') or fault=='composition':
     faulty=forward(p['key'],p['pt'][0],fault);fault_counts[fault]+=sum(z['output']!=c for z,c in zip(faulty,p['S'][0]))
   a=allruns(p,minimum=1);b=allruns(p,scan2,minimum=1);assert a==b; rows += [r for r in a if r['length']>=11]; inspected+=1
   for r in a:
    if r['length']>=11:trace_run(p,r)
 witness=next(x for x in packets('598') if x['trial']==598100202 and x['id']=='LF4_TC6');witness['_study']='598'; rr=allruns(witness);assert any(r['length']==14 for r in rr)
 tracestart=time.monotonic(); raw=[trace_run(witness,r) for r in rr]; pair_seconds=(time.monotonic()-tracestart)/len(rr)
 rawpath=G/'pilot_raw.json';rawpath.write_text(json.dumps(raw)); one=write_report(G/'pilot_report',rawpath);two=write_report(G/'pilot_rebuild',rawpath);assert one==two and (G/'pilot_report/report.md').read_bytes()==(G/'pilot_rebuild/report.md').read_bytes()
 assert all(v>0 for v in fault_counts.values())
 elapsed=time.monotonic()-start
 # Rehearsal regeneration of four blocks measured in checkpoints, doubled for eight.
 checkpoints=[json.loads(x) for x in (G/'checkpoints.jsonl').read_text().splitlines()]; regen=next(x['seconds'] for x in reversed(checkpoints) if x['stage']=='regeneration_end' and x['blocks']==4)
 forecast=2*elapsed*832/inspected+832*36*pair_seconds+2*regen+1200
 return {'blocks_per_study':4,'carriers':inspected,'pilot_fault_mismatches':fault_counts,'pilot_runs':len(rows),'separate_witness_runs':len(rr),'seconds':elapsed,'worst_pair_seconds':pair_seconds,'four_block_regeneration_seconds':regen,'forecast_seconds':forecast,'forecast_formula':'twice pilot per-carrier path extrapolated to 832 plus 36 pair traces per carrier plus twice four-block regeneration plus 1200s delivery reserve','feasible':forecast<10800-(time.monotonic()-START)}
START=time.monotonic()
if __name__=='__main__':
 stage=sys.argv[1]; stamp(stage+'_start')
 if stage=='controls': result=controls()
 elif stage=='pilot': result=runpilot()
 elif stage=='main':
  rows=[];all_intervals=[];validated=0
  for study in ['597','598']:
   for p in packets(study):
    p['_study']=study;a=allruns(p,minimum=1);b=allruns(p,scan2,minimum=1);assert a==b;all_intervals.extend(a);rows.extend(r for r in a if r['length']>=11);validated+=1
  # Persist all intervals and the complete qualifying list before historical crosschecks.
  (G/'all_intervals.json').write_text(json.dumps(all_intervals)+'\n')
  (G/'intervals.json').write_text(json.dumps(rows,indent=2)+'\n')
  traces=[]
  for study in ['597','598']:
   selected={(r['trial'],r['family']) for r in rows if r['study']==study}
   for p in packets(study):
    if (p['trial'],p['id']) in selected:
     for r in rows:
      if (r['study'],r['trial'],r['family'])==(study,p['trial'],p['id']):traces.append(trace_run(p,r))
  (G/'traces.json').write_text(json.dumps(traces,indent=2)+'\n');result=report('PASS',rows);result['carriers']=validated
 else:raise ValueError(stage)
 (OUT/(stage.upper()+'.json')).write_text(json.dumps(result,indent=2)+'\n');stamp(stage+'_end')
 print(stage,'done')
