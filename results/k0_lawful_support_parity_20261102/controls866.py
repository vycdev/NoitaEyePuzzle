from adapter866 import *
from law866 import audit
from decoder866 import decode
from decision866 import *
def load(stage):
 rows=[];packets=[];sources=[]
 for slot in [0,1]:
  folder=G/stage/f'part{slot}'
  for name,target in [('rows',rows),('packets',packets),('sources',sources)]:target.extend(map(json.loads,(folder/(name+'.jsonl')).open()))
 return rows,packets,sources
def recount(p,r):
 z=IN.graph(p['S'])|IN.returns(p['S']);ff=FLOOR.floors(p['S'])
 if not z['component_sizes']:z['largest']=0
 for f in ['S2','E8','bins','R','J','M','largest','n5','component_sizes','passages','Omega','gap_counts','gaps64','gaps_total64','doubles']:assert z[f]==r[f],(p['id'],p['trial'],f,z[f],r[f])
 for f in ['extras','noncommuting','triangle_agreements','triangle_failures','closures','closures_m','MF']:assert ff[f]==r[f],(p['id'],p['trial'],f,ff[f],r[f])
 return True
def fixtures():
 # Serialized primitive boundary fixtures exercise the real first-match rule.
 # Physical packets separately traverse the complete finalizer above and below.
 base=dict(K='K0P_F1L',corner_counts={'K0P_F1L':20,'K0P_FSL':10},Omega={'K0P_F1L':.5,'K0P_FSL':.5},pairs={})
 for a in NULL_PARENTS:
  for b in [a.replace('K0P','K0'),a+'_NULL','I_ARC']:
   base['pairs'][a+':'+b]={e:dict(p=.0001,p_reverse=.9999) for e in ['CMm5','LATE5']}
 out=[]
 for target in LABELS:
  z=copy.deepcopy(base);state={}
  if target=='FAILED_CONTROL':state['controls']=False
  elif target=='INCOMPLETE':state['complete']=False
  elif target=='UNPOWERED':state['powered']=False
  elif target=='NOT_BUILT':state['built']=False
  elif target=='K0P_MISSES':z['pairs']['K0P_F1L:K0_F1L']['LATE5']['p']=1.
  elif target=='K0P_LATE_ONLY':z['pairs']['K0P_F1L:K0_F1L']['CMm5']['p']=1.
  elif target=='K0P_MIXED':z['pairs']['K0P_F1L:I_ARC']['LATE5']['p_reverse']=.001
  path=G/'fixtures'/(target+'.json');write(path,dict(z=z,state=state));v=read(path);actual=decide(v['z'],**v['state']);assert actual==target,(target,actual)
  assert json.loads(render(dict(label=actual,primitives=v['z'])))['label']==target
  out.append(dict(expected=target,actual=actual,sha256=filehash(path)))
 # First-match precedence, exact strict thresholds and both sides of Omega.
 z=copy.deepcopy(base);assert decide(z,controls=False,complete=False,powered=False,built=False)=='FAILED_CONTROL'
 z['Omega']['K0P_F1L']=.02;assert decide(z)=='K0P_MIXED'
 z['Omega']['K0P_F1L']=.020001;assert decide(z)=='K0P_JOINS'
 z['pairs']['K0P_F1L:K0_F1L']['LATE5']['p']=.002;assert decide(z)=='K0P_MISSES'
 return out
def main():
 checkpoint('controls_before');rs,pp,ss=load('rehearsal');counts={a:8 for a in PRIMARY+REPORT+[p+'_NULL' for p in NULL_PARENTS]}
 plans={kind(a):digest(B782.plan782(sourcearm(a))) for a in PRIMARY};write(D/'PLANS.json',plans)
 result=finalizer(rs,counts,'rehearsal',plans,pp);assert result['label']!='FAILED_CONTROL';assert json.loads(render(result))==result
 by={(r['trial'],r['id']):r for r in rs};checks=[]
 for p in pp:
  r=by[p['trial'],p['id']];recount(p,r)
  if not p['control']:
   for body,cipher in zip(p['pt'],p['S']):assert decode(cipher,p['key'])[0]==body
  checks.append(dict(trial=p['trial'],id=p['id'],independent_detector=True,independent_decode=not p['control']))
 # Each fault is fed to the actual packet-aware finalizer and rendered label.
 faults=[]
 def attempt(name,rr,ps):
  out=finalizer(rr,counts,'rehearsal',plans,ps);assert out['label']=='FAILED_CONTROL',(name,out)
  assert json.loads(render(out))['label']=='FAILED_CONTROL';faults.append(dict(name=name,final_label=out['label'],reason=out['reason']))
 def replace_packet(rr,ps,index,p):
  rr[index]=measure(p);ps[index]=p
 def rehash(p):
  p['key_hash']=digest(p['key']);p['packet_hash']=digest([p['trial'],p['id'],p['stage'],p['key_hash'],p['source_hash'],p['S']])
 ix=next(i for i,p in enumerate(pp) if p['id']=='K0P_F1L')
 for name in ['WF missing mandatory P','support chosen by outcome']:
  rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);p=ps[ix]
  if name.startswith('WF'):p['key']['dial']['WF'].remove(p['key']['dial']['P'][0])
  else:p['key']['dial']['outcome_selected']=True
  rehash(p);replace_packet(rr,ps,ix,p);attempt(name,rr,ps)
 rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);j=next(i for i,p in enumerate(pp) if p['id']=='K0P_F1L_NULL');other=next(p for p in pp if p['trial']==pp[j]['trial'] and p['id']=='K0P_FSL')
 wrong=null(other);wrong['id']='K0P_F1L_NULL';wrong['text_kind']='F1L';wrong['plan_hash']=plans['F1L'];replace_packet(rr,ps,j,wrong);attempt('null matched to wrong machine',rr,ps)
 rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);old=pp[ix];s=next(s for s in ss if s['trial']==old['trial'] and s['plan_hash']==plans['FSL']);wrong=packet(s,old['key'],old['id'],'rehearsal');replace_packet(rr,ps,ix,wrong);attempt('K0P given wrong 782 text',rr,ps)
 rr=copy.deepcopy(rs);gc=rr[ix]['gap_counts'];rr[ix]['Omega']=sum(gc[::2])/sum(gc);attempt('off by one in Omega',rr,pp)
 # A dropped row, graph-rank alias and data-stage pooling are cheap additional checks.
 attempt('dropped paired row',rs[1:],pp[1:])
 rr=copy.deepcopy(rs);rr[ix]['M']=rr[ix]['R']-rr[ix]['J'];attempt('graph rank substituted for merged M',rr,pp)
 rr=copy.deepcopy(rs);rr[ix]['stage']='pilot';attempt('pilot pooled into main',rr,pp)
 z=primitive(rs);z2=primitive([r for r in rs if r['id'] not in REPORT]);assert z==z2,'report-only entered decision'
 f=fixtures();write(D/'CONTROLS.json',dict(passed=True,counts=counts,physical_checks=checks,full_path_label=result['label'],faults=faults,label_fixtures=f,before_pilot=True,before_main=True,report_only_excluded=True,decoder='decoder866.py inverse face locations',detector='separately written independent784.py/cpp and independent_floors784.py reused',shared_author='866 decoder/audits and orchestration have same author; no blind-author claim'))
 write(D/'RULE_FREEZE.json',dict(utc=utc(),protocol_sha256=filehash(D/'PROTOCOL.json'),code={p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cjs']},controls_sha256=filehash(D/'CONTROLS.json')))
 checkpoint('controls_complete',packets=len(pp),faults=len(faults),labels=len(f))
if __name__=='__main__':main()
