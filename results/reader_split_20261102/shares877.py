"""Requested inclusive single-packet shares; metadata-only Eye targets."""
from common877 import *
from tables877 import load,ev,SCALARS,EVENTS,EYE
if __name__=='__main__':
 checkpoint('packet_shares_before');rs=load('main',True);rep=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');targets=EYE|dict(passages=rep['passages'],n5=rep['passage_only']['class_size_histogram'].get('5',0));out={}
 for a in sorted(set(r['id']for r in rs)):
  z={}
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)];ss={}
   for f,target in targets.items():
    if f in ['bins','gaps']:
     ss[f]=[dict(Eye=t,le=ev([r[f][j]<=t for r in v]),ge=ev([r[f][j]>=t for r in v]))for j,t in enumerate(target)]
    elif not isinstance(target,bool)and all(f in r for r in v):
     w=[r[f]for r in v if r[f]is not None];ss[f]=dict(Eye=target,le=ev([x<=target for x in w]),ge=ev([x>=target for x in w]))
   ss['event_shares']={f:ev([bool(r[f])for r in v])for f in EVENTS};z[lang]=ss
  out[a]=z
 path=G/'single_packet_shares.json';write(path,out);write(D/'SINGLE_PACKET_SHARES.json',dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path),targets=targets,definition='Inclusive <=Eye and >=Eye; event success shares; exact95 binomial intervals. Passages/n5 use the same allowed committed repeat-map metadata as870. No rawEye access.'));checkpoint('packet_shares_complete')
