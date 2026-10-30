from common742 import *
from verdict742 import *

def verify_seal(path,base=None,rows_name='PILOT_ROWS.json',plan_name='PILOT_PLAN.json'):
 base=D if base is None else pathlib.Path(base);z=read(path)
 for item in z['calls']:assert sha(base/item['path'])==item['sha256']
 assert sha(base/rows_name)==z['rows_sha256'];assert sha(base/plan_name)==z['plan_sha256']
 return True

def rebuild(rows,plan,dest):
 dest=pathlib.Path(dest);dest.mkdir(parents=True,exist_ok=True);assert not list(dest.iterdir())
 v=validate(rows,plan);save(dest/'PILOT_ROWS.json',rows);(dest/'PILOT_TABLE.md').write_text(table(rows));save(dest/'VALIDATOR.json',v)
 assert read(dest/'PILOT_ROWS.json')==rows
 return {'canonical_json_identical':True,'table_sha256':sha(dest/'PILOT_TABLE.md'),'validator':v}

def replay(q,tag,original,cap=60):
 es=[call(q,'validation_'+tag,e,cap) for e in ['cp','cnf']]
 assert all(e['status']=='UNSAT' for e in es),'sealed UNSAT not reproduced'
 for old,new in zip(original,es):
  if 'model_sha256' in old:assert old['model_sha256']==new['model_sha256'],'compile hash changed'
 return es

def main():
 clock('validation_before');subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'PILOT_SEAL.json').relative_to(ROOT))],check=True);assert verify_seal(D/'PILOT_SEAL.json');rows=read(D/'PILOT_ROWS.json');plan=read(D/'PILOT_PLAN.json');checks=[]
 for r in rows:
  if r['status']!='UNSAT':continue
  q=read(G/'calls'/('pilot_L%d_%s_%s.input.json'%(r['L'],r['id'],r['cell'])))
  es=replay(q,'L%d_%s_%s'%(r['L'],r['id'],r['cell']),r['encoders']);checks.append({'L':r['L'],'id':r['id'],'cell':r['cell'],'status':'UNSAT','compile_hashes_identical':True})
  save(D/'UNSAT_RECHECK.json',checks)
 if (D/'EYE_SEAL.json').exists():
  subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'EYE_SEAL.json').relative_to(ROOT))],check=True);assert verify_seal(D/'EYE_SEAL.json',D,'EYE_ROWS.json','PROTOCOL_C.json')
 if (D/'EYE_ROWS.json').exists():
  for r in read(D/'EYE_ROWS.json'):
   if r['status']!='UNSAT':continue
   q=read(G/'calls'/('eye_'+r['cell']+'.input.json'));replay(q,'eye_'+r['cell'],r['encoders'],30);checks.append({'kind':'Eye','cell':r['cell'],'status':'UNSAT'})
 if (D/'SPECIFICITY.json').exists():
  for r in read(D/'SPECIFICITY.json'):
   if r['status']=='UNSAT':
    tag='specific_'+r['source']+'_'+r['cell'];q=read(G/'calls'/(tag+'.input.json'));replay(q,tag,r['encoders']);checks.append({'kind':'specificity','source':r['source'],'cell':r['cell'],'status':'UNSAT'})
 if (D/'STAGE4.json').exists():
  for row in read(D/'STAGE4.json')['rows']:
   for r in row['K0']:
    if r['status']=='UNSAT':
     tag='stage4_'+row['cell']+'_'+r['id'];q=read(G/'calls'/(tag+'.input.json'));replay(q,tag,r['encoders']);checks.append({'kind':'stage4','cell':row['cell'],'id':r['id'],'status':'UNSAT'})
 # Independent physical re-encryption from saved sources, not just copying labels.
 bs=read(G/'blocks.json')[:8];sources={};regen=[]
 for b in bs:sources.setdefault(b['source'],set()).add(b['line_index'])
 records={}
 for path,indices in sources.items():
  with pathlib.Path(path).open() as f:
   for i,line in enumerate(f):
    if i in indices:records[path,i]=json.loads(line)
    if i>=max(indices):break
 for b in bs:
  z=records[b['source'],b['line_index']];key=z['key'];out=[]
  for body in z['pt']:
   deck=list(key['deck']);s=[]
   for a in body:
    s.append(deck[key['read'][a]]);u=key['actions'][a];deck=[deck[x] for x in u]
   out.append(s)
  assert out==z['S']==b['S'];regen.append({'id':b['id'],'trial':b['trial'],'physical_reencryption':True,'S_sha256':b['S_sha256']})
 # Rebuild every primary table from serialized rows in an empty task directory.
 dest=G/'empty_rebuild';
 if dest.exists():raise RuntimeError('rebuild directory must be fresh')
 rebuilt=rebuild(rows,plan,dest);assert (dest/'PILOT_TABLE.md').read_bytes()==(D/'PILOT_TABLE.md').read_bytes()
 # Recompile one full synthetically labelled skeleton per action-signature family,
 # comparing hashes with the pre-pilot sizes; every cell's size table already pins hashes.
 from cp742 import compile_model as cp
 from cnf742 import compile_model as cnf
 sizes=read(D/'ENCODING_SIZES.json');compilechecks=[];S=[];offset=0
 for length in LENGTHS:S.append(list(range(offset,offset+length)));offset+=length
 for c in [r['cell'] for r in sizes]:
  old=next(r for r in sizes if r['cell']==c)
  for name,f in [('cp',cp),('cnf',cnf)]:
   obj,z=f({'cell':c,'S':S,'A':41,'gap':12},time.monotonic()+60);del obj
   assert z['model_sha256']==old[name]['model_sha256'];compilechecks.append({'cell':c,'encoder':name,'compile_hash_match':True})
 from tables742 import write_all,all_tables
 primary,bundle=write_all(D);table_dir=dest/'all_tables';table_dir.mkdir()
 save(table_dir/'TABLES.json',bundle);again=read(table_dir/'TABLES.json');assert again==read(D/'TABLES.json')
 rebuilt_tables=all_tables(again['pilot'],again['sizes'],again['anchors_previous'],again['transfer'],again['final'])
 for name,value in rebuilt_tables.items():
  (table_dir/name).write_text(value);assert (table_dir/name).read_bytes()==(D/name).read_bytes()
 rebuilt['all_tables_canonical_JSON_and_Markdown_identical']=True
 save(D/'VALIDATION.json',{'status':'PASS','sealed_UNSAT_rechecks':checks,'eight_K0_source_reencryptions':regen,'empty_directory_rebuild':rebuilt,'compile_rebuilds':compilechecks,'PINS_intact':all(sha(D/r['copy'])==r['sha256'] for r in read(D/'PINS.json'))})
 clock('validation_checkpoint')
if __name__=='__main__':main()
