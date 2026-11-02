from aseal882 import *
from fullcycles882 import activate,cycles
from doors882 import *
activate()
def run(stages):
 checkpoint('independent_recount_before',stages=stages);tic=time.monotonic();receipt={}
 for stage in stages:
  rs=load(stage);by=collections.defaultdict(list);selected=set();corners=0
  for r in rs:
   by[r['id'],r['language']].append(r)
   if r['CMm5']or r['JOINT51']:selected.add((r['trial'],r['id']));corners+=1
  for(a,l),v in by.items():
   v=sorted(v,key=lambda r:r['trial']);selected.update((v[j]['trial'],a)for j in np.linspace(0,len(v)-1,min(8,len(v)),dtype=int))
  seen=set();full9=0;diff=[];pairhash={}
  for path in sorted((G/stage).glob('part*/packets.jsonl')):
   for p in lines(path):
    w=p['row']['windows'];raw=cycles(w);merged=cycles(O.merge(w));full9+=1
    if(raw,merged)!=(p['row']['closures'],p['row']['closures_m']):diff.append(dict(trial=p['trial'],id=p['id'],old=[p['row']['closures'],p['row']['closures_m']],full=[raw,merged]))
    if not p['control']and p['id'].startswith('A')and p['id'][1]in'01':
     k=p['key'];h=digest([k['S'],k['read'],k['actions'],k['tapes']]);group=p['trial'],p['id'][:3],p['text_kind'];assert k['tape_hash']==h;assert group not in pairhash or pairhash[group]==h;pairhash[group]=h
    if(p['trial'],p['id'])not in selected:continue
    check_payload(p)if p.get('doors')else validate_packet(p);recount(p);seen.add((p['trial'],p['id']))
  assert seen==selected;assert not diff,('wrong closure values; log fix and fresh draws',diff[:3])
  before=read(D/(stage.upper()+'_COMPACT.json'))if(D/(stage.upper()+'_COMPACT.json')).exists()else None;now=compact(rs)
  if before is not None:assert canon(before)==canon(now),'table rebuild differs'
  else:write(D/(stage.upper()+'_COMPACT.json'),now)
  if stage=='mainA':
   z=primitive(rs,'A');z.update(label=decide(z,'A'),complete=True);assert canon(z)==canon(read(D/'VERDICT_A.json'))
  if stage=='mainB':
   selection=read(D/'B_SELECTION.json')['selected'];z=primitivesB(rs,selection);z['label']=decideB(z,selection,kernel_status={a:q['status']for a,q in read(D/'KERNEL_SELECTION.json')['arms'].items()});old=read(D/'VERDICT_B.json');assert z['label']==old['label'];assert canon(z['corners'])==canon(old['corners'])
  receipt[stage]=dict(rows=len(rs),recounted=len(seen),CMm5_or_JOINT51_corners=corners,all_nine_cycle_audits=full9,cycle_differences=diff,paired_tape_groups=len(pairhash),table_rebuild_equal=True);print('RECOUNT',stage,receipt[stage],flush=True)
 write(D/'RECOUNT.json',dict(passed=True,stages=receipt,seconds=time.monotonic()-tic,independence='Separate decoder and previous-occurrence/BFS/oriented-cycle recount, same author; 16 balanced blocks/cell plus every CMm5 and JOINT51; unrestricted simple cycles through all9 bodies.'))
 checkpoint('independent_recount_complete',seconds=time.monotonic()-tic)
if __name__=='__main__':run(sys.argv[1:])
