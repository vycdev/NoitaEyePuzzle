#!/usr/bin/env python3
import json,hashlib,collections,datetime
from pathlib import Path
P=Path(__file__).resolve().parent
B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
I=json.loads((B/'INPUTS.json').read_text()); split=json.loads((B/'SPLITS.json').read_text())
co=['tc_late_onset|confirm|TB3|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original','aux155|O3']
records={}
for line in open(I['cache']['path']):
 x=json.loads(line)
 if x.get('cohort') in co: records[(x['cohort'],x['trial'])]=x
packets={}
for j,c in enumerate(co):
 for line in open(I['sources'][j]['path']):
  x=json.loads(line); key=(c,x.get('trial'))
  if key not in records: continue
  if x.get('id')!=('Q4' if j==3 else 'O3' if j==4 else 'TB3'): continue
  if j==3 and x.get('control') is not False: continue
  assert key not in packets;packets[key]=x
assert set(packets)==set(records)
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def legal(k):
 deck=k['deck'];read=k['read'];acts=k['actions'];return sorted(deck)==list(range(83)) and len(set(read))==len(read) and all(0<=v<83 for v in read) and len(acts)==len(read) and all(sorted(a)==list(range(83)) for a in acts)
errors=[]; groups=collections.defaultdict(set); per_book=collections.Counter()
lookup={uid:part for part,uids in split.items() for uid in uids}
for key,x in packets.items():
 r=records[key]
 if digest(x['key'])!=x['key_hash'] or digest(x['pt'])!=x['source_hash'] or not legal(x['key']) or x['language']!=r['language'] or (r.get('book') is not None and (x['book'].get('id') if isinstance(x['book'],dict) else x['book'])!=r['book']):errors.append(key)
 if r.get('uid') in lookup:
  for h in (('key',x['key_hash']),('source',x['source_hash'])):groups[h].add(lookup[r['uid']])
 per_book[(key[0],x['language'],str(x['book'].get('id') if isinstance(x['book'],dict) else x['book']))]+=1
cross=[h for h,parts in groups.items() if len(parts)>1]
def physical(k,seq,decode):
 # Independent site-of-label representation, with the causal previous-face guard.
 position={label:site for site,label in enumerate(k['deck'])};recent=None;out=[];guards=0
 for value in seq:
  sites=k['read']
  if recent is not None and position[recent] in sites:
   old=position[recent]; dest=next(i for i in range(83) if i not in sites); other=next(v for v,p in position.items() if p==dest)
   position[recent],position[other]=dest,old;guards+=1
  a=sites.index(position[value]) if decode else value
  label=next(v for v,p in position.items() if p==sites[a]);out.append(a if decode else label)
  inverse=[0]*83
  for dest,origin in enumerate(k['actions'][a]):inverse[origin]=dest
  position={v:inverse[p] for v,p in position.items()};recent=label
 return out,guards
checks=[]
for c in co:
 for lang in ('en','fi'):
  key=min((k for k in packets if k[0]==c and packets[k]['language']==lang),key=lambda k:k[1]);x=packets[key];ok=True;guards=0
  try:
   for pt,ct in zip(x['pt'],x['S']):
    plain,g=physical(x['key'],ct,True);coded,h=physical(x['key'],pt,False);guards+=g+h
    ok &= plain==pt and coded==ct
  except (ValueError,StopIteration,IndexError):ok=False
  checks.append({'cohort':c,'trial':key[1],'language':lang,'messages':len(x['S']),'roundtrip':ok,'guard_events':guards})
print('integrity errors',len(errors),'cross-split shared source/key',len(cross),'roundtrip',sum(x['roundtrip'] for x in checks),'/',len(checks))
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'selected':len(packets),'integrity_errors':errors,'cross_split_shared_hash_count':len(cross),'producer_book_counts':[{'cohort':k[0],'language':k[1],'book':k[2],'n':v} for k,v in sorted(per_book.items())],'physical_checks':checks}
(P/'PHYSICAL_INTEGRITY.json').write_text(json.dumps(r,indent=2)+'\n')
