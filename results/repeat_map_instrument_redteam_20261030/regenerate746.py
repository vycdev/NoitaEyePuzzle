"""Seed replay uses authenticated historical factory, solely for existing40 blocks."""
from instrument746 import *
import shutil,subprocess,urllib.request

def main():
 clock('stage2_regeneration_before');audit=load(D/'AUDIT_IDS.json');receipts=[];pins=[]
 for c,name in COHORTS.items():
  factory=G/('factory'+c);factory.mkdir(exist_ok=True);src=ROOT/'results'/name
  shutil.copytree(src/'reused611',factory/'reused611',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
  worker='worker661.cjs' if c=='661' else 'worker621.cjs';shutil.copy2(src/worker,factory/worker)
  for p in sorted(factory.rglob('*')):
   if p.is_file():
    rel=p.relative_to(factory);original=src/rel;assert p.read_bytes()==original.read_bytes();pins.append({'owned':str(p.relative_to(ROOT)),'source':str(original.relative_to(ROOT)),'sha256':digest(p)['sha256']})
  books=load(factory/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json')['source']['books'];public=factory/'public'
  for b in books:
   dst=public/b['path'];dst.parent.mkdir(parents=True,exist_ok=True)
   if not dst.exists():
    original=ROOT/b['path']
    if original.exists():shutil.copy2(original,dst)
    else:
     ident=str(b['book']);url=f'https://www.gutenberg.org/cache/epub/{ident}/pg{ident}.txt';dst.write_bytes(urllib.request.urlopen(url,timeout=60).read())
   pin=digest(dst);assert pin['sha256']==b['sha256'],('public pin mismatch',b['path']);pins.append({'public':b['path'],'sha256':pin['sha256']})
  trials=set(audit['regenerate_40_blocks'][c]);jobs=[q for q in load(BULK[c]/'jobs.json') if q['trial'] in trials];save('jobs.json',jobs,factory)
  out=G/('regenerated_'+c+'.jsonl');env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(public),EDIT_NAMESPACE='661000000' if c=='661' else '644000000')
  assert not out.exists()
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(factory/worker),str(factory/'jobs.json'),str(out),str(START.timestamp()+CAP-RESERVE)],check=True,env=env,timeout=600)
  original={(p['id'],p['trial']):p for p in stream(G/('expected_regen_'+c+'.jsonl'))};n=0
  recounted={(r['id'],r['trial']):r for r in stream(G/('recount_'+c+'.jsonl')) if r['trial'] in trials}
  for p in stream(out):
   key=p['id'],p['trial'];assert canonical(p)==canonical(original[key]),('packet regeneration',c,key);assert canonical(score(p))==canonical(recounted[key]),('regenerated score',c,key);n+=1
  assert n==len(original);receipts.append({'cohort':c,'trials':sorted(trials),'blocks':len(trials),'packets':n,'full_packet_exact':True,'independent_score_exact':True})
 save('SEED_REPLAY.json',{'status':'PASS','cohorts':receipts,'factory_scope':'authenticated historical code allowed only for true existing-seed regeneration; independent instrument imports none','pins':pins});clock('stage2_regeneration_checkpoint')
if __name__=='__main__':main()
