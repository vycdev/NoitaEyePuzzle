from law885 import *
from decision885 import finalize
clock('shift_witness_before');tic=time.monotonic();selected=read(D/'SELECTION.json')['selected'];witnesses=[];tested=0
for law in selected:
 spec=next(x for x in SETTINGS if x['id']==law);ord=SETTINGS.index(spec)
 for i in range(2048):
  t=885500000+ord*10000000+i*1000;s=source(spec,t,i);tested+=1;wins=CS.literal_windows(s['pt']);masks=[{u for p in s['placements']if p['body']==b for u in range(p['start'],p['start']+len(p['text']))}|set(range(OPEN[b]+1))for b in range(9)];constraints=[{}for _ in range(9)]
  for a,b,d,l,r in wins:
   for x in range(l,r):
    y=x+d
    if y in masks[b]and x not in masks[a]:constraints[a][x]=s['pt'][b][y]
    if x in masks[a]and y not in masks[b]:constraints[b][y]=s['pt'][a][x]
  found=None
  for b in range(9):
   if not constraints[b]:continue
   assert all(s['pt'][b][p]==v for p,v in constraints[b].items())
   def trial(kind,delta):
    out=s['frame_pt'][b][:];strip=s['strips'][b];start=OPEN[b]+1
    if kind=='cyclic':strip=strip[delta:]+strip[:delta]
    else:start+=delta
    for k,c in enumerate(strip):
     p=start+k
     if p not in masks[b]:out[p]=c
    failures=[dict(clock=p,required=v,got=out[p])for p,v in constraints[b].items()if out[p]!=v]
    return dict(kind=kind,delta=delta,valid=not failures,first_failure=failures[0]if failures else None)
   zero=trial('cyclic',0);assert zero['valid']
   alternatives=[trial('cyclic',d)for d in range(1,spec['W'])]+[trial('physical',d)for d in range(1,L[b]-(OPEN[b]+1+spec['W'])+1)]
   if alternatives and not any(x['valid']for x in alternatives):
    assert CS.literal_windows(s['pt'],True)==wins
    found=dict(setting=law,index=i,trial=s['trial'],body=b,source_hash=digest(s['pt']),fixed_partner_constraints=sorted([dict(clock=p,required=v)for p,v in constraints[b].items()],key=lambda x:x['clock']),zero=zero,alternatives=alternatives,exhaustive=True,scope='all nonzero cyclic letter shifts and all positive rigid shifts retaining the complete W strip within post-opening capacity; other-body object/prefix positions fixed')
    write(G/(law+'_SHIFT_WITNESS_SOURCE.json'),s);break
  if found:witnesses.append(found);break
  if i%32==31:clock('shift_witness_progress',setting=law,n=i+1,tested=tested)
 write(D/'SHIFT_WITNESS_PROGRESS.json',dict(witnesses=witnesses,tested=tested))
 if len(witnesses)>=1:break
write(D/'SHIFT_WITNESSES.json',dict(found=bool(witnesses),witnesses=witnesses,tested=tested,seconds=time.monotonic()-tic));checkpoint('shift_witness_complete',found=bool(witnesses),tested=tested,seconds=time.monotonic()-tic)
