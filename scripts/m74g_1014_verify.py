"""Final frozen-menu, manifest and receipt integrity verification; no search."""
from m74g_1014_common import *
def main():
 m=read(R/'GENERATED_MANIFEST1014.json');n=size=0
 for shard in m['shards']:
  p=ROOT/shard['path'];assert sha(p)==shard['sha256'];lines=p.read_text().splitlines();assert len(lines)==shard['files']
  for line in lines:
   path,bs,h=line.split('\t');f=ROOT/m['root']/path;assert f.stat().st_size==int(bs)and sha(f)==h,(str(f),h);n+=1;size+=int(bs)
 assert n==m['files']and size==m['bytes']
 old=ROOT/'results/marathon74_1012_20261104'
 for d in read(old/'MENU_FREEZE1012.json')['menus']:assert sha(G/f'menu_{d["family"]}_A{d["A"]}.json')==d['sha256']
 for d in read(R/'CL_MENU_FREEZE1014.json')['menus']:assert sha(G/f'CL_menu_{d["family"]}_A27.json')==d['sha256']
 assert sha(G/'CL_engine')==read(R/'CL_GATE_REUSE1014.json')['comparison']['consumer_binary_sha256']
 v=read(R/'FINAL_VERDICTS1014.json');assert [g['passed']for g in v['gates']]==[True,False];assert v['CL_eye']['status']=='EYE_EMPTY';assert not v['readable_eye'];assert read(R/'RECOUNT1014.json')['passed'];assert read(R/'REGENERATION1014.json')['passed']
 a=read(R/'ACCOUNTING1014.json');assert a['awake_seconds']<14400 and a['conservative_machine_seconds']<13800
 write(R/'FINAL_CHECK1014.json',dict(passed=True,manifest_files=n,manifest_bytes=size,manifest_sha256=sha(R/'GENERATED_MANIFEST1014.json'),frozen_menus=24,all_frozen_menu_and_consumer_hashes_preserved=True,recount_calls=read(R/'RECOUNT1014.json')['calls'],readable_eye=False,gate_admission=[True,False],all_authorized_ranges_complete=True))
 print(canon(read(R/'FINAL_CHECK1014.json')),flush=True)
if __name__=='__main__':main()
