"""Reproduce a prefix of the frozen main stream in a fresh owned directory.

Only output locations and the original absolute controller deadline are changed.
The frozen source/key/counter code and all scientific settings remain identical.
"""
from common import *
import subprocess

def main():
 tag=sys.argv[1];n=int(sys.argv[2]) if len(sys.argv)>2 else 64
 assert tag.replace('_','').isalnum() and 1<=n<=20000
 dest=GEN/('replay_'+tag);dest.mkdir(exist_ok=False)
 original=(OUT/'worker.cjs').read_text();code=original
 changes=[("const OUT=__dirname,ROOT=", "const OUT=path.resolve(__dirname,'..'),ROOT="),
          ("GEN=path.join(OUT,'generated');",f"GEN=path.join(OUT,'generated','replay_{tag}');"),
          ("require('../lf_family_joint_card_20261029/encoders.cjs')", "require(path.join(OUT,'../lf_family_joint_card_20261029/encoders.cjs'))"),
          ("path.join(OUT,mode.toUpperCase()+'_WORKER.json')", "path.join(GEN,mode.toUpperCase()+'_WORKER.json')"),
          ("path.join(OUT,'CLOCK.jsonl')", "path.join(GEN,'CLOCK.jsonl')"),
          ("Date.parse('2026-10-30T01:01:39Z')",str(int(time.time()*1000)+1800000))]
 for old,new in changes:
  assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
 worker=GEN/('replay_'+tag+'.cjs');worker.write_text(code)
 env=os.environ.copy();env['UV_THREADPOOL_SIZE']='1'
 with (dest/'run.log').open('x') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(worker),'main',str(n),'327100000'],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=1800)
 prefix=hashlib.sha256()
 with (GEN/'main.jsonl').open('rb') as f:
  for j in range(n*21):
   line=f.readline();assert line;prefix.update(line)
 got=hashlib.sha256((dest/'main.jsonl').read_bytes()).hexdigest()
 assert got==prefix.hexdigest()
 (dest/'REPLAY.json').write_text(json.dumps({'status':'PASS','replicates':n,'pairs':n*21,'main_prefix_sha256':got,'controller_only_changes':changes},indent=2)+'\n')
 print(json.dumps({'status':'PASS','pairs':n*21,'sha256':got}))

if __name__=='__main__':main()
