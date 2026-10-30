import anatomy672 as a,json,collections,time,hashlib
from pilot672 import rows

def run():
 a.stamp('main_start');t=time.monotonic();counts=collections.Counter(); books=collections.Counter(); pairs=collections.Counter(); qualifiers=[]; total=0; group=None; sources={}; decks={}; sourcepairs=deckpairs=0; rowstream=rows(a.SRC/'rows.jsonl'); jobs=json.loads((a.SRC/'jobs.json').read_text()); expected=[]
 for q in jobs:
  expected.append((q['trial'],q['id']))
  if q['null']:expected.append((q['trial'],q['id']+'_NULL'))
 assert len(expected)==16384
 with (a.G/'all_intervals.jsonl').open('x') as f,(a.G/'selected_packets.jsonl').open('x') as selected:
  for idx,p in enumerate(rows(a.SRC/'packets.jsonl')):
   row=next(rowstream);assert (p['trial'],p['id'])==(row['trial'],row['id'])==expected[idx]
   assert len(p['S'])==9 and all(len(x)>0 for x in p['S']);assert p['language']==p['book']['language'];counts[p['id'],p['language']]+=1;books[p['id'],p['language'],p['book']['id']]+=1
   if p['trial']!=group:group=p['trial'];sources={};decks={}
   if not p['control']:
    src=hashlib.sha256(json.dumps(p['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert src==p['source_hash']
    for v in sources.values():assert v==src;sourcepairs+=1
    for v in decks.values():assert v==p['key']['deck'];deckpairs+=1
    sources[p['id']]=src;decks[p['id']]=p['key']['deck']
   else:assert p['source_hash']==sources[p['parent_id']]
   x=a.intervals(p,a.scan_loop);y=a.intervals(p,a.scan_boolean);assert x==y,(p['trial'],p['id']);total+=len(x)
   for z in x:f.write(json.dumps(z,separators=(',',':'))+'\n')
   long=[z for z in x if z['length']>=13]
   if long:
    qualifiers.extend(long);selected.write(json.dumps(p,separators=(',',':'))+'\n')
   for i,j in __import__('itertools').combinations(range(9),2):pairs[p['id'],p['language'],i,j]+=1
  assert idx+1==len(expected);assert next(rowstream,None) is None
 a.save(a.G/'qualifying_intervals.json',qualifiers)
 info={'status':'PASS','carriers':len(expected),'all_maximal_intervals':total,'equal_all_interval_scans':True,'allocations':[{'arm':k[0],'language':k[1],'carriers':v} for k,v in sorted(counts.items())],'books':[{'arm':k[0],'language':k[1],'book':k[2],'carriers':v} for k,v in sorted(books.items())],'pair_denominators':[{'arm':k[0],'language':k[1],'pair':list(k[2:]),'carriers':v} for k,v in sorted(pairs.items())],'source_pair_equality_checks':sourcepairs,'initial_deck_equality_checks':deckpairs,'seconds':time.monotonic()-t,'qualifying_intervals_sealed_before_advertised_comparison':True}
 a.save(a.D/'CENSUS.json',info);a.stamp('main_end',seconds=info['seconds'],intervals=total);print(json.dumps({'all_intervals':total,'seconds':info['seconds'],'qualifying_intervals':len(qualifiers)}))
if __name__=='__main__':run()
