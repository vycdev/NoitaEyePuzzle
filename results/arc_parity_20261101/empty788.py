print('788_EMPTY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
import decision788 as DEC,power788 as POW
def run():
 checkpoint('validation_empty_before');E=G/'empty_rebuild';E.mkdir(parents=True,exist_ok=True);proof=[]
 for stage in ['rehearsal','pilot','main','report']:
  z=build(stage,False);old=read(G/'tables'/(stage+'_tables.json'));assert canonical(z)==canonical(old),(stage,'empty rebuild');p=E/(stage+'_tables.json');write(p,z);proof.append(dict(stage=stage,input_counts=z['input_counts'],canonical_equal=True,sha256=filehash(p)))
 rs=readrows('pilot');inst={}
 for name,a,b,e in [('K0_RUN5','K0_W1','R63_W2','RUN5'),('R63_bin1','R63_W2','K0_W1','bin1')]:inst[name]=paired(rs if e!='bin1'else[dict(r,bin1=r['gates']['bin1'])for r in rs],a,b,e)
 inst['passed']=all(inst[k]['p']<.01 for k in ['K0_RUN5','R63_bin1']);assert canonical(inst)==canonical(read(D/'INSTRUMENT.json'))
 # Empty authenticated ledger for real full-row finalizer and renderer replay.
 write(E/'REPAIRS.json',read(D/'REPAIRS.json'));origD=DEC.D;original=state();DEC.D=E;DEC.seal(original)
 try:
  main=readrows('main');lab=DEC.finalizer(main,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'));assert lab==read(D/'FINAL_LABEL.json')['pooled'];render=DEC.renderer(DEC.primitive(main),lab);(E/'main_render.json').write_text(render)
 finally:DEC.D=origD
 # Re-execute the frozen whole-rule power engine, redirecting result writes to
 # empty storage while preserving the same canonical locator strings.
 captured={};oldwrite=POW.write;before=read(D/'POWER.json')
 def capture(p,x):
  captured[str(p)]=x;oldwrite(E/Path(p).name,x)
 POW.write=capture
 DEC.D=E
 try:POW.run()
 finally:POW.write=oldwrite;DEC.D=origD
 assert canonical(captured[str(D/'POWER.json')])==canonical(before),'power rebuild changed'
 assert canonical(state())==canonical(original),'empty replay changed control state'
 write(D/'EMPTY_REBUILD.json',dict(passed=True,tables=proof,instrument_equal=True,power_equal=True,real_main_finalizer_renderer_equal=True,all_branch_fixtures=len(read(D/'FINALIZER_REHEARSAL.json')['fixtures']),row_counts_asserted_first=True,output_directory=str(E.relative_to(ROOT))))
 checkpoint('validation_empty_complete')
if __name__=='__main__':run()
