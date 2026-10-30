"""Delivery verification only: rebuild remaining descriptive tables in empty storage."""
from common741 import *
import contextlib,io,runpy,shutil,importlib

def run():
 clock('delivery_extra_table_rebuild_before',True);out=G/'empty_remaining_tables';out.mkdir(exist_ok=False);from delivery741 import null_common
 compared=[]
 sizes={}
 for A in (27,30):
  f=lambda n:math.lgamma(n+1)/math.log(2);K=f(A)+f(83-A);sizes[str(A)]={'base_mechanical_bits':f(83)+f(A)+(A-1)*K,'delimiter_added_bits':0,'chart_added_bits':{str(k):k*f(A)+(A-1)*math.log2(k) for k in (2,4,8)},'interpretation':'log2 full finite mechanical choices; not uniform PRNG entropy or identifiable secret bits'}
 save('KEY_SIZE.json',sizes,out);assert load(out/'KEY_SIZE.json')==load(D/'KEY_SIZE.json');compared.append('KEY_SIZE.json')
 mass=load(D/'MASS_CONTROLS.json')+load(D/'MASS_ARMS.json');z=[dict(id=x['id'],below=x['below'],n=64,exact95=cp(x['below'],64),MASS_GAP_KILL=x['MASS_GAP_KILL']) for x in mass];save('MASS_SUMMARY.json',z,out);assert z==load(D/'MASS_SUMMARY.json');compared.append('MASS_SUMMARY.json')
 from run741 import select_screen
 mass={x['id']:x for x in load(D/'MASS_ARMS.json')};rr=list(rows(G/'screen'/'rows.jsonl'));result,chosen,label,km=select_screen(rr,mass,load(D/'PREDICTIONS.json'));z=dict(status='SELECTED' if chosen else 'NO_ELIGIBLE_ARM',rows=result,chosen=chosen,K0_medianJ=km,curve_label=label,filter_only=True,placement_inference=False);save('SCREEN.json',z,out);assert z==load(D/'SCREEN.json');compared.append('SCREEN.json')
 if (D/'MAIN_VERDICT.json').exists():assert load(D/'MAIN_VERDICT.json')==load(D/'VERDICT.json')

 for stage in ('pilot','main'):
  p=G/stage/'rows.jsonl'
  if not p.exists():continue
  z=null_common(list(rows(p)));n=stage.upper()+'_NULL_COMMON.json';save(n,z,out);assert load(out/n)==load(D/n),n;compared.append(n)
 # Execute the unchanged pinned Stage1 numeric renderer with only IO redirected.
 # Saved rows/anatomy and every original pin remain the same; no source/key is drawn.
 import common741 as C
 old=(C.save,C.node,C.clock,shutil.copyfile)
 C.save=lambda n,x,base=D:old[0](n,x,out if base==D else base)
 C.node=lambda *a,**kw:None
 C.clock=lambda *a,**kw:None
 shutil.copyfile=lambda *a,**kw:None
 try:
  with contextlib.redirect_stdout(io.StringIO()):runpy.run_path(str(D/'stage1_741.py'),run_name='__table_rebuild__')
  for n in ('ANATOMY.json','PREDICTIONS.json'):
   assert load(out/n)==load(D/n),n;compared.append(n)
  module=importlib.import_module('saved_audit741');module.run();n='SAVED_ANATOMY_AUDIT.json';assert load(out/n)==load(D/n),n;compared.append(n)
 finally:C.save,C.node,C.clock,shutil.copyfile=old
 checkseal('PRE_BLOCK_SEAL.json')
 if (D/'MAIN_FREEZE.json').exists():checkseal('MAIN_FREEZE.json')
 save('EMPTY_REMAINING_TABLES.json',dict(status='PASS',tables=compared,canonical_JSON=True,original_stage1_numeric_code=True,IO_redirection_only=True,no_source_or_key_redraw=True,preblock_and_main_seals_unchanged=True));clock('delivery_extra_table_rebuild_checkpoint',True)
if __name__=='__main__':run()
