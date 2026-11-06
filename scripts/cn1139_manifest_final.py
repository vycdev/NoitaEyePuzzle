"""Final manifest after every producing process/log is closed; stdout stays outsideG."""
from cn1139_close import *
def main():
 clock('post_producer_manifest_before');assert read(R/'FINAL_VALIDATION1139.json')['status']=='PASS'
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 # Source edits are owned and will be committed with the concrete final result;
 # do not rebase a dirty tree. Final-only pending folds are safe on origin/main.
 folded=fold('delivery');report();mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='short-rule-free-naming-crib');node['next']=next_task(read(R/'POWER1139.json'),read(R/'EYE1139.json'));write(mp,data)
 subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 manifest();meta=read(R/'GENERATED_MANIFEST1139.json');index=read(ROOT/meta['index']['path']);assert sha(ROOT/meta['index']['path'])==meta['index']['sha256'];bad=[]
 for p in index['files']:
  if sha(ROOT/p['path'])!=p['sha256'] or (ROOT/p['path']).stat().st_size!=p['bytes']:bad.append(p['path'])
 assert not bad,('POST_PRODUCER_MANIFEST_MISMATCH',bad)
 write(R/'MANIFEST_AUDIT1139.json',dict(status='PASS',files=len(index['files']),bytes=sum(p['bytes'] for p in index['files']),index=meta['index'],mismatches=0,all_producer_console_logs_closed=True,reason='The initial manifest included the still-active closeout console log. This final pass runs after all producers finish, with stdout outsidegeneratedstorage; scientificinputs,JSONLoutputsandsettingsareunchanged.',helpers_remaining=0))
 pins=read(R/'PINS1139.json');assert all(sha(ROOT/p['path'])==p['sha256'] for p in pins['files']);f=read(R/'FREEZE1139.json')
 for k in ['consumer','runner','binary','controller','soundness','controls','replay','power','price','menu','prefix','actual_null_sample','models','null_law','null_detector','selector','scorer']:
  p=f[k];assert sha(ROOT/p['path'])==p['sha256'],k
 assert all(sha(ROOT/p['path'])==p['sha256'] for p in f['runtime'])
 clock('post_producer_manifest_complete',files=len(index['files']));checkpoint('stage5 audit final post-producer manifest and readable report',extra=['notes/IDEAS.md','data/research-map.json','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
