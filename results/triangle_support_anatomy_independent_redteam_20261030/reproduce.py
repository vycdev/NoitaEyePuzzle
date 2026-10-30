"""Rebuild both batches under a fresh tag without touching sealed original files."""
import datetime,hashlib,json,os,pathlib,subprocess,sys
import run_independent as r
from anatomy import detect
if len(sys.argv)!=2 or not sys.argv[1].isalnum():raise SystemExit('supply a fresh alphanumeric tag')
base=r.G/('replay_'+sys.argv[1]);base.mkdir(exist_ok=False)
r.START=datetime.datetime.now(datetime.timezone.utc)
seal=json.loads((r.P/'OUTPUT_SEAL.json').read_text())
for name in ['main','rebuild']:
 print('reproduction before '+name,flush=True);q=r.generate(base/name,r.TRIALS);s=r.score(q,base/name,False)
 assert r.digest(base/name/'packets.jsonl')==seal['packets'] and r.digest(base/name/'scores.json')==seal['scores']
 for p,v in zip(q,s):assert detect(p['S'],slow=True)==v['passages']
 rows=r.compare(s,q);assert r.report(s,rows)==(r.P/'REPORT_DRAFT.md').read_text()
 (base/name/'report.md').write_text(r.report(s,rows))
 env=os.environ.copy();env.update(BATCH='replay_'+sys.argv[1]+'/'+name,COMPARISON_OUT=str(base/name),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run([sys.executable,str(r.P/'postseal_compare.py')],env=env,check=True,stdout=subprocess.DEVNULL)
 for f in ['IDENTITIES.csv','COMPARISON.json']:assert (base/name/f).read_bytes()==(r.P/f).read_bytes()
 print('reproduction '+name+' checkpoint',flush=True)
print('Rebuilt both batches, slow detectors, producer comparisons, tables and report draft; all exact.')
