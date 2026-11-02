"""Replay into a new task-named sibling directory; never overwrite a receipt."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import argparse,datetime,hashlib,json,shutil,subprocess,sys,os
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');args=ap.parse_args()
 if not args.execute:print('Use --execute to create a fresh sibling and run all frozen stages within the same12600s/3600s caps.');return
 # Input hashes include saved synthetic911 packets and public books, never Eyes.
 for x in json.loads((P/'INVENTORY.json').read_text())['inputs']:
  p=Path(x['path']);assert p.stat().st_size==x['bytes']and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],str(p)
 stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');dst=ROOT/'results'/('map_transport_20261102_replay_'+stamp);dst.mkdir(exist_ok=False)
 for p in P.iterdir():
  if p.is_file()and p.suffix in['.py','.cpp','.cjs','.md']:shutil.copy2(p,dst/p.name)
 for name in['pinned','vendor']:shutil.copytree(P/name,dst/name)
 for name in['START.json','FREEZE.json']:shutil.copy2(P/name,dst/name)
 origin=json.loads((dst/'START.json').read_text());origin['replays_original_start_utc']=origin['start_utc'];origin['start_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(dst/'START.json').write_text(json.dumps(origin,indent=2)+'\n')
 for part in['generated/tmp','generated/cache']:(dst/part).mkdir(parents=True,exist_ok=True)
 for script,extra in[('build914.py',[]),('derive914.py',[]),('validate914.py',[]),('regrade914.py',['pilot']),('regrade914.py',['power']),('regrade914.py',['main']),('recount914.py',[])]:subprocess.run([sys.executable,str(dst/script),*extra],cwd=ROOT,check=True)
 print(dst)
if __name__=='__main__':main()
