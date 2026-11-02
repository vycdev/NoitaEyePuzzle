"""Unchanged930 screen construction/measurements, fresh seeds, stricter934 decision."""
from m61_common import *
from m61_legacy_models import *
from m61_legacy_source import natural,BOOKS

def pattern(x):
 seen={};return tuple(seen.setdefault(v,len(seen)) for v in x)
def summary(a):
 a=sorted(a)
 def q(p):
  z=(len(a)-1)*p;i=int(z);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(z-i)
 return dict(min=a[0],q025=q(.025),median=q(.5),q975=q(.975),max=a[-1])
def flat(packet):
 def ioc(a):
  c=collections.Counter(a);n=len(a);return 83*sum(v*(v-1) for v in c.values())/(n*(n-1))
 a=flatten(packet);c=collections.Counter(a);n=len(a)
 return dict(labels=len(c),entropy=-sum(v/n*math.log2(v/n) for v in c.values()),pooled_normalized_ioc=ioc(a),body_normalized_ioc=[ioc(b) for b in packet],max_frequency=max(c.values())/n)
def screen_packet(i):
 source=natural(98,934010100+i);pt=source['plaintext'];rng=random.Random(934011100+i);witnesses=[];seams=[]
 for group,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
  text,w=BOOKS[98].choose(34,False,rng,());passage=[ABC.index(c) for c in text]
  for b,s in zip(group,starts):pt[b][s:s+34]=passage;seams.append(dict(body=b,target_start=s,**w))
  for ix,b in enumerate(group):
   for jx in range(ix+1,len(group)):witnesses.append((b,starts[ix],group[jx],starts[jx],34))
 validate_framing(pt);return pt,witnesses,dict(base=source['windows'],overwritten_repeat_windows=seams)
def passage_details(ct,witnesses):
 details=[]
 for b,s,c,t,n in witnesses:
  matches=[]
  for length in range(25,35):
   for offset in range(35-length):
    x=ct[b][s+offset:s+offset+length];y=ct[c][t+offset:t+offset+length]
    if pattern(x)==pattern(y):
     strength=length-len(set(x));literal=sum(u==v for u,v in zip(x,y))/length
     matches.append(dict(length=length,within_passage_start=offset,strength=strength,literal_fraction=literal,strong=strength>=3 and literal<=.25))
  details.append(dict(body_pair=[b,c],starts=[s,t],nonzero_offset=t-s,equality_isomorph=bool(matches),strong_isomorph=any(h['strong'] for h in matches),matches=matches))
 return details
