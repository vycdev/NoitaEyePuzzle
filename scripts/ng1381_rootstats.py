#!/Users/vycdev/eyeloop/venv/bin/python
"""Count determined plaintext characters from sealed exact root domains."""
from ng1381_run import *
beg=awake();rows=[]
def visible(p,ds):
 n=p['n'];a=p['a'];ds=ds.reshape((-1,2,n));lookup={r:x for x,r in enumerate(p['readers'])};counts=[];unknown=0
 def single(mask):
  mask=int(mask);return mask.bit_length()-1 if mask.bit_count()==1 else None
 for ct,cr in zip(p['ciphertext'],p['crib']):
  pos={};upto={};body=[]
  for t,g in enumerate(ct):
   if g not in pos:
    v=single(ds[a,1,g])
    if v is None:break
    pos[g]=v;upto[g]=0
   blocked=False
   while upto[g]<t:
    v=single(ds[body[upto[g]],1,pos[g]])
    if v is None:blocked=True;break
    pos[g]=v;upto[g]+=1
   if blocked:break
   x=lookup.get(pos[g]);assert x is not None
   if cr[t] is not None:assert cr[t]==x
   else:unknown+=1
   body.append(x)
  counts.append(len(body))
 return dict(determined_characters=sum(counts),unknown_characters_determined=unknown,fixed_plaintext_characters=sum(x is not None for row in p['crib'] for x in row)+unknown,per_message=counts)
for tag,src,bp,plant in main_specs():
 s=read(R/('PROBE_SEAL_'+tag+'.json'));p=parse_input(src);before=load_dom(G/'outputs'/(tag+'_ROOT.json.domains'));after=load_dom(ROOT/s['domains']['path']);rows.append(dict(tag=tag,before=visible(p,before),after=visible(p,after)))
write(Path(sys.argv[1]),dict(status='PASS',elapsed_seconds=awake()-beg,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows))
