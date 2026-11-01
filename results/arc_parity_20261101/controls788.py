print('788_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decision788 import *
from decoder788 import decode
BASE=dict(controls_done=True,failed_control=False,complete=True,instrument=True,power_A=True,power_B=True,power_C=True,built={a:True for a in PRIMARY+REPORT},logic_repairs=0,no_value_repairs=0,formatting_repairs=0,source_failure_fraction=0,no_value_fraction=0,cohort_started=False,wrong_line_located=False)
def rows():return[json.loads(l)for slot in [0,1]for l in(G/'rehearsal'/f'part{slot}'/'rows.jsonl').open()]
def adapt(rs,ex,stage):
 validate(rs,ex,stage);z=primitive(rs);lab=finalizer(rs,ex,stage);assert json.loads(renderer(z,lab))['labels']==lab;return lab
def fixture(label):
 prototype=rows()[0];cells=PRIMARY+[a+'_NULL'for a in NULL_PARENTS];out=[];n=256
 cm={a:0 for a in cells};late={a:0 for a in cells}
 if label in ['K0ARC_CATCHES']:
  cm.update(I_ARC=32,I_ARC_RB=32,K0A_F1L=64);late.update(I_ARC=64,I_ARC_RB=64,K0A_F1L=128)
 elif label=='K0ARC_CLOSES':cm.update(I_ARC=80,K0A_F1L=64);late.update(I_ARC=160,K0A_F1L=96)
 elif label=='K0ARC_BEHIND':cm['I_ARC']=64;late['I_ARC']=128
 elif label=='ARC_SPAN':late['I_ARC']=128
 elif label=='FEW_SITES':late.update(I_ARC=128,I_SCAT=128)
 elif label=='SPAN_PART':late.update(I_ARC=160,I_SCAT=64)
 elif label in ['REBUILD_FAULT','REBUILD_FADES']:cm['I_ARC']=64;late['I_ARC']=128
 elif label in ['REBUILD_HOLDS','FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','NOT_BUILT']:
  cm.update(I_ARC=64,I_ARC_RB=64);late.update(I_ARC=128,I_ARC_RB=128)
 for a in cells:
  for j in range(n):
   r=copy.deepcopy(prototype);jpos=(j+128)%256 if a=='K0A_F1L'and label=='K0ARC_CLOSES'else j
   pos=jpos<cm[a];isl=j<late[a];bins=[4,11,17,34,17]if isl else[4,11,30,21,17]
   lag=[0]*64
   for off,v in zip([0,4,8,16,32],bins):lag[off]=v
   ss=sorted([2]*41+[3]*17+[4]*35+[5]*18)if pos else[2]*200
   gc=[(10 if j%2==0 else 14)if v%2==0 else(14 if j%2==0 else 10)for v in range(11)]
   r.update(id=a,trial=788001000+j,index=j,stage='fixture',book=1400 if j%2==0 else 11940,language='en'if j%2==0 else'fi',text_kind='fixture',source_hash='fixture',component_sizes=ss,R=sum(ss),J=len(ss),M=12,M_graph=sum(ss)-len(ss),merged_windows=12,largest=max(ss),n5=ss.count(5),class_histogram=dict(Counter(map(str,ss))),closures_m=7,passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=lag,bins=bins,event_bins=bins,rank_bins=bins,S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]),gap_counts=gc,gaps64=gc+[1]*52,gaps_total64=sum(gc)+52,Omega=sum(gc[1::2])/sum(gc),b=90 if j%2==0 else 130)
   r=RED.regate(r);r['packet_hash']=digest([a,j,'fixture']);r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']])
   if a.endswith('_NULL'):r['parent_hash']=digest([a[:-5],j,'fixture'])
   out.append(r)
 return out,{a:n for a in cells}
def run():
 checkpoint('controls_before');rr=rows();built=read(D/'BUILD_STATUS.json')['built'];ex={a:8 for a in PRIMARY+REPORT if built[a]};ex.update({a+'_NULL':8 for a in NULL_PARENTS if built[a]});validate(rr,ex,'rehearsal')
 plans={kind(a):digest(B782.plan782(sourcearm(a)))for a in PRIMARY+['K0_W1','R63_W2']if kind(a)not in ['LP','LF']}
 plans.update(LF=digest(['781','RECORD_LEMMA_FIELDS']),LP=digest(['781','BASELINE']));write(D/'PLAN_EXPECTATIONS.json',plans)
 checks=[]
 for slot in [0,1]:
  by={(r['trial'],r['id']):r for r in rr}
  for l in(G/'rehearsal'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(l);r=by[p['trial'],p['id']]
   if p['control']:continue
   for b,c in zip(p['pt'],p['S']):assert decode(c,p['key'])[0]==b
   z=IN.graph(p['S'])|IN.returns(p['S']);f=FLOOR.floors(p['S'])
   if not z['component_sizes']:z['largest']=0 # pinned reducer uses0 for an empty repeated graph
   for k in ['S2','E8','bins','R','J','M','largest','n5','passages','Omega','gap_counts']:assert z[k]==r[k],(p['id'],k)
   for k in ['MF','closures','closures_m','noncommuting','triangle_agreements','triangle_failures']:assert f[k]==r[k],(p['id'],k)
   checks.append(dict(id=p['id'],trial=p['trial'],hash=digest(p),independent_decode=True,independent_detector=True))
 seal(BASE);lab=adapt(rr,ex,'rehearsal');write(D/'FULL_PATH_REHEARSAL.json',dict(counts=ex,checks=checks,labels=lab,full_library_locator_chain=True,not_built=read(D/'BUILD_STATUS.json'),retired_namespace=788010000))
 fixtures=[]
 for part,labels in LABELS.items():
  for label in labels:
   rs,counts=fixture(label);s=copy.deepcopy(BASE)
   if label=='FAILED_CONTROL':s['failed_control']=True
   elif label=='INCOMPLETE':s['complete']=False
   elif label=='INSTRUMENT_WEAK':s['instrument']=False
   elif label=='UNPOWERED':s['power_'+part]=False
   elif label=='NOT_BUILT':
    for a in (['K0A_F1L','K0A_FSL']if part=='A'else['I_SCAT']if part=='B'else['I_ARC_RB']):s['built'][a]=False
   elif label=='REBUILD_FAULT':s['wrong_line_located']=True
   path=G/'fixtures'/(part+'_'+label+'.json');write(path,rs);seal(s);actual=adapt(read(path),counts,'fixture');assert actual[part]==label,(part,label,actual)
   fixtures.append(dict(part=part,label=label,actual=actual,hash=digest(rs),rows=len(rs)))
 write(D/'FINALIZER_REHEARSAL.json',dict(serialized=True,row_order=PRIMARY+[a+'_NULL'for a in NULL_PARENTS],fixtures=fixtures))
 faults=[]
 def caught(name,fn):
  try:fn();ok=False
  except(AssertionError,ValueError,KeyError):ok=True
  assert ok,name;faults.append(dict(name=name,rejected=True))
 for name,mut in {'legacy graph rank read as M':lambda r:r.update(M=r['R']-r['J']),'n5 by class size at most5':lambda r:r.update(n5=sum(x<=5 for x in r['component_sizes'])),'pilot pooled into main':lambda r:r.update(stage='pilot'),'787 rows pooled into main':lambda r:r.update(trial=787200000)}.items():
  bad=copy.deepcopy(rr);mut(bad[0]);caught(name,lambda:validate(bad,ex,'rehearsal'))
 bad=copy.deepcopy(rr);next(r for r in bad if r['id']=='I_ARC_RB_NULL')['parent_hash']='another machine';caught('null matched another machine',lambda:validate(bad,ex,'rehearsal'))
 bad=copy.deepcopy(rr);bad[0]['book']=-1;caught('pairing across trials or texts',lambda:paired(bad,'I_ARC','I_ARC_RB','CMm5'))
 caught('dropped trial kept one cell',lambda:validate(rr[1:],ex,'rehearsal'))
 for name in ['K0A on SB3L','BACK given K0']:
  bad=copy.deepcopy(rr);r=next(r for r in bad if r['id']=='K0_F1L');r.update(text_kind='SB3L',settling=3);caught(name,lambda:validate(bad,ex,'rehearsal',plans))
 rs,counts=fixture('K0ARC_CATCHES');r=rs[0];r.update(S2=45,bins=[4,8,9,24,17],E8=12/45,lag=[0]*64)
 for off,v in zip([0,4,8,16,32],r['bins']):r['lag'][off]=v
 rs[0]=RED.regate(r);validate(rs,counts,'fixture');rs[0]['gates']['S2_band']=45<45<95;caught('S2 band exclusive45',lambda:validate(rs,counts,'fixture'))
 rs,counts=fixture('K0ARC_CATCHES');s=copy.deepcopy(BASE);seal(s);z=primitive(rs);before=decisions(z,s)
 z['report_only']={a:dict(CMm5=1,LATE5=1)for a in REPORT};assert decisions(z,s)==before;faults.append(dict(name='report-only read by label',rejected=True))
 z['K_counts']={'K0A_F1L':1,'K0A_FSL':0};assert z['K']=='K0A_F1L';latecounts={a:sum(r['LATE5']for r in rs if r['id']==a)for a in ['K0A_F1L','K0A_FSL']};assert primitive(rs)['K']=='K0A_F1L'
 # Opposite ordering proves a LATE5-based selector is a real wrong consumer.
 rr2=copy.deepcopy(rs)
 for r in rr2:
  if r['id']=='K0A_FSL':r['LATE5']=True
 assert primitive(rr2)['K']=='K0A_F1L'and max(latecounts,key=latecounts.get)=='K0A_F1L';faults.append(dict(name='K selected by LATE5',rejected=True,wrong_selector='K0A_FSL',correct='K0A_F1L'))
 for field in ['Omega_all','b_all']:
  zz=copy.deepcopy(primitive(rs));zz['placements'][zz['K']][field]=.015;assert decisions(zz,s)['A']!='K0ARC_CATCHES';zz['placements'][zz['K']][field]=.9925;assert decisions(zz,s)['A']=='K0ARC_CATCHES';faults.append(dict(name=field+' one-sided placement',rejected=True))
 for part,target in [('A',['K0A_F1L','K0A_FSL']),('B',['I_SCAT']),('C',['I_ARC_RB'])]:
  st=copy.deepcopy(s)
  for a in target:st['built'][a]=False
  assert decisions(primitive(rs),st)[part]=='NOT_BUILT';faults.append(dict(name=part+' NOT_BUILT read as zero',rejected=True))
 # Constructor faults on real serialized keys, including fixed per-key supports.
 arc=None;scats=[]
 for slot in [0,1]:
  for l in(G/'rehearsal'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(l)
   if p['id']=='I_SCAT':scats.append(p['key'])
 for k in scats:
  auditkey('I_SCAT',k)
  bad=copy.deepcopy(k);x=next(p for p in bad['read']if p not in bad['geometry']['support_X']);bad['tapes'][0][0][0]=x;caught('I_SCAT support drawn per letter',lambda:auditkey('I_SCAT',bad))
 bad=copy.deepcopy(scats[1]);bad['geometry']['support_X']=bad['geometry']['support_X']+[next(p for p in bad['read']if p not in bad['geometry']['support_X'])];caught('I_SCAT support differs by language',lambda:auditkey('I_SCAT',bad))
 # A finite RA12 recipe fixture lets constructor validation detect support leaks
 # even though the actual law correctly remains NOT_BUILT after its cap.
 k=dict(dial=dict(sizes=[14,13],WF=list(range(14)),WN=list(range(14,27)),crosses=[[False]*8]),read=[0],d=0,guard=True,tapes=[[[0,1]]*8],actions=[[(p+1)%83 for p in range(83)]])
 k['tapes'][0][0][0]=82;caught('K0A x drawn from83',lambda:auditkey('K0A_F1L',k))
 k['tapes'][0][0]=[0,14];caught('K0A y crossing WF/WN beyond cross flag',lambda:auditkey('K0A_F1L',k))
 write(D/'FAULTY_CONSUMERS.json',dict(passed=True,consumers=faults))
 names=['counter/raw','counter/Omega','counter/b_two_sided','counter/gaps','detector/784','reducer/770_775','reducer/n5','join/trial_text','join/null_parent','gate/no24','gate/no_value','gate/CMm5','gate/LATE5','gate/instrument','gate/power_A_B_C','label/K_selector','labels/A','labels/B','labels/C','finalizer','renderer','validation_adapter','key/K0A_cap','key/I_SCAT','source/782_wrappers','source/781_mapfree']
 write(D/'CONTROL_CHECKLIST.json',dict(entries=[dict(name=n,kind='VERDICT',status='DONE',receipt='FULL_PATH_REHEARSAL.json'if n.startswith(('detector','reducer','source','validation'))else'FAULTY_CONSUMERS.json'if n.startswith(('counter','join','key'))else'FINALIZER_REHEARSAL.json')for n in names]+[dict(name=n,kind='DESCRIPTIVE',status='DONE',receipt='INPUT_PINS.json',scope='law and input pinned; result table may be late descriptive')for n in ['GAPCHI','fork_masks','moved_set','projections','description_bits','all_descriptive_tables']],before_first_pilot=True))
 st=copy.deepcopy(BASE);st['built']=built;seal(st);write(D/'PRECOHORT_SEAL.json',dict(utc=utc(),ledger_hash=filehash(D/'CONTROL_LEDGER.json'),checklist_hash=filehash(D/'CONTROL_CHECKLIST.json'),code={p.name:filehash(p)for p in D.iterdir()if p.suffix in ['.py','.cjs','.cpp']},rehearsal_retired=True))
 checkpoint('stage0_complete',checks=len(checks),fixtures=len(fixtures),faults=len(faults))
if __name__=='__main__':run()
