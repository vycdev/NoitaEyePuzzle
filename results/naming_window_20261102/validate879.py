from pipeline879 import *
from tables879 import load,make
import numpy as np

def run(stage):
 checkpoint('recount_'+stage+'_before');tic=time.monotonic();rs=load(stage);selected=set();by=collections.defaultdict(list);corners=0
 for r in rs:
  by[r['id'],r['language']].append(r)
  if r['CMm5']:selected.add((r['trial'],r['id']));corners+=1
 for(a,lang),v in by.items():
  v=sorted(v,key=lambda r:r['trial']);indices=np.linspace(0,len(v)-1,min(8,len(v)),dtype=int)
  selected.update((v[i]['trial'],a)for i in indices)
 seen=set();counts=collections.Counter();pairhash={};books=collections.Counter()
 for pth in sorted((G/stage).glob('part*/packets.jsonl')):
  for p in lines(pth):
   key=p['trial'],p['id']
   if not p['control']:books[p['book']]+=1
   if p['id'].startswith('A')and not p['control']:
    group=p['trial'],p['id'][:3],p['text_kind'];k=p['key'];h=digest([k['S'],k['read'],k['actions'],k['tapes']]);assert h==k['tape_hash']
    assert group not in pairhash or pairhash[group]==h,'paired tapes not byte-identical';pairhash[group]=h
   if key not in selected:continue
   validate_packet(p,full=True);seen.add(key);counts[p['id']+'/'+p['language']]+=1
 assert seen==selected,(stage,len(seen),len(selected))
 if stage in ['mainA','grid','confirmation']:
  names=[stage.upper()+'_COMPACT.json',stage.upper()+'_TABLES.json']+(['VERDICT_A.json']if stage=='mainA'else['VERDICT_B.json']if stage=='confirmation'else['SELECTION.json'])
  before={n:sha(D/n)for n in names};make(stage);after={n:sha(D/n)for n in names};assert before==after,'row rebuild changed table/verdict'
 pins=read(D/'PRE_MAIN.json')['code'];changed={n:[h,sha(D/n)]for n,h in pins.items()if sha(D/n)!=h};assert not changed,changed
 write(D/('VALIDATION_'+stage.upper()+'.json'),dict(passed=True,recount_packets=len(seen),CMm5_corners=corners,counts=dict(counts),books=dict(books),paired_tape_groups=len(pairhash),row_rebuild_equal=True,pre_main_code_unchanged=True,seconds=time.monotonic()-tic,independence='Separately written inverse decoder and previous-occurrence/BFS/oriented-cycle recount,same author,shared pinned definitions.16 balanced nine-message blocks per cell,8 per language,spaced through cohort;every fresh CMm5 corner.'))
 checkpoint('recount_'+stage+'_complete',seconds=time.monotonic()-tic,packets=len(seen),corners=corners)
if __name__=='__main__':run(sys.argv[1])
