print('793_REFRAIN_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from books793 import normalized

def positions_direct(text,word):
 out=[];at=text.find(word)
 while at>=0:out.append(at);at=text.find(word,at+1)
 return out
def period(word):return next(p for p in range(1,25) if word[:-p]==word[p:])
def chains(pos):
 groups=[]
 for t in pos:
  if groups and t-groups[-1][-1]<24:groups[-1].append(t)
  else:groups.append([t])
 return groups
def render(books):
 lines=['|book|language|characters|repeated >=2|repeated >=3|top multiplicity|with overlap|with separated occurrences|','|---|---|---:|---:|---:|---:|---:|---:|']
 for b in books:lines.append('|'+ '|'.join(map(str,[b[k] for k in ['book','language','characters','repeated_at_least_two','at_least_three','top_count','strings_with_overlap','strings_with_separated_occurrences']]))+'|')
 return '\n'.join(lines)+'\n'

def run():
 clock('stage3_refrain_before');assert read(D/'ANCESTRY.json')['status']=='COMPLETE' and read(D/'DONOR_BOUNDS.json')['status']=='COMPLETE'
 pinned={b['book']:b for b in read(HIST/'BOOK_REPEAT_CAPACITY.json')['books']};summaries=[];allchecks=0
 for b in read(D/'INPUT_ALLOWLIST.json')['books']:
  clock('stage3_book_before',book=b['book']);assert b['available']
  text=normalized(b).encode('latin-1');assert len(text)==pinned[b['book']]['characters']
  # Hash every window, then compare literal bytes on every hash match. Hash
  # collisions receive separate representative starts; none is assumed absent.
  first={};collision_reps={};repeated={};collisions=0
  for t in range(len(text)-23):
   word=text[t:t+24];h=hashlib.sha256(word).digest()[:8]
   if h not in first:first[h]=t;continue
   reps=[first[h]]+collision_reps.get(h,[]);match=next((a for a in reps if text[a:a+24]==word),None)
   if match is None:collision_reps.setdefault(h,[]).append(t);collisions+=1
   else:repeated.setdefault(word,[match]).append(t)
  del first,collision_reps
  histogram=collections.Counter();periods={str(p):dict(strings=0,occurrences=0,strings_at_least_three=0,with_overlap=0,with_separated_occurrences=0) for p in range(1,25)}
  outrows=[]
  for word,pos in sorted(repeated.items()):
   p=period(word);cc=chains(pos);count=len(pos);longest=max(map(len,cc));has_overlap=longest>1;separated=len(cc)>1
   assert all(word[:-gap]==word[gap:] for gap in [y-x for x,y in zip(pos,pos[1:]) if y-x<24])
   histogram[str(count)]+=1;g=periods[str(p)];g['strings']+=1;g['occurrences']+=count;g['strings_at_least_three']+=count>=3;g['with_overlap']+=has_overlap;g['with_separated_occurrences']+=separated
   outrows.append(dict(book=b['book'],window=word.decode('latin-1'),sha256=hashlib.sha256(word).hexdigest(),positions=pos,multiplicity=count,shortest_period=p,chain_count=len(cc),longest_chain=longest,has_overlap=has_overlap,has_separated_occurrences=separated))
  maximum=max((r['multiplicity'] for r in outrows),default=0);maxchain=max((r['longest_chain'] for r in outrows),default=0);maxspan=max((r['positions'][-1]-r['positions'][0] for r in outrows),default=0)
  # Check every reported extreme and a fixed balanced selection: first two
  # hash-sorted words per period and multiplicity bin (2,3..5,6+).
  selected={r['sha256'] for r in outrows if r['multiplicity']==maximum or r['longest_chain']==maxchain or r['positions'][-1]-r['positions'][0]==maxspan}
  buckets=collections.defaultdict(list)
  for r in outrows:buckets[(r['shortest_period'],2 if r['multiplicity']==2 else 3 if r['multiplicity']<=5 else 6)].append(r['sha256'])
  for v in buckets.values():selected.update(sorted(v)[:2])
  verified=[]
  for r in outrows:
   if r['sha256'] not in selected:continue
   word=r['window'].encode('latin-1');pos=positions_direct(text,word)
   assert pos==r['positions'] and len(pos)==r['multiplicity']
   p=min(k for k in range(1,25) if all(word[t]==word[t-k] for t in range(k,24)))
   assert p==r['shortest_period']
   verified.append(r['sha256'])
  allchecks+=len(verified)
  dest=G/f'book_{b["book"]}_repeated24.jsonl'
  with dest.open('w') as f:
   for r in outrows:f.write(canon(r)+'\n')
  three=sum(r['multiplicity']>=3 for r in outrows);assert three==pinned[b['book']]['at_least_three'] and maximum==pinned[b['book']]['top_count']
  last=text[-24:];lastcount=len(repeated.get(last,[])) or 1
  omit_three=three-(lastcount==3);assert omit_three==pinned[b['book']]['at_least_three_if_last_window_omitted']
  result=dict(book=b['book'],language=b['language'],characters=len(text),starts=len(text)-23,repeated_at_least_two=len(outrows),at_least_three=three,top_count=maximum,at_least_three_omit_last=omit_three,last_window_count=lastcount,strings_with_overlap=sum(r['has_overlap'] for r in outrows),strings_with_separated_occurrences=sum(r['has_separated_occurrences'] for r in outrows),longest_overlap_chain=maxchain,max_occurrence_span=maxspan,multiplicity_histogram=dict(histogram),periods=periods,hash_collisions=collisions,direct_checks=len(verified),verified_window_hashes=verified,bulk_sha256=sha(dest),bulk_bytes=dest.stat().st_size)
  summaries.append(result);save('REFRAIN_PROGRESS.json',dict(books=summaries));clock('stage3_book_after',book=b['book'],at_least_three=three,direct_checks=len(verified))
 save('REFRAIN_CENSUS.json',dict(status='COMPLETE',definition='All normalized24-character substrings starting at0..N-24 inclusive. Repeated means >=2; historical capacity means >=3. Period need not divide24. Chains join consecutive occurrences with strict overlap gap<24; separated means >=2 overlap components, so both labels may hold.',books=summaries,direct_checks=allchecks,selection='All maxima of multiplicity, longest chain and positional span, plus first2 SHA256-sorted strings in every period/multiplicity stratum; fixed, no quote selection for a source.',interpretation='Book repetition only, not a writing-law likelihood or an Eye claim.'))
 (D/'REFRAIN_TABLE.md').write_text(render(summaries));save('STAGE3_CHECKPOINT.json',dict(clock=clock('stage3_after'),refrain_census='COMPLETE',books=len(summaries),direct_checks=allchecks))
if __name__=='__main__':run()
