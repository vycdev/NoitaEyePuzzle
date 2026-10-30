"""Independent physical machine, diagonal discovery, floor/lag/graph instrument.
Written from the frozen scientific definitions; no imports from679/632 counters.
"""
from base697 import *
from itertools import combinations
from collections import defaultdict
LENGTHS=(98,102,117,101,136,123,118,119,113)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
ANCHORS=frozenset([(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)])
FLOOR={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
BINS=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def common(a,b):
 n=0
 while n<len(a) and n<len(b) and a[n]==b[n]:n+=1
 return n

def machine(k,body,decipher=False):
 """Scatter each named card to its new site; per-tick bank is then inspected."""
 assert k['kind'] in ('K0','RAIL')
 deck=list(k['deck']);delay=k['d'];queue=[-1]*delay;last=-1;answer=[];guards=chosen=0
 destinations=[]
 for action in [k['S']]+k['actions']:
  inv=[-1]*83
  for new,old in enumerate(action):inv[old]=new
  assert sorted(inv)==list(range(83));destinations.append(inv)
 for symbol in body:
  if k['kind']=='RAIL':
   clock_offset=sum(a+1 for a in queue if a>=0);sites=[2*((a+clock_offset)%41) for a in range(len(k['read']))]
  else:sites=list(k['read'])
  bank=[deck[t] for t in sites];guard_index=bank.index(last) if k['guard'] and last in bank else -1
  if guard_index>=0:bank[guard_index]=deck[k['spare']];guards+=1
  assert len(set(bank))==len(bank)
  token=bank.index(symbol) if decipher else symbol
  assert type(token)==int and 0<=token<len(bank)
  face=bank[token];answer.append(token if decipher else face);chosen+=token==guard_index
  committed=queue[0] if delay else token
  if delay:queue=queue[1:]+[token]
  scatter=destinations[committed+1];newdeck=[-1]*83
  for site,card in enumerate(deck):newdeck[scatter[site]]=card
  deck=newdeck;last=face
 return answer,guards,chosen

def physical_packet(p):
 g=c=chars=0
 for text,cipher in zip(p['pt'],p['S']):
  a,b,d=machine(p['key'],text);assert a==cipher
  restored,b2,d2=machine(p['key'],cipher,True);assert restored==text and (b,d)==(b2,d2)
  chars+=len(text);g+=b;c+=d
 assert (g,c)==(p['guards'],p['selected_guards'])
 return chars

def discovery(bodies):
 """From-scratch bijection extension at every diagonal start, without sliding state."""
 barriers=[max([0]+[common(bodies[j],a) for a in bodies[:j]]) for j in range(len(bodies))]
 answer=[]
 for i,j in combinations(range(len(bodies)),2):
  x,y=bodies[i],bodies[j]
  for shift in range(-len(x)+1,len(y)):
   low=max(0,-shift,barriers[i],barriers[j]-shift);high=min(len(x),len(y)-shift)
   if high-low<24:continue
   previous_stop=None
   for start in range(low,high):
    forward=[-1]*83;backward=[-1]*83;stop=start;equal=0
    for pos in range(start,high):
     a,b=x[pos],y[pos+shift]
     if forward[a] not in (-1,b) or backward[b] not in (-1,a):break
     forward[a]=b;backward[b]=a;equal+=a==b;stop=pos+1
    size=stop-start;pairs=[[a,b] for a,b in enumerate(forward) if b>=0]
    if stop!=previous_stop and size>=24 and size>=4*equal and size-len(pairs)>=3:
     answer.append({'i':i,'j':j,'start':start,'end':stop,'other_start':start+shift,'other_end':stop+shift,'offset':shift,'length':size,'strength':size-len(pairs),'distinct':len(pairs),'literal_equalities':equal,'arrows':pairs})
    previous_stop=stop
 return answer

def graph(bodies,passages,cap=20000000):
 maps=[];anchor=[];edges=[];outgoing=defaultdict(list);offsets=defaultdict(set)
 for h in passages:
  i,j=h['i'],h['j'];lo,hi=h['start'],h['end'];off=h['offset']
  assert hi-lo==h['length'] and h['other_start']==lo+off and h['other_end']==hi+off
  f=dict(h['arrows']);assert len(f)==len(set(f.values()))==h['distinct']
  assert f==dict(zip(bodies[i][lo:hi],bodies[j][lo+off:hi+off]))
  maps.append(f);anchor.append((i,j,lo,lo+off,hi-lo) in ANCHORS);offsets[i,j].add(off)
  for src,dst,left,right,delta,mp in [(i,j,lo,hi,off,f),(j,i,lo+off,hi+off,-off,{v:k for k,v in f.items()})]:
   e={'src':src,'dst':dst,'lo':left,'hi':right,'shift':delta,'map':mp,'id':len(edges)};edges.append(e);outgoing[src].append(e)
 noncommuting=0
 for i,j in combinations(range(len(maps)),2):
  if anchor[i] and anchor[j]:continue
  f,g=maps[i],maps[j]
  for x in range(83):
   if x in f and x in g and g[x] in f and f[x] in g:noncommuting+=f[g[x]]!=g[f[x]]
 best=conflict=0
 for first in edges:
  for second in outgoing[first['dst']]:
   if second['dst']==first['src']:continue
   for third in outgoing[second['dst']]:
    if third['dst']!=first['src'] or first['shift']+second['shift']+third['shift']!=0:continue
    d=first['shift'];e=second['shift'];low=max(first['lo'],second['lo']-d,third['lo']-d-e);high=min(first['hi'],second['hi']-d,third['hi']-d-e)
    labels=set(bodies[first['src']][max(0,low):max(0,high)]) if low<high else set()
    bad=0
    for label in labels:
     moved=label
     for edge in (first,second,third):moved=edge['map'][moved]
     bad+=moved!=label
    conflict+=bad
    if not bad:best=max(best,len(labels))
 # Enumerate oriented simple cycles with least vertex as root; canonical reversal.
 nodes=count=0;unknown=False
 def extend(root,path,shift,lo,hi,first,last):
  nonlocal nodes,count,unknown
  nodes+=1
  if nodes>cap:unknown=True;return
  for edge in outgoing[path[-1]]:
   if edge['id']==(last^1):continue
   low=max(lo,edge['lo']-shift);high=min(hi,edge['hi']-shift)
   if low>=high:continue
   dest=edge['dst'];length=len(path)
   if dest==root:
    if length<=8 and shift+edge['shift']==0 and first<(edge['id']^1):count+=1
   elif length<8 and dest>root and dest not in path:extend(root,path+[dest],shift+edge['shift'],low,high,first,edge['id'])
   if count>=69 or unknown:return
 for root in range(len(bodies)):
  for edge in outgoing[root]:
   if edge['dst']>root:extend(root,[root,edge['dst']],edge['shift'],edge['lo'],edge['hi'],edge['id'],edge['id'])
   if count>=69 or unknown:break
  if count>=69 or unknown:break
 return {'passages':len(passages),'extras':sum(not x for x in anchor),'max_offsets':max([0]+[len(s) for s in offsets.values()]),'noncommuting':noncommuting,'triangle_agreements':best,'triangle_failures':conflict,'closures':count,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT'}

def lag_arrays(bodies):
 hit=[0]*64;opportunity=[0]*64
 for i,j in combinations(range(len(bodies)),2):
  a,b=bodies[i],bodies[j];fork=common(a,b);length=min(len(a),len(b))
  if 0<fork<length:
   for t in range(fork+1,min(length,fork+65)):
    lag=t-fork-1;opportunity[lag]+=1;hit[lag]+=int(a[t]==b[t])
 return hit,opportunity

def decision(graph_fields,hit,opportunity,doubles):
 assert len(hit)==len(opportunity)==64
 assert all(type(h)==int and type(o)==int and 0<=h<=o for h,o in zip(hit,opportunity))
 flags={name:graph_fields[name]>=boundary for name,boundary in FLOOR.items()}
 flags['closures']=flags['closures'] and graph_fields['closure_status'] in ('EXACT','AT_LEAST')
 flags['triangle_agreements']=flags['triangle_agreements'] and graph_fields['triangle_failures']==0
 joint=int(all(flags.values()));s2=sum(hit[:32]);num=sum(hit[:8])
 early,nextbin=sum(hit[:4]),sum(hit[4:8]);oe,on=sum(opportunity[:4]),sum(opportunity[4:8])
 corner=int(bool(joint and doubles==0 and 45<=s2<=95 and oe>0 and on>0 and early*144<=6*oe and nextbin*144>=8*on))
 return {**graph_fields,'hits':flags,'J5':joint,'C5':corner,'S2':s2,'E8_numerator':num,'E8_denominator':s2,'E8':num/s2 if s2 else None,'doubles':doubles,'lag_counts':hit,'opportunities':opportunity,'bin_counts':[sum(hit[a:b]) for a,b in BINS],'bin_opportunities':[sum(opportunity[a:b]) for a,b in BINS]}

def measure(packet,slow=False):
 bodies=packet['S'];assert tuple(map(len,bodies))==LENGTHS
 assert tuple(common(a,b) for a,b in combinations(bodies,2))==PREFIX
 assert all(type(x)==int and 0<=x<83 for b in bodies for x in b)
 passages=discovery(bodies) if slow else packet['H']
 if slow:assert passages==packet['H']
 g=graph(bodies,passages);h,o=lag_arrays(bodies)
 z=decision(g,h,o,sum(a==b for body in bodies for a,b in zip(body,body[1:])))
 for k in ('language','row','column','arm','source_hash','scientific_key_hash'):
  if k in packet:z[k]=packet[k]
 return z
