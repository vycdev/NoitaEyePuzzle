from common754 import *
import platform

def filepin(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return {'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':h.hexdigest()}

def main():
 clock('delivery_checks_before');from reduce754 import finalizer
 assert finalizer({},state())=='PREDICTOR_WEAK';rep=json.loads((D/'REPAIRS.json').read_text());assert state()['logic_repairs']==rep['pre_main_logic']+rep['post_main_logic']
 for q in D.glob('*.py'):compile(q.read_text(),str(q),'exec')
 for q in D.glob('*.cjs'):subprocess.run(['node','--check',str(q)],check=True)
 for p in D.glob('*.json'):json.loads(p.read_text(),parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
 for name in ['STAGE0_REPLAY.json','PREDICTOR_CONTROLS.json','RECTANGLE_VALIDATION.json','BOTH_VALIDATION.json','VALIDATION.json','ALL_TABLES_REBUILD.json']:assert json.loads((D/name).read_text())['status']=='DONE'
 c=json.loads((D/'CONTROL_CHECKLIST.json').read_text());assert all(q['status']=='DONE' for q in c['entries'].values())
 from campaign754 import Server
 s=Server();assert s.call({'mode':'keys','A':27,'trials':[]})==[];s.close()
 # Bounded owned directory only; no repository-wide or scratch traversal.
 manifest=[filepin(p) for p in sorted(G.rglob('*')) if p.is_file()];save('GENERATED_MANIFEST.json',{'owned_root':str(G.relative_to(ROOT)),'files':manifest,'total_bytes':sum(p['bytes'] for p in manifest),'reproduction':'REPRODUCE.md'})
 inputs=[OLD/'generated/accepted_low_keys.jsonl',OLD/'generated/main/rows.jsonl',OLD/'generated/main/packets.jsonl',OLD/'generated/main/nulls.jsonl',OLD/'generated/main_hashes.json'];save('SAVED_BULK_PINS.json',{'read_only':True,'files':[filepin(p) for p in inputs]})
 import numpy,scipy
 save('ENVIRONMENT.json',{'python':sys.version,'absolute_interpreter':'/Users/vycdev/eyeloop/venv/bin/python','startup':'-I -S -B isolated explicit venv package bootstrap; persistent C-locale TTY','numpy':numpy.__version__,'scipy':scipy.__version__,'numerical_pools':{k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']},'node_flags':['--single-threaded','--v8-pool-size=1'],'helper_cleanup':'all own Node child servers closed and waited for; numerical interpreter exits after Git delivery','package_installs':0,'system_changes':0,'runtime_TMPDIR':os.environ.get('TMPDIR'),'initial_compiler_TMPDIR_explicit':False,'compiler_transient_scratch':'inherited host setting; location not observed; reproduction now explicitly sets owned TMPDIR'})
 import re
 doc=ROOT/'notes/KEY_SELECTED_RETURN_20261031.md';pending=ROOT/'notes/pending/step754_IDEAS_ROWS.md';broken=[]
 for p in [doc,pending]:
  for rel in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://' not in rel and not(p.parent/rel).resolve().exists():broken.append(rel)
 assert not broken,broken
 pins={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs','.md']};save('FINAL_CODE_PINS.json',pins)
 save('DELIVERY_CHECKS.json',{'status':'DONE','label':'PREDICTOR_WEAK','all_stage_and_validation_receipts_done':True,'python_compile':True,'node_syntax':True,'strict_JSON':True,'document_links':True,'serial_server_closed':True,'repair_counts':{k:v for k,v in rep.items() if k!='repairs'},'artifact_budget':'run after staging','scope':'own task directory and own report/pending only','shared_ledger_map_build':'NOT_RUN owner lane1 instruction','clock':clock('delivery_checks_checkpoint')});print('DELIVERY_CHECKS_DONE',flush=True)
if __name__=='__main__':main()
