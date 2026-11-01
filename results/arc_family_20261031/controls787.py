print('787_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from decision787 import *
from decoder787 import *
def rows(stage):return [json.loads(l)for slot in [0,1]for l in(G/stage/f'part{slot}'/'rows.jsonl').open()]
BASE=dict(controls_done=True,failed_control=False,complete=True,instrument=True,power_A=True,power_B=True,built={a:True for a in PRIMARY+REPORT},logic_repairs=0,no_value_repairs=0,formatting_repairs=0,source_failure_fraction=0,no_value_fraction=0,cohort_started=False)
def fixture(label):
 template=rows('rehearsal')[0];out=[]
 cells=PRIMARY+[a+'_NULL'for a in NULL_PARENTS]
 for a in cells:
  for j in range(64):
   r=copy.deepcopy(template);pos=a in ['Q4','Q4_WIDE','I_ARC']and j<16
   if label=='Q4_KEEPS'and a=='I_SB3L':pos=j<16
   if label=='Q4_FADES'and a=='K0_F1L':pos=j<16
   if label in ['FRAME_ONLY','ARC_MIXED']and a=='I_ARC':pos=False
   if label=='ARC_MIXED'and a=='Q4':pos=False
   bins=[4,11,17,34,17]if pos else[2,2,10,16,17]
   if label=='Q4_KEEPS'and a=='I_SB3L'and pos:bins=[4,11,30,21,17]
   lag=[]
   for n,k in zip([4,4,8,16,32],bins):lag.extend(k//n+int(v<k%n)for v in range(n))
   ss=[2]*41+[3]*17+[4]*35+[5]*18
   if label=='ARC_LATE_ONLY'and a=='I_ARC':ss=[2]*200
   r.update(id=a,trial=787001000+j,index=j,stage='fixture',book=1400 if j%2==0 else 11940,language='en'if j%2==0 else'fi',slip_q=4 if a.startswith('Q4')else None,component_sizes=ss,R=sum(ss),J=len(ss),M=12,M_graph=sum(ss)-len(ss),merged_windows=12,largest=max(ss),n5=ss.count(5),class_histogram=dict(Counter(map(str,ss))),closures_m=7,passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=lag,bins=bins,event_bins=bins,rank_bins=bins,S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]))
   gc=[(10 if j%2==0 else 14)if v%2==0 else(14 if j%2==0 else 10)for v in range(11)]
   if label=='Q4_MIXED'and a=='Q4':gc=[20 if v%2==0 else 1 for v in range(11)]
   r.update(gap_counts=gc,gaps64=gc+[1]*52,gaps_total64=sum(gc)+52,Omega=sum(gc[1::2])/sum(gc))
   r=RED.regate(r);r['packet_hash']=digest([a,j,'fixture']);r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']])
   if a.endswith('_NULL'):r['parent_hash']=digest([a[:-5],j,'fixture'])
   out.append(r)
 return out,{a:64 for a in cells}
def adapter_validate(rs,counts,stage):
 validate(rs,counts,stage);z=primitive(rs);lab=finalizer(rs,counts,stage);render=renderer(z,lab);assert json.loads(render)['labels']==lab;return lab
def run():
 checkpoint('controls_before');rr=rows('rehearsal');counts={a:8 for a in PRIMARY+REPORT+[a+'_NULL'for a in NULL_PARENTS]};validate(rr,counts,'rehearsal')
 plans={kind(a):digest(B782.plan782(sourcearm(a)))for a in PRIMARY+['K0_W1','R63_W2']};write(D/'PLAN_EXPECTATIONS.json',plans)
 seal(BASE);lab=adapter_validate(rr,counts,'rehearsal');checks=[];n=0
 for slot in [0,1]:
  for l in(G/'rehearsal'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(l);r=next(r for r in rr if(r['trial'],r['id'])==(p['trial'],p['id']))
   if not p['control']:
    for b,c in zip(p['pt'],p['S']):
     assert IN.decode(c,p['key'])==b
     if p['id']in ['Q4_WIDE','I_ARC','Q4_D0']:assert decode_observer(c,p['key'])==b
    z=IN.graph(p['S'])|IN.returns(p['S']);f=FLOOR.floors(p['S'])
    for k in ['S2','E8','bins','R','J','M','largest','n5','passages','Omega','gap_counts']:assert z[k]==r[k],(p['id'],k)
    for k in ['MF','closures','closures_m','noncommuting','triangle_agreements','triangle_failures']:assert f[k]==r[k],(p['id'],k)
    checks.append(dict(id=p['id'],trial=p['trial'],object_hash=digest(p),roundtrip=True,separate_detector=True,separate_floors=True));n+=1
 write(D/'FULL_PATH_REHEARSAL.json',dict(packets_per_cell=8,retired_namespace=787010000,counts=counts,full_chain=True,validation_adapter=True,labels=lab,checks=checks))
 fixtures=[]
 for part,labels in [('A',ALABELS),('B',BLABELS)]:
  for label in labels:
   fs,fc=fixture(label);s=copy.deepcopy(BASE)
   if label=='FAILED_CONTROL':s['failed_control']=True
   if label=='INCOMPLETE':s['complete']=False
   if label=='INSTRUMENT_WEAK':s['instrument']=False
   if label=='UNPOWERED':s['power_'+part]=False
   if label=='NOT_BUILT':s['built']['I_ARC']=False
   p=G/'fixtures'/(part+'_'+label+'.json');write(p,fs);seal(s);actual=adapter_validate(read(p),fc,'fixture');assert actual[part]==label,(part,label,actual)
   fixtures.append(dict(part=part,label=label,actual=actual,rows_hash=digest(fs),counts=fc))
 fs,fc=fixture('Q4_CANDIDATE');s=copy.deepcopy(BASE);s['source_failure_fraction']=.015;seal(s);assert adapter_validate(fs,fc,'fixture')['A']=='Q4_CANDIDATE'
 write(D/'FINALIZER_REHEARSAL.json',dict(fixtures=fixtures,serialized=True,frozen_row_order=PRIMARY+[a+'_NULL'for a in NULL_PARENTS],source_1p5_percent_not_incomplete=True))
 faults=[]
 def caught(name,fn):
  try:fn();ok=False
  except(AssertionError,KeyError,ValueError):ok=True
  assert ok,name;faults.append(dict(consumer=name,rejected=True))
 for name,mut in {
 'q other than4':lambda r:r.update(slip_q=5),
 'legacy graph rank read as M':lambda r:r.update(M=r['R']-r['J']),
 'n5 by class size<=5':lambda r:r.update(n5=sum(x<=5 for x in r['component_sizes'])),
 'Omega swapped odd/even':lambda r:r.update(Omega=sum(r['gap_counts'][::2])/sum(r['gap_counts'])),
 'Omega off-by-one gap':lambda r:r.update(gap_counts=r['gaps64'][1:12]),
 'LATE5 event bins':lambda r:r.update(LATE5=not r['LATE5']),
 'pilot pooled into main':lambda r:r.update(stage='pilot'),
 '784 pooled into main':lambda r:r.update(trial=784200000),
 }.items():
  bad=copy.deepcopy(rr);mut(bad[0]);caught(name,lambda:validate(bad,counts,'rehearsal'))
 bad=copy.deepcopy(rr);next(r for r in bad if r['id']=='Q4_NULL')['parent_hash']='wrong';caught('null matched another machine',lambda:validate(bad,counts,'rehearsal'))
 bad=copy.deepcopy(rr);bad[0]['book']=-1;caught('pairing across trials',lambda:paired(bad,'Q4','K0_F1L','CMm5'))
 caught('one cell drops a retained trial',lambda:validate(rr[1:],counts,'rehearsal'))
 # Real faulty source wrappers and constructor consumers.
 for name,arm,wrongarm in [('K0 given SB3L','K0_F1L','I_SB3L'),('BACK given K0','K0_F1L','R63_SB3L')]:
  bad=copy.deepcopy(rr);r=next(r for r in bad if r['id']==arm);r['plan_hash']=plans[kind(wrongarm)];caught(name,lambda:validate(bad,counts,'rehearsal',plans))
 for slot in [0,1]:
  p=next(json.loads(l)for l in(G/'rehearsal'/f'part{slot}'/'packets.jsonl').open()if json.loads(l)['id']=='Q4')
  k=copy.deepcopy(p['key']);k['id']='Q4_WIDE';caught('WIDE draws short support',lambda:auditkey('Q4_WIDE',k))
  k=copy.deepcopy(p['key']);k['slip_q']=5;k['read']=geometry(5,len(k['read']))['bank'];caught('q5 constructor in verdict',lambda:auditkey('Q4',k))
  arc=next(json.loads(l)for l in(G/'rehearsal'/f'part{slot}'/'packets.jsonl').open()if json.loads(l)['id']=='I_ARC')['key']
  if len(arc['read'])==30:
   k=copy.deepcopy(arc);k['geometry']['support_X']=sorted(k['read'])[:SX+1];caught('I_ARC alphabet-dependent support',lambda:auditkey('I_ARC',k))
  k=copy.deepcopy(arc);k['tapes'][0][0][1]=k['geometry']['support_Y'][0];caught('swap crossing bank/complement',lambda:auditkey('I_ARC',k))
 # Exclusive-band code at its actual boundary.
 fs,fc=fixture('Q4_CANDIDATE');r=fs[0];r['lag']=[0]*64
 for lo,k in [(0,4),(4,8),(8,9),(16,24),(32,17)]:r['lag'][lo]=k
 r.update(S2=45,bins=[4,8,9,24,17],E8=12/45);r.update(RED.regate(r));validate(fs,fc,'fixture');r['gates']['S2_band']=45<r['S2']<95;caught('S2 band exclusive45',lambda:validate(fs,fc,'fixture'))
 # Labels must ignore report-only and R63 fields, including adverse values.
 fs,fc=fixture('Q4_CANDIDATE');s=copy.deepcopy(BASE);seal(s);before=adapter_validate(fs,fc,'fixture');zz=primitive(fs);zz['Q4_D0']=dict(zz['Q4'],K0_F1L=1.);zz['R63_SB3L']={'Omega_all':0.};assert decisions(zz,s)==before
 faults.append(dict(consumer='report-only/R63 read as gate',rejected=True,witness=before))
 s['built']['I_ARC']=False;assert decisions(zz,s)['B']=='NOT_BUILT';s['built']['I_ARC']=True;assert decisions(zz,s)['B']!='NOT_BUILT';faults.append(dict(consumer='NOT_BUILT read as zero',rejected=True))
 assert place([.1,.2,.3,.4],.4)!=mid([.1,.2,.3,.4],.4);faults.append(dict(consumer='placement one-sided',rejected=True))
 # Actual far-site algorithm differs from admitted L32 builder.
 with T.text_context('SB3L',3):
  anchors=[h for h in T.BASE83 if h[2]-T.S.FORK[h[:2]]>=4];wanted=sorted({(i,j,u)for i,j,t in anchors for u in range(max(T.S.FORK[i,j]+1,t-3),t+1)});selected=[]
  for h in anchors+[h for h in wanted if h not in anchors]:
   if not T.S.feasible(T.S.closure(selected+[h])):selected.append(h)
 assert set(map(tuple,selected))!=set(map(tuple,B782.plan782('IRREG_SB3L')['sites']));faults.append(dict(consumer='far sites kept',rejected=True,wrong_sites=len(selected)))
 write(D/'FAULTY_CONSUMERS.json',dict(consumers=faults,passed=True))
 names=['counter/raw','counter/Omega','counter/gaps','detector/independent784','reducer/merged770','reducer/n5','join/trial','join/parent','gate/no24','gate/no_value','gate/CMm5','gate/LATE5','gate/instrument','gate/power','labels/A','labels/B','finalizer','renderer','validator/serialized_adapter','key/new_laws','source/wrappers']
 write(D/'CONTROL_CHECKLIST.json',dict(entries=[dict(name=n,kind='VERDICT',status='DONE',receipt='FULL_PATH_REHEARSAL.json'if n.startswith(('detector','source','reducer','validator'))else'FAULTY_CONSUMERS.json'if n.startswith(('counter','join','key'))else'FINALIZER_REHEARSAL.json')for n in names]+[dict(name=n,kind='DESCRIPTIVE',status='DONE',receipt='INPUT_PINS.json',qualification='future result tables LATE_DESCRIPTIVE if late')for n in ['GAPCHI','fork_masks','projections','description_bits','kernel']],admission='length>=24, repeated occurrences>=3, literal agreement<=25%, ordered opening cuts'))
 seal(BASE);write(D/'PRECOHORT_SEAL.json',dict(utc=utc(),ledger_hash=filehash(D/'CONTROL_LEDGER.json'),checklist_hash=filehash(D/'CONTROL_CHECKLIST.json'),code={p.name:filehash(p)for p in D.iterdir()if p.suffix in ['.py','.cjs','.cpp']},rehearsal_retired=True))
 checkpoint('stage0_complete',real_packets=n,label_fixtures=len(fixtures),faults=len(faults))
if __name__=='__main__':run()
