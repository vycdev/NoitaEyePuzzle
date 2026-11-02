from runtime894 import *
from settings894 import *
INPUTS=['public book','body lengths','supplied opening tree','C1_2_5_0','law','seed']
SPEC=next(x for x in F.SETTINGS['C1']if x['id']=='C1_2_5_0')
def source(law,trial,index):
 spec=BYID.get(law);baseline=law if spec is None else ('T1' if spec['width']==9 else 'T7')
 for attempt in range(1000):
  s=F.generate(SPEC,trial+10000*attempt,index);rng=random.Random(seed('document',law,trial,attempt));b=F.book_for(index);lookup={c:i for i,c in enumerate(b['alphabet'])};A=s['A']
  def public(n):
   at=rng.randrange(len(b['text'])-n);return [lookup[c]for c in b['text'][at:at+n]]
  original=copy.deepcopy(s['placements'])
  if baseline in ['T1','T7']:
   moved=[];pt=[p[:OPEN[i]+1]+[None]*(L[i]-OPEN[i]-1)for i,p in enumerate(s['pt'])];ok=True
   for body in range(9):
    ps=[p for p in original if p['body']==body];cursor=L[body]-rng.randint(1,7)
    for p in reversed(ps):
     cursor-=len(p['text']);q=dict(p,start=cursor)
     if cursor<=OPEN[body]:ok=False;break
     pt[body][cursor:cursor+len(q['text'])]=q['text'];moved.append(q);cursor-=rng.randint(0,3)
   if not ok:continue
   width=9 if baseline=='T1'else 12;templates={};markers={};shares={};shared_mask=[[] for _ in L]
   for gi,group in enumerate(GROUPS):
    templates[gi]=sum([public(width-1)+[-1]for _ in range((max(L)+width-1)//width)],[])
    for col in range(width-1,max(L),width):
     for body,c in zip(group,rng.sample(range(A),len(group))):markers[body,col]=c
   for gi,group in enumerate(GROUPS):
    for rec in range((max(L)+width-1)//width):
     k=max(0,(rec*width-min(OPEN[b] for b in group)-1)//width)
     shares[gi,rec]=True if spec is None or spec['law']!='RW_DRIFT' else rng.random()<spec['q']**k
   for body in range(9):
    gi=next((j for j,g in enumerate(GROUPS)if body in g),None)
    independent=public(L[body])
    for t in range(OPEN[body]+1,L[body]):
     if pt[body][t]is None:
      common=gi is not None and shares[gi,t//width]
      if spec and spec['law'] in ['RW_HEADER','RW_OFFSET']:common=common and OPEN[body]+spec['S']<t<=OPEN[body]+spec['S']+spec['H']
      if common and t%width!=width-1:pt[body][t]=templates[gi][t];shared_mask[body].append(t)
      else:pt[body][t]=markers[body,t] if gi is not None and t%width==width-1 else independent[t]
   s.update(pt=pt,placements=moved,width=width,layout='trailing_appendix',original_objects=original,window=spec,shared_mask=shared_mask)
  elif law in ['M1','M2','M3','M4']:
   s.update(width=None,layout='independent_filler',original_objects=original)
  else:raise ValueError(law)
  if F.bad24(s['pt']):continue
  s.update(law=law,trial=trial,index=index,attempts=attempt+1,generator_inputs=INPUTS)
  validate_source(s);return s
 raise AssertionError('SOURCE_ACCEPTANCE_CAP '+law)

def validate_source(s):
 assert s['generator_inputs']==INPUTS,'EYE_INPUT_LEAK'
 if s.get('window'):
  sp=s['window']
  if sp['law'] in ['RW_HEADER','RW_OFFSET']:
   assert all(OPEN[b]+sp['S']<t<=OPEN[b]+sp['S']+sp['H'] for b,xs in enumerate(s['shared_mask']) for t in xs),'SHARING_PAST_BOUND'
 assert list(map(len,s['pt']))==L,'BODY_LENGTH'
 for i,j,f in TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f],'OPENING'
 assert not F.bad24(s['pt']),'ALIGNED24'
 for p in s['placements']:assert s['pt'][p['body']][p['start']:p['start']+len(p['text'])]==p['text'],'OBJECT_CHANGED'
 assert sorted((p['body'],p['obj'],p['text'])for p in s['placements'])==sorted((p['body'],p['obj'],p['text'])for p in s['original_objects']),'OBJECT_LOSS'
 return True

def geometry(pt):return CS.literal_windows(pt)
def textnull(s,trial):
 # Condition on all observed shifted repeat windows, their maximality borders,
 # and literal openings. Only common-form field sharing in free positions is
 # replaced by independent per-body draws from the very same public source.
 before=geometry(s['pt']);protected=[set(range(o+1))for o in OPEN]
 for i,j,d,lo,hi in before:
  for body,a,b in [(i,lo,hi),(j,lo+d,hi+d)]:protected[body].update(range(max(0,a-1),min(L[body],b+1)))
 for p in s['placements']:protected[p['body']].update(range(p['start'],p['start']+len(p['text'])))
 book=F.book_for(s['index']);lookup={c:i for i,c in enumerate(book['alphabet'])};rng=random.Random(seed('independent-record-null',trial,s['law']));width=s['width']
 for attempt in range(256):
  pt=copy.deepcopy(s['pt'])
  for body in range(9):
   for lo in range(0,L[body],width):
    n=min(width-1,L[body]-lo);at=rng.randrange(len(book['text'])-n);field=[lookup[c]for c in book['text'][at:at+n]]
    for j,c in enumerate(field):
     if lo+j not in protected[body]:pt[body][lo+j]=c
  changed=sum(x!=y for a,b in zip(s['pt'],pt)for x,y in zip(a,b));beforedepth=depths(s['pt']);afterdepth=depths(pt)
  if changed and geometry(pt)==before and not F.bad24(pt):
   n=dict(s,pt=pt,null_of=digest(s['pt']),null_trial=trial,null_attempts=attempt+1,protected=[sorted(p)for p in protected],changed=changed,depth4plus_removed=[sum(beforedepth[b][4:])-sum(afterdepth[b][4:])for b in range(5)])
   validate_pair(s,n);return n
 raise AssertionError('NO_LEGAL_TEXT_NULL '+s['law'])

def validate_pair(s,n):
 assert list(map(len,n['pt']))==L,'NULL_LENGTH'
 for b in range(9):assert s['pt'][b][:OPEN[b]+1]==n['pt'][b][:OPEN[b]+1],'NULL_OPENING'
 assert geometry(s['pt'])==geometry(n['pt']),'NULL_CHANGED_REPEAT_MAP'
 assert maprow(s)['MAPW']==maprow(n)['MAPW'],'NULL_MAPW'
 assert sum(x!=y for a,b in zip(s['pt'],n['pt'])for x,y in zip(a,b))>0,'NULL_UNCHANGED'
 assert n['null_of']==digest(s['pt']),'NULL_WRONG_PARENT'
 for p in s['placements']:assert s['pt'][p['body']][p['start']:p['start']+len(p['text'])]==n['pt'][p['body']][p['start']:p['start']+len(p['text'])],'NULL_APPENDIX'
 assert any(s['pt'][b][t]!=n['pt'][b][t] for b,xs in enumerate(s.get('shared_mask',[])) for t in xs),'NULL_KEEPS_SHARED_RECORDS'
 return True
