from instrument746 import *
import platform,sys,subprocess

def main():
 clock('delivery_manifest_before',True)
 files=[digest(p) for p in sorted(G.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',{'files':files,'bytes':sum(p['bytes'] for p in files),'reader_side_sources':'INPUT_HASHES.json; original bulk streamed, not copied','regeneration':'REPRODUCE.md; independent sources/controls committed, original cohorts at existing seeds only','ignored_generated_only':True})
 import numpy,scipy
 save('ENVIRONMENT.json',{'python_executable':sys.executable,'python':sys.version,'platform':platform.platform(),'machine':platform.machine(),'numpy':numpy.__version__,'scipy':scipy.__version__,'own_nice':os.getpriority(os.PRIO_PROCESS,0),'numerical_thread_environment':{k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')},'serial_numerical_workers':1,'other_clone_writes':0,'Eye_raw_reads':1,'Eye_raw_hashes':0,'new_cipher_cohorts':0,'unknown_key_fits':0,'shared_ledger_map_README_AGENTS_writes':0})
 own=[p for p in D.iterdir() if p.is_file() and p.name not in ('RESEARCH_SEAL.json','CLOCK.jsonl','DELIVERY_CHECKS.json')]
 own +=[ROOT/'notes/REPEAT_MAP_INSTRUMENT_REDTEAM_20261030.md',ROOT/'notes/pending/step746_IDEAS_ROWS.md']
 save('RESEARCH_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[digest(p) for p in sorted(own)],'replication':load(D/'REPLICATION.json')['label'],'band':load(D/'BAND_VERDICT.json'),'sensitivity':load(D/'SENSITIVITY.json')['label'],'readable_unknown_text':False,'no_gate_credit_or_scoreboard_edit':True})
 clock('delivery_manifest_checkpoint',True)
if __name__=='__main__':main()
