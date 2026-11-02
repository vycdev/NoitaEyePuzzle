from study882 import *
from sampler882 import make
from doors882 import *
from fullcycles882 import activate
activate()

def specs_and_price(name,A):
 z=read(D/'KERNEL_SELECTION.json');arm='ALPHA'if name.startswith('ALPHA')else'GUARD'if name.startswith('GUARD')else'NAT'
 if arm=='NAT':
  q=next(q for p in D.glob('NATURAL_KERNEL*.json')for q in read(p)if q['A']==A);return dict(kind='natural',mode=0),price_payload(1,q['proposed'],q['accepted'])
 q=z['arms'][arm];assert q['status']=='SURVIVES','arm graded after NO_KERNEL';c=q['by_A'][str(A)];return c['spec'],price_payload(q['grid_size'],c['proposed'],c['accepted'])
def configurations(stage):
 sel=read(D/'KERNEL_SELECTION.json');names=['NAT']+[a for a in ['ALPHA','GUARD']if sel['arms'][a]['status']=='SURVIVES']
 if stage=='mainB':return read(D/'B_SELECTION.json')['selected']
 return [f'{a}_G{d}W3'for a in names for d in [0,3]]+[f'{a}_G0W{w}'for a in names for w in [2,4]]
def run(stage,n,slot=0,slots=1):
 checkpoint(stage+'_before_'+str(slot));tic=time.monotonic();cells=configurations(stage);folder=G/stage/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True);counts=collections.Counter();attempted=accepted=0;dropped=[]
 if stage=='mainB':assert read(D/'B_PRE_MAIN.json')['passed']
 arms=['REF_'+t for t in TEXTS]+[c+'_'+t for c in cells for t in(TEXTS if c.endswith('W3')or stage=='mainB'else['SB3L'])];null_n=512 if stage=='mainB'else 64
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n//slots:
   batch=[]
   while len(batch)<min(8,n//slots-accepted):
    i=slots*(accepted+len(batch))+slot;t=BASES[stage]+slots*attempted+slot;attempted+=1
    try:
     parents={text:source(t,i,text)for text in TEXTS};folds={text:folded(s)for text,s in parents.items()}
     assert all(T.no24(s['pt'])is None for s in folds.values()),'fold no24'
    except AssertionError as e:
     if 'no24'not in str(e):raise
     dropped.append(dict(trial=t,index=i,language='en'if i%2==0 else'fi',reason=str(e)));continue
    batch.append((t,i,parents,folds))
   bb=keybatch([dict(trial=t,index=i,A=parents['SB3L']['A'])for t,i,parents,folds in batch],folder/('original_keys'+str(accepted)));ff=keybatch([dict(trial=t,index=i,A=folds['SB3L']['A'])for t,i,parents,folds in batch],folder/('folded_keys'+str(accepted)))
   for base,fbase,(t,i,parents,folds)in zip(bb,ff,batch):
    keys={'REF':tape(base,1,'W')};payloads={}
    for a in set(c.split('_')[0]for c in cells):
     b=base if a=='GUARD'else fbase;spec,pr=specs_and_price(a,b['A']);keys[a]=make(b,'K'if a=='GUARD'else'W',spec);payloads[a]=pr;assert not keys[a].get('not_built'),('NOT_BUILT',a,t)
    for arm in arms:
     c,text=arm.rsplit('_',1);a=c.split('_')[0];d,w=(3,3)if a=='REF'else(int(c[-3]),int(c[-1]));k=configure(keys[a],d,w);s=parents[text]if a in ['REF','GUARD']else folds[text];p=packet(s,k,arm,stage)
     if a!='REF':p['doors']=dict(fold=FOLDS[s['language']]if a!='GUARD'else{},folded=a!='GUARD',sampler_text_reads=[],include_startup=True,arm_status='SURVIVES'if a!='NAT'else'REPORT_ONLY',share_test='two_sample_fisher',price=payloads[a]);check_payload(p)
     else:validate_packet(p)
     pf.write(canon(p)+'\n');rf.write(canon(row(p))+'\n');counts[arm]+=1
     if accepted<null_n//slots:
      q=null(p)
      if'doors'in p:q['doors']=p['doors']
      validate_packet(q);pf.write(canon(q)+'\n');rf.write(canon(row(q))+'\n');counts[arm+'_NULL']+=1
    for text in TEXTS:sf.write(canon(dict(trial=t,index=i,text=text,parent=parents[text],folded=folds[text]))+'\n')
    accepted+=1
   for f in [pf,rf,sf]:f.flush()
   print('PROGRESS',stage,slot,accepted,round(time.monotonic()-tic,1),flush=True);write(D/(stage.upper()+'_PROGRESS'+str(slot)+'.json'),dict(accepted=accepted,counts=dict(counts),dropped=dropped,seconds=time.monotonic()-tic));assert elapsed()<12000;assert time.monotonic()-tic<(1200 if stage=='mainB'else 1500)
 write(D/(stage.upper()+'_RUN'+str(slot)+'.json'),dict(n=n,counts=dict(counts),dropped=dropped,seconds=time.monotonic()-tic));checkpoint(stage+'_complete_'+str(slot),seconds=time.monotonic()-tic)
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else 0,int(sys.argv[4])if len(sys.argv)>4 else 1)
