from runtime911 import *
import study907 as F
from study907 import source_fields,lcps,lcp,make_null,null_errors,integrity,row907,summary,carries,design_effect,cluster_sign,cluster_interval
from keys901 import key,bases,encode
from source901 import normalize,ALPH
from observe901 import source,windows,pack,I,Hit,NAT,cm
from catalog911 import documents
import random,copy,ctypes as C
import numpy as np
from scipy.stats import norm,binom

EVENTS=F.EVENTS
REP=C.CDLL(str(G/'repeat911.dylib'));REP.repeat911.argtypes=[C.POINTER(I)]*3
def repeats(pt):
 a,n=pack(pt);out=(I*138)();REP.repeat911(a,n,out)
 return dict(longest=int(out[137]),repeat_lengths={str(i):int(out[i])for i in range(24,137)if out[i]})
def make_set(d,s):
 rs=d['records'];texts=[];ends=[];padding=[]
 for j,n in enumerate(L):
  t='';end=s+j
  while len(t)<n:
   if end>=len(rs):return None
   t+=(' 'if t else'')+rs[end]['text'];end+=1
  texts.append(t[:n]);ends.append(end-1);padding.append(end-s-j-1)
 alph=ALPH[d['lang']]
 return dict(pt=[[alph.index(c)for c in row]for row in texts],text=texts,genre=d['genre'],language=d['lang'],book=d['id'],start=s,record_ids=[(r['line_start'],r['line_end'])for r in rs[s:s+9]],end_records=ends,padded_records=padding,A=len(alph),headers=['']*9)
def pool(docs,genre,lang,half):
 out=[]
 for d in docs:
  if (d['genre'],d['lang'],d['half'])!=(genre,lang,half):continue
  s=0
  while s+9<=len(d['records']):
   q=make_set(d,s)
   if q is None:break
   out.append((d['id'],s));s=max(s+9,max(q['end_records'])+1)
 return out
def null_doc(d):
 text=' '.join(r['text']for r in d['records'])
 return dict(text=text,starts=[0]+[i+1 for i,c in enumerate(text)if c==' '])
def opening(pt):return all(lcp(pt[a],pt[b])==n for a,b,n in TREE)
def screen_row(s,set_id):
 return dict(set_id=set_id,genre=s['genre'],language=s['language'],book=s['book'],start=s['start'],source_sha256=hashlib.sha256(canonical(s).encode()).hexdigest(),**source_fields(s['pt']),**repeats(s['pt']),natural_openings=opening(s['pt']))
def screen_summary(rows,genre,lang,capacity):
 n=len(rows)
 if not n:return dict(n=0,available_sets=capacity,screen_powered=False,MAPW=0,MAPW_rate=None,MAPW_interval=None,FF_MR=0,M_median=None,longest_median=None,longest_range=None)
 k=sum(r['MAPW']for r in rows);ci=cluster_interval(rows,'MAPW',1,'911|screen|'+genre+'|'+lang)
 return dict(n=n,available_sets=capacity,screen_powered=n>=300,MAPW=k,MAPW_rate=k/n,MAPW_interval=ci,FF_MR=sum(r['FF_MR']for r in rows),FF_MR_rate=sum(r['FF_MR']for r in rows)/n,M_median=statistics.median(r['text_M']for r in rows),M_range=[min(r['text_M']for r in rows),max(r['text_M']for r in rows)],R_median=statistics.median(r['text_R']for r in rows),longest_median=statistics.median(r['longest']for r in rows),longest_range=[min(r['longest']for r in rows),max(r['longest']for r in rows)],longest_histogram=dict(sorted(collections.Counter(r['longest']for r in rows).items())),longest_25_34=sum(25<=r['longest']<=34 for r in rows),maximal_repeat_length_histogram=dict(sorted(collections.Counter({str(k):sum(r['repeat_lengths'].get(str(k),0)for r in rows)for k in range(24,137)}).items())),natural_openings=sum(r['natural_openings']for r in rows),first_failure=dict(collections.Counter(r['map_first_fail']for r in rows)),all_failures=dict(collections.Counter(f for r in rows for f in r['map_failures'])),clustering='one observation per non-overlapping text set; no book-population uncertainty')
def final_label(errors=(),build=True,screen=None,pilot=None,confirmation=None,incomplete=False):
 if errors:return 'FAILED_CONTROL'
 if not build:return 'BUILD_BLOCKED'
 if confirmation and any(carries(s)for s in confirmation.values()):return 'FORMULAIC_CARRIES'
 graded=[s for k,s in (pilot or {}).items()if k.endswith('|I_ARC')]+list((confirmation or {}).values())
 if any(s['rates']['MAPW']>=.04 for s in graded):return 'FORMULAIC_MAP_ONLY'
 if any(.01<=s['rates']['MAPW']<.04 for s in graded):return 'FORMULAIC_WEAK'
 powered={k:v for k,v in (screen or {}).items()if v['screen_powered']}
 genres={k.split('|')[0]for k in powered};fi={k.split('|')[0]for k in powered if k.endswith('|fi')}
 if len(genres)>=6 and len(fi)>=2 and all(v['MAPW_interval']['cluster95'][1]<.01 for v in powered.values()):return 'FORMULAIC_NONE'
 if incomplete:return 'INCOMPLETE'
 return 'UNPOWERED'

def encrypted_map(ct):
 # Independently apply frozen ciphertext isomorph discovery and its merged map.
 a,_=pack(ct);hits=(Hit*2000)();nh=NAT.discover(a,hits,2000);assert nh>=0
 uf=list(range(1027));off=[sum(L[:i])for i in range(9)];groups=collections.defaultdict(list)
 def root(x):
  while uf[x]!=x:uf[x]=uf[uf[x]];x=uf[x]
  return x
 for h in hits[:nh]:
  groups[h.i,h.j,h.d].append((h.s,h.t))
  for t in range(h.s,h.t):
   x,y=root(off[h.i]+t),root(off[h.j]+t+h.d)
   if x!=y:uf[y]=x
 merged=0
 for spans in groups.values():
  end=-1
  for s,t in sorted(spans):
   if s>=end:merged+=1
   end=max(end,t)
 gg=collections.defaultdict(list)
 for b in range(9):
  for t in range(L[b]):gg[root(off[b]+t)].append(b)
 gg=[v for v in gg.values()if len(v)>1];used=set(b for v in gg for b in v)
 R=sum(map(len,gg));J=len(gg);largest=max(map(len,gg),default=0);unused=9-len(used);conf=all(set(v)<={0,1,2}or set(v)<={4,6,7,8}for v in gg)
 return dict(MAPW=merged>=12 and largest<=5 and unused>=2 and conf and 327<=R<=399 and 100<=J<=122,M=merged,R=R,J=J,largest=largest,unused=unused,confined=conf,hits=nh)
