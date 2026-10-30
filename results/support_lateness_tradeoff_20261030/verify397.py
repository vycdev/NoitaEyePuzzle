"""Fresh serial reproduction and targeted integrity checks; never reads Eye data."""
from common397 import *
import ast,csv,math,shutil,subprocess,sys

def main():
 clock('Delivery before fresh reproduction')
 try:
  os.nice(10);priority='own verification controller nice+10 succeeded; inherited by serial child'
 except OSError as e:priority='own verification controller nice+10 denied: '+str(e)
 save('PRIORITY.json',{'workers':1,'numerical_threads':1,'verification_priority':priority,'earlier_toy_priority':'Inherited executor priority; no separate priority change was requested before enumeration.','other_processes_touched':False})
 rootout=OUT;tag=sys.argv[1] if len(sys.argv)>1 else 'verify397'
 assert tag.replace('_','').isalnum()
 dest=GEN/tag;dest.mkdir(exist_ok=False)
 old_ast=ast.parse((ROOT/'results/lf_reader_triangle_floor_20261030/anatomy_380.py').read_text())
 new_ast=ast.parse((OUT/'triangle397.py').read_text())
 one=lambda tree:next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='triangle_audit')
 assert ast.dump(one(old_ast))==ast.dump(one(new_ast)),'380 counter modified'
 proto=read(OUT/'PROTOCOL.json');assert proto['workers']==1
 ts=read(OUT/'TOY_SEAL.json')
 for q in ts['files']:assert pin(q['path'])==q
 fs=read(OUT/'FRONTIER_SEAL.json');assert pin(OUT/'FRONTIER_SEALED.json')==fs['law']
 fl=read(OUT/'FRONTIER_SEALED.json');assert pin(fl['toy_file']['path'])==fl['toy_file'] and pin(fl['code']['path'])==fl['code']
 # Fresh source compilation, one serial worker; no detached helper.
 subprocess.run(['clang++','-O3','-std=c++17',str(OUT/'toy397.cpp'),'-o',str(dest/'toy397')],check=True)
 with (dest/'toy.log').open('w') as f:subprocess.run([str(dest/'toy397'),str(dest/'TOY_CELLS.jsonl')],stdout=f,stderr=f,check=True,timeout=1800)
 assert (dest/'TOY_CELLS.jsonl').read_bytes()==(OUT/'TOY_CELLS.jsonl').read_bytes()
 # Replay the full saved-packet census into a fresh owned directory, without replacing primary receipts.
 import common397 as C,stage1 as S
 shutil.copyfile(OUT/'triangle397.py',dest/'triangle397.py')
 oldc,olds=C.OUT,S.OUT
 try:
  C.OUT=dest;S.OUT=dest;S.main()
 finally:C.OUT=oldc;S.OUT=olds
 matches=[]
 for name in ['GROUPS.csv','DECOMPOSITION.csv','STAGE1.json']:
  assert (dest/name).read_bytes()==(OUT/name).read_bytes(),name
  matches.append(name)
 # Exact signed decomposition identity at every positive pair; missing triangles are never filled.
 ds=list(csv.DictReader((OUT/'DECOMPOSITION.csv').open()));positive=[q for q in ds if q['valid']=='True']
 maxerr=max(abs(float(q['log_support'])-float(q['log_length'])-float(q['log_density'])) for q in positive)
 assert maxerr<1e-12
 assert read(OUT/'CONSTRUCTIVE.json')['status']=='PASS'
 assert read(OUT/'STAGE2.json')['status']=='PASS'
 assert read(OUT/'HELDOUT.json')['hits']==8
 save('REPLAY.json',dict(status='PASS',toy_cells=72,toy_bytes_identical=True,table_files_identical=matches,packet_scalar_rows=len(list(csv.DictReader((OUT/'GROUPS.csv').open()))),counter_AST_identical_to380=True,positive_log_pairs=len(positive),max_log_identity_error=maxerr,frozen_code_and_law_hashes_unchanged=True,replay_dir=str(dest),no_extra_worker=True))
 clock('Delivery fresh reproduction checkpoint')
if __name__=='__main__':main()
