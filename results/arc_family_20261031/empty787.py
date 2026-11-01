print('787_EMPTY_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables787 import *
import types
def run():
 checkpoint('validation_empty_before');empty=G/'empty_rebuild';empty.mkdir(parents=True,exist_ok=False);out=[]
 for stage in ['rehearsal','pilot','main']+(['report']if read(D/'MAIN_ALLOCATION.json')['reportn']else[]):
  z=build(stage,False);p=G/'tables'/(stage+'_tables.json')
  if p.exists():assert canonical(z)==canonical(read(p)),stage
  else:write(p,z)
  dest=empty/(stage+'_tables.json');write(dest,z);out.append(dict(table=stage,input_counts=z['input_counts'],sha256=filehash(dest),canonical_equal=True))
 # Exact instrument rebuild, including the real paired join.
 rr=readrows('pilot');inst={}
 for name,a,b,e in [('K0_RUN5','K0_W1','R63_W2','RUN5'),('R63_bin1','R63_W2','K0_W1','bin1')]:
  v=rr if e!='bin1'else[dict(r,bin1=r['gates']['bin1'])for r in rr];inst[name]=paired(v,a,b,e)
 inst['passed']=all(inst[k]['p']<.01 for k in ['K0_RUN5','R63_bin1']);assert canonical(inst)==canonical(read(D/'INSTRUMENT.json'));write(empty/'INSTRUMENT.json',inst)
 # Rebuild planning through the same function in output-only empty storage.
 m=types.ModuleType('power_rebuild787');m.__file__=str(D/'power787.py');exec(compile((D/'power787.py').read_bytes(),str(D/'power787.py'),'exec'),m.__dict__);m.D=empty;m.G=empty/'generated';m.checkpoint=lambda *a,**kw:None;m.seal=lambda s:None;m.run()
 for name in ['POWER.json','POWER_BOUNDARIES.json']:assert canonical(read(empty/name))==canonical(read(D/name)),name
 # Replay every serialized label branch in the same row order, with an empty
 # output ledger supplied to the actual finalizer and renderer.
 import decision787 as DEC
 import controls787 as CTRL
 cases=read(D/'FINALIZER_REHEARSAL.json')['fixtures'];original_state=DEC.state;replayed=[]
 for case in cases:
  s=copy.deepcopy(CTRL.BASE);label=case['label'];part=case['part']
  if label=='FAILED_CONTROL':s['failed_control']=True
  if label=='INCOMPLETE':s['complete']=False
  if label=='INSTRUMENT_WEAK':s['instrument']=False
  if label=='UNPOWERED':s['power_'+part]=False
  if label=='NOT_BUILT':s['built']['I_ARC']=False
  ledger=empty/'CONTROL_LEDGER.json';write(ledger,s);ledgerhash=filehash(ledger)
  def supplied():assert filehash(ledger)==ledgerhash;return read(ledger)
  DEC.state=supplied;rs=read(G/'fixtures'/(part+'_'+label+'.json'));actual=DEC.finalizer(rs,case['counts'],'fixture');assert actual==case['actual'];render=DEC.renderer(DEC.primitive(rs),actual);assert json.loads(render)['labels']==actual;replayed.append(dict(part=part,label=label,hash=digest(rs)))
 DEC.state=original_state
 rs=readrows('main');actual=finalizer(rs,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'),balanced=expected('main')['R63_SB3L']==expected('main')['Q4']);assert actual==read(D/'FINAL_LABEL.json')['pooled']
 write(D/'EMPTY_REBUILD.json',dict(passed=True,tables=out,instrument=True,power=True,labels=replayed,final_label=actual,output_directory=str(empty.relative_to(ROOT)),row_counts_asserted_first=True))
 checkpoint('validation_empty_complete',tables=len(out),label_branches=len(replayed))
if __name__=='__main__':run()
