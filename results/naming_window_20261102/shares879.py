"""Requested inclusive shares; same committed metadata targets used by877."""
from common879 import *
from tables879 import load,ev,EVENTS,EYE
checkpoint('single_packet_shares_before')
rep=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')
targets=EYE|dict(passages=rep['passages'],n5=rep['passage_only']['class_size_histogram'].get('5',0));out={}
for stage in ['pilotA','pilotB','grid','confirmation']:
 rows=load(stage);by=collections.defaultdict(list)
 for r in rows:by[r['id']].append(r)
 result={}
 for a,rs in sorted(by.items()):
  for lang in ['all','en','fi']:
   v=[r for r in rs if lang=='all'or r['language']==lang];ss={}
   for f,target in targets.items():
    if f in ['bins','gaps']:ss[f]=[dict(Eye=t,le=ev([r[f][j]<=t for r in v]),ge=ev([r[f][j]>=t for r in v]))for j,t in enumerate(target)]
    elif not isinstance(target,bool)and all(f in r for r in v):
     w=[r[f]for r in v if r[f]is not None];ss[f]=dict(Eye=target,le=ev([x<=target for x in w]),ge=ev([x>=target for x in w]))
   ss['event_shares']={f:ev([bool(r[f])for r in v])for f in EVENTS};result[a+'/'+lang]=ss
 path=G/(stage+'_single_packet_shares.json');write(path,result);out[stage]=dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path))
write(D/'SINGLE_PACKET_SHARES.json',dict(stages=out,targets=targets,definition='Inclusive <=Eye and >=Eye;all event shares;exact95 binomial intervals. Passages/n5 from the same committed repeat-map metadata used by877;no rawEye read.'))
law=read(D/'LAW.json');rates={c:{A:dict(characters=z['characters'],keys=z['keys'],guards=z['guards'],selected_guards=z['selected'],guard_rate=z['guards']/z['characters'],selected_guard_rate=z['selected']/z['characters'])for A,z in alph.items()}for c,alph in law['cells'].items()}
write(D/'LAW_GUARD_RATES.json',rates);checkpoint('single_packet_shares_complete',stages=list(out))
