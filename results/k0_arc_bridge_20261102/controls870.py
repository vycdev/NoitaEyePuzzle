from study870 import *
def load(stage):
 rr=[];pp=[];ss=[]
 for slot in [0,1]:
  folder=G/stage/f'part{slot}'
  rr+=list(map(json.loads,(folder/'rows.jsonl').open()));pp+=list(map(json.loads,(folder/'packets.jsonl').open()));ss+=list(map(json.loads,(folder/'sources.jsonl').open()))
 return rr,pp,ss
def fixtures():
 groups={a:dict(n=1024,CMm5=5,LATE5=20) for a in PRIMARY}
 groups['I_ARC'].update(CMm5=50,LATE5=300)
 for a in SIDE:groups[a].update(CMm5=30,LATE5=200)
 base=dict(selected=SIDE[0],best_other='I_ARC',groups=groups,pairs={},Omega={a:.5 for a in SIDE})
 for a in SIDE:
  for b in [a.replace('K0Q','K0P'),a+'_NULL']:base['pairs'][a+':'+b]={e:dict(p=.0001,p_reverse=.99,n=512) for e in ['CMm5','LATE5']}
 out=[]
 for label in LABELS:
  z=copy.deepcopy(base);state={}
  if label in LABELS[:4]:state[{LABELS[0]:'controls',LABELS[1]:'complete',LABELS[2]:'powered',LABELS[3]:'built'}[label]]=False
  elif label in ['K0_CANNOT','TEXT_ONLY','BRIDGE_MIXED']:
   for a in SIDE:z['groups'][a].update(CMm5=2,LATE5=5)
   for a in SIDE:z['pairs'][a+':'+a.replace('K0Q','K0P')]['LATE5']['p']=1.
   if label=='K0_CANNOT':z['groups']['K0Q_D3_FIXED_F1L']['LATE5']=200
   elif label=='TEXT_ONLY':z['groups'][SIDE_SB]['LATE5']=200
  actual=decide(z,**state);assert actual==label,(actual,label);assert json.loads(render(dict(label=actual)))['label']==label
  out.append(dict(expected=label,actual=actual))
 return out
def run():
 checkpoint('controls_before');rs,pp,ss=load('rehearsal');counts={a:8 for a in PRIMARY+[a+'_NULL' for a in PRIMARY]};plans=read(D/'PLANS.json')
 result=finalizer(rs,counts,'rehearsal',plans,pp);assert result['label']!='FAILED_CONTROL',result
 assert json.loads(render(result))==result
 for s in ss:B782.check_source(s,textarm(next(t for t,h in plans.items() if s['plan_hash']==h)))
 by={(r['trial'],r['id']):r for r in rs}
 for p in pp:
  recount(p,by[p['trial'],p['id']])
  if not p['control']:
   for b,c in zip(p['pt'],p['S']):assert decode(c,p['key'])[0]==b
 faults=[]
 def attempt(name,rr,ps):
  z=finalizer(rr,counts,'rehearsal',plans,ps);assert z['label']=='FAILED_CONTROL',(name,z)
  assert json.loads(render(z))['label']=='FAILED_CONTROL';faults.append(dict(name=name,label=z['label'],reason=z['reason']))
 def rehash(p):
  p['key_hash']=digest(p['key']);p['packet_hash']=digest([p['trial'],p['id'],p['stage'],p['key_hash'],p['source_hash'],p['S']])
 def sync_null_ancestry(rr,ps,parent):
  j=next(i for i,p in enumerate(ps) if p['trial']==parent['trial'] and p['id']==parent['id']+'_NULL')
  pn=ps[j];pn['parent_hash']=parent['packet_hash'];pn['packet_hash']=digest([pn['trial'],pn['id'],pn['stage'],pn['parent_hash'],pn['S']]);rr[j]=measure870(pn)
 ix=next(i for i,p in enumerate(pp) if p['id']==SIDE[0])
 for name in ['P outside W','support chosen by outcome']:
  rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);p=ps[ix]
  if name=='P outside W':p['key']['dial']['WF'].remove(p['key']['dial']['P'][0])
  else:p['key']['dial']['outcome_selected']=True
  rehash(p);rr[ix]=measure870(p);sync_null_ancestry(rr,ps,p);attempt(name,rr,ps)
 rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);j=next(i for i,p in enumerate(pp) if p['id']==SIDE[0]+'_NULL');other=next(p for p in pp if p['trial']==pp[j]['trial'] and p['id']==SIDE[1])
 wrong=null870(other);wrong['id']=SIDE[0]+'_NULL';wrong['text_kind']='F1L';wrong['plan_hash']=plans['F1L'];rr[j]=measure870(wrong);ps[j]=wrong;attempt('null matched to wrong machine',rr,ps)
 rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);p=ps[ix];s=next(s for s in ss if s['trial']==p['trial'] and s['plan_hash']==plans['FSL']);wrong=packet870(s,p['key'],p['id'],'rehearsal');rr[ix]=measure870(wrong);ps[ix]=wrong;attempt('wrong text',rr,ps)
 rr=copy.deepcopy(rs);ps=copy.deepcopy(pp);j=next(i for i,p in enumerate(pp) if p['id']=='K0Q_D3_FIXED_F1L');ps[j]['key']['d']=2;rehash(ps[j]);rr[j]=measure870(ps[j]);sync_null_ancestry(rr,ps,ps[j]);attempt('delay off by one',rr,ps)
 rr=copy.deepcopy(rs);rr[ix]['closure_status']='AT_LEAST';attempt('capped closure counter flagged',rr,pp)
 rr=copy.deepcopy(rs);rr[ix]['closures']=max(0,rr[ix]['closures']-1);attempt('silent closure cap reported exact',rr,pp)
 ff=fixtures()
 from report870 import build,render_tables
 tab=build('rehearsal',require_null=False);report=render_tables(tab);assert result['label'] in report
 (G/'tables/rehearsal.md').write_text(report)
 write(D/'CONTROLS.json',dict(passed=True,packets=len(pp),per_cell=8,independent_decoder=True,independent_detector=True,source_checks=len(ss),faults=faults,labels=ff,full_path_label=result['label'],real_report_roundtrip=True,author='Same author for new sampler/decoder/orchestration; existing784 detector independently authored.'))
 write(D/'RULE_FREEZE.json',dict(utc=utc(),protocol_sha256=filehash(D/'PROTOCOL.json'),code={p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cjs','.cpp']}))
 checkpoint('controls_complete',packets=len(pp),faults=len(faults))
if __name__=='__main__':run()
