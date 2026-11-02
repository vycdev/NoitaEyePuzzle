from study882 import *
from sampler882 import make
from doors882 import *
from kernel882 import expected_counts
from fullcycles882 import activate
activate()
import numpy as np

def branch(target):
 sel=['ALPHA_G0W3','GUARD_G0W3','NAT_G0W3'];g={};cs={}
 for t in TEXTS:
  for a in ['REF']+sel:
   n=1024;j=1;late=300
   if(a.startswith('ALPHA')and target in ['ESCAPE_A','ESCAPE_BOTH'])or(a.startswith('GUARD')and target in ['ESCAPE_G','ESCAPE_BOTH'])or(a.startswith('NAT')and target=='ESCAPE_MIXED'):j=100
   g[a+'_'+t]=dict(n=n,LATE5=late,CMm5=30,JOINT51=j)
   if a!='REF':g[a+'_'+t+'_NULL']=dict(n=512,LATE5=0,CMm5=0,JOINT51=0)
 z=dict(groups=g,corners={})
 for a in sel:
  for t in TEXTS:
   x,y,n=[g[q]for q in [a+'_'+t,'REF_'+t,a+'_'+t+'_NULL']];pr=two(x['JOINT51'],1024,y['JOINT51'],1024);pn=two(x['JOINT51'],1024,0,512);ok=x['JOINT51']/1024>=.02 and x['JOINT51']>=4*y['JOINT51']and pr<.002 and pn<.002
   z['corners'][a+'_'+t]=dict(passes=ok,arm='A'if a.startswith('ALPHA')else'G'if a.startswith('GUARD')else'NAT')
 flags={};selected=sel
 if target=='FAILED_CONTROL':flags['controls']=False
 if target=='INCOMPLETE':flags['complete']=False
 if target=='UNPOWERED':flags['powered']=False
 if target=='NO_KERNEL':flags['kernel_status']=dict(ALPHA='NO_KERNEL',GUARD='NO_KERNEL');selected=[]
 if target=='KERNEL_WITHOUT_LATE':selected=[]
 got=decideB(z,selected,**flags);assert got==target,(target,got);return dict(target=target,got=got,primitives=z,selection=selected,flags=flags)
def run():
 checkpoint('text_controls_before');tic=time.monotonic();frozen=read(D/'KERNEL_SELECTION.json');arms=['NAT']+[a for a in ['ALPHA','GUARD']if frozen['arms'][a]['status']=='SURVIVES'];records=[];rounds=collections.Counter();rng=random.Random(882400000);fullkeys=[]
 # 128 fresh full-size keys per alphabet per law cell; no source text is fitted.
 jobs=[dict(trial=882400000+i,index=i,A=23 if i%2==0 else 22)for i in range(256)];bb=keybatch(jobs,G/'controls_fold_bases')
 for b in bb:
  from bstudy882 import specs_and_price
  for name in [a for a in arms if a!='GUARD']:
   spec,pr=specs_and_price(name,b['A']);tk=make(b,'W',spec);assert not tk.get('not_built')
   pt=[[rng.randrange(b['A'])for _ in range(n)]for n in L]
   for d,w in [(0,2),(0,3),(0,4),(3,3)]:
    k=configure(tk,d,w);audit(k)
    for body in pt:
     ct,ng,ns=encode(k,body);back,g,s=decode(ct,k);assert back==body and not ng and not ns and not any(a==b for a,b in zip(ct,ct[1:]));assert(g,s)==(ng,ns)
    rounds[f'{name}_A{b["A"]}_G{d}{w}']+=1
  if len(fullkeys)<2:fullkeys.append(b)
 # Real source/key/codec/observer/null/final-label paths for every surviving law.
 from bstudy882 import specs_and_price
 ob=keybatch([dict(trial=882420000+i,index=i,A=27 if i==0 else 30)for i in range(2)],G/'controls_original_bases')
 rejections=[]
 for i,(b,original)in enumerate(zip(fullkeys,ob)):
  trial=882410000+i
  while True:
   try:
    parents={t:source(trial,i,t)for t in TEXTS};folds={t:folded(q)for t,q in parents.items()};assert all(T.no24(q['pt'])is None for q in folds.values()),'control fold no24';break
   except AssertionError as e:
    if 'no24'not in str(e):raise
    rejections.append(dict(trial=trial,reason=str(e)));trial+=128
  for text,parent in parents.items():
   for name in arms:
    src=parent if name=='GUARD'else folds[text];keybase=original if name=='GUARD'else b;spec,pr=specs_and_price(name,src['A']);tk=make(keybase,'K'if name=='GUARD'else'W',spec)
    for d,w in [(0,2),(0,3),(0,4),(3,3)]:
     p=packet(src,configure(tk,d,w),f'{name}_G{d}W{w}_'+text,'controlsB');p['doors']=dict(fold=FOLDS[src['language']]if name!='GUARD'else{},folded=name!='GUARD',sampler_text_reads=[],include_startup=True,arm_status='REPORT_ONLY'if name=='NAT'else'SURVIVES',share_test='two_sample_fisher',price=pr);check_payload(p);recount(p);records.append(p);q=null(p);check_payload(q);recount(q);records.append(q)
   p=packet(parent,configure(tape(original,1,'W'),3,3),'REF_'+text,'controlsB');check_payload(p);recount(p);records.extend([p,null(p)]);check_payload(records[-1]);recount(records[-1])
 assert finalizeB(records,[])['label']=='KERNEL_WITHOUT_LATE'
 p0=next(p for p in records if not p['control']);faults={};fixtures=[]
 def test(name,p):
  z=finalizeB([p],[]);assert z['label']=='FAILED_CONTROL',(name,z);faults[name]=z['error'];fixtures.append(dict(fault=name,packet=p,result=z))
 p=copy.deepcopy(p0);p['pt']=[[((a+1)%len(p['key']['read']))for a in body]for body in p['pt']];test('fold_after_encryption',p)
 s={q:p0[q]for q in ['trial','index','language','book','pt','source_hash','plan_hash']};s['pt']=[[0 if a==1 else a for a in b]for b in s['pt']];s['source_hash']=digest(s['pt']);p=packet(s,p0['key'],p0['id'],'controlsB');p['doors']=copy.deepcopy(p0['doors']);p['doors']['fold']={'J':'K'};test('fold_chosen_per_packet',p)
 p=copy.deepcopy(p0);from kernel882 import bank_counts
 p['doors']['kernel_value']=(bank_counts(p['key'],4)*np.array([1027-9*g for g in range(1,5)])).tolist();assert max(abs(expected_counts(p['key'],4)-p['doors']['kernel_value']))>1e-10;test('kernel_startup_dropped',p)
 class Watched(dict):
  def __getitem__(self,k):
   if k=='text':self.reads.append(k)
   return super().__getitem__(k)
 watched=Watched(text=p0['pt']);watched.reads=[];_ =watched['text'];p=copy.deepcopy(p0);p['doors']['sampler_text_reads']=watched.reads;test('sampler_read_text',p)
 # A physical faulty no-guard codec really emits a duplicate under an identity action.
 p=copy.deepcopy(p0);k=p['key'];k.update(S=list(range(83)),actions=[list(range(83))for _ in k['read']],guard=False,window=0);p['S']=[[k['deck'][k['read'][a]]for a in b]for b in p['pt']];p['guards']=p['selected_guards']=1;p['row']=observe(p['S']);test('guard_counted_not_applied',p)
 p=copy.deepcopy(p0);p['doors']['price']['grid_size']=16;p['doors']['price']['grid_bits']=0.;test('price_omitted_grid',p)
 # Historical physical faults: uncapped closure and whole-bank edge.
 old=list(lines(ROOT/'results/naming_window_20261102/generated/fault_fixtures.jsonl'))
 for name,oldname in [('capped_closure','capped_closures'),('W_bank_edge','bank_edge_doubles')]:
  q=next(x for x in old if x['fault']==oldname);test(name,q['packets'][0])
 p=copy.deepcopy(p0);p['row'].update(S2=96,LATE5=False,JOINT51=True);test('JOINT51_S2_dropped',p)
 p=copy.deepcopy(p0);p['doors']['share_test']='one_sample_shared_reference';p['doors']['wrong_p']=float(binom.sf(19,1024,.001));test('share_without_two_sample',p)
 p=copy.deepcopy(p0);p['doors']['arm_status']='NO_KERNEL';test('graded_after_NO_KERNEL',p)
 branches={label:branch(label)for label in LABELS_B};write(G/'B_label_fixtures.json',branches)
 with(G/'B_fault_fixtures.jsonl').open('x')as f:
  for x in fixtures:f.write(canon(x)+'\n')
 with(G/'B_clean_controls.jsonl').open('x')as f:
  for p in records:f.write(canon(p)+'\n')
 write(D/'B_CONTROLS.json',dict(passed=True,roundtrips=dict(rounds),fullsize_characters=sum(rounds.values())*1027,clean_packets=len(records),no24_rejections=rejections,faults=faults,branches={k:v['got']for k,v in branches.items()},independence='Separate inverse-location decoder and previous-occurrence/BFS/oriented-cycle recount; same author, shared definitions.'))
 checkpoint('text_controls_complete',seconds=time.monotonic()-tic,fullsize_keys=sum(rounds.values()))
if __name__=='__main__':run()
