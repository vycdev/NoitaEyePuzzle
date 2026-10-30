"""Reproduce existing frozen pilot in a fresh owned subdirectory; no new trials."""
from study import *
def main():
 clock('before requested same-seed reproduction')
 dest=GEN/(sys.argv[1] if len(sys.argv)>1 else 'reproduction')
 assert dest.resolve().is_relative_to(GEN.resolve());dest.mkdir(parents=True,exist_ok=False)
 for x in read(OUT/'PILOT_FREEZE.json')['pins']:assert pin(x['path'])==x,x['path']
 jobs=[dict(id=a,trial=t,stage='pilot') for t in balanced(398100000,8) for a in ARMS];save(dest/'jobs.json',jobs)
 with (dest/'worker.log').open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(dest/'jobs.json'),str(dest/'raw.jsonl'),str(time.time()+600)],cwd=ROOT,env=environment(),stdout=f,stderr=f,check=True,timeout=600)
 z,ss=export_finalize(rows(dest/'raw.jsonl'),ARMS,balanced(398100000,8),dest/'export')
 assert clean(z)==read(OUT/'PILOT.json')
 sealed=read(OUT/'PILOT_CLOSED_SEAL.json')['pins']
 for x,name in zip(sealed,['packets.jsonl','scores.jsonl']):
  p=pin(dest/'export'/name);assert p['sha256']==x['sha256'] and p['bytes']==x['bytes']
 save(dest/'REPRODUCTION.json',dict(status='PASS',new_trials=0,groups=8,originals=64,nulls=64,closed_stream_hashes_match=True,all_published_tables_match=True,task_verdict='FAILED_CONTROL',main_run=False))
 print(json.dumps(read(dest/'REPRODUCTION.json')))
if __name__=='__main__':main()
