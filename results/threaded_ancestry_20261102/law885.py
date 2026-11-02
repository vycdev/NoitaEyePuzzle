from runtime885 import *
import re
SETTINGS=[dict(id=f'TA_{f}_{l}_W{w}_q{int(q*10)}',frame=f,layout=l,W=w,q=q)for f in ['C1','G3L']for l in ['SCATTER','TEMPLATE']for w in [32,40]for q in [.5,.7]]
INPUTS=['public book','body lengths','supplied opening tree','frame/layout/W/q','seed']
def inherit(spec,trial,index):
 b=F.book_for(index);words=F.lex(b);lookup={c:i for i,c in enumerate(b['alphabet'])};A=len(lookup);rng=random.Random(seed('aligned-source',spec['id'],trial))
 if b['book']not in AS.BY_LENGTH:
  d=collections.defaultdict(list)
  for w in words:d[len(w)].append(w)
  AS.BY_LENGTH[b['book']]=d
 lengths=AS.BY_LENGTH[b['book']]
 def public(n):
  p=rng.randrange(len(b['text'])-n+1);return b['text'][p:p+n]
 def replace(w):
  choices=lengths.get(len(w));return rng.choice(choices)if choices else public(len(w))
 ancestor=public(max(L));leaves={};edits=[]
 def descend(node,text):
  if not node['children']:leaves[node['leaves'][0]]=text;return
  f=node['fork'];end=f+1+spec['W'];segment=text[f+1:end];atoms=re.findall(r'[^ ]+ *| +',segment);assert ''.join(atoms)==segment
  colors=rng.sample(range(A),len(node['children']))
  for child,color in zip(node['children'],colors):
   chunks=[];records=[];at=f+1
   for w in atoms:
    keep=rng.random()<spec['q'];out=w if keep else replace(w);assert len(w)==len(out),'CLOCK_SHIFT'
    chunks.append(out);records.append(dict(start=at,length=len(w),kept=keep,before=w,after=out));at+=len(w)
   new=text[:f]+b['alphabet'][color]+''.join(chunks)+text[end:]
   assert len(new)==len(text),'CLOCK_SHIFT'
   edits.append(dict(parent=node['leaves'],child=child['leaves'],fork=f,end=end,words=records))
   descend(child,new)
 descend(AS.TREE_OBJECT,ancestor)
 return dict(pre=[[lookup[c]for c in leaves[i][:OPEN[i]+1]]for i in range(9)],strips=[[lookup[c]for c in leaves[i][OPEN[i]+1:OPEN[i]+1+spec['W']]]for i in range(9)],ancestry_edits=edits)

def generate(spec,trial,index):
 a=inherit(spec,trial,index)
 pre=a['pre'];strips=a['strips']
 base=next(x for x in F.SETTINGS[spec['frame']]if x['id']=={'C1':'C1_2_5_0','G3L':'G3L_2_5_1'}[spec['frame']])
 s=F.generate(base,trial,index,prefix_override=pre);old=copy.deepcopy(s['placements']);rng=random.Random(seed('template',spec['id'],trial));s['jitter']={}
 if spec['layout']=='TEMPLATE':
  new=[]
  for group in GROUPS:
   for body,jit in zip(group,rng.sample(range(4),len(group))):s['jitter'][str(body)]=jit
  for body in range(9):
   ps=sorted([p for p in old if p['body']==body],key=lambda p:p['start']);mask={t for p in ps for t in range(p['start'],p['start']+len(p['text']))};filler=[s['pt'][body][t]for t in range(OPEN[body]+1,L[body])if t not in mask];out=s['pt'][body][:OPEN[body]+1]+[None]*(L[body]-OPEN[body]-1)
   for k,p in enumerate(ps):
    q=copy.deepcopy(p);q['start']=OPEN[body]+1+40*k+s['jitter'][str(body)]
    if q['start']+len(q['text'])>L[body] or any(v is not None for v in out[q['start']:q['start']+len(q['text'])]):s['layout_overflow']=True;return s
    out[q['start']:q['start']+len(q['text'])]=q['text'];new.append(q)
   it=iter(filler)
   for t in range(OPEN[body]+1,L[body]):
    if out[t]is None:out[t]=next(it)
   assert next(it,None)is None;s['pt'][body]=out
  s['placements']=new
 s['frame_pt']=copy.deepcopy(s['pt'])
 mask=[set(t for p in s['placements']if p['body']==b for t in range(p['start'],p['start']+len(p['text'])))for b in range(9)];writes=[]
 for b in range(9):
  for d,c in enumerate(strips[b]):
   t=OPEN[b]+1+d
   if t not in mask[b]:s['pt'][b][t]=c;writes.append([b,t,c])
 s.update(setting=spec['id'],spec=spec,ancestry_edits=a['ancestry_edits'],frontier=[o+1 for o in OPEN],strips=strips,writes=writes,original_objects=old,generator_inputs=INPUTS,thread_origin='at_frontier',rejected=F.bad24(s['pt']))
 validate(s);return s

def validate(s):
 assert s['generator_inputs']==INPUTS,'EYE_INPUT_LEAK'
 assert s['frontier']==[o+1 for o in OPEN]and s['thread_origin']=='at_frontier','FRONTIER_SHIFT'
 assert list(map(len,s['pt']))==L,'CLOCK_SHIFT'
 for e in s['ancestry_edits']:
  for w in e['words']:assert len(w['before'])==len(w['after'])==w['length'],'CLOCK_SHIFT'
 for i,j,f in TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f],'OPENING_TREE'
 for b,t,c in s['writes']:assert all(not(p['body']==b and p['start']<=t<p['start']+len(p['text']))for p in s['placements']),'THREAD_OBJECT'
 for p in s['placements']:assert s['pt'][p['body']][p['start']:p['start']+len(p['text'])]==p['text'],'THREAD_OBJECT'
 assert sorted((p['body'],p['obj'],p['text'])for p in s['placements'])==sorted((p['body'],p['obj'],p['text'])for p in s['original_objects']),'OBJECT_CHANGED'
 if s['spec']['layout']=='TEMPLATE':assert len({p['start']for p in s['placements']})==len(s['placements']),'TEMPLATE_SAME_SLOT'
 return True

def source(spec,trial,index):
 a=0
 while True:
  s=generate(spec,trial+a,index);a+=1
  if not s.get('layout_overflow')and not s['rejected']:s['attempts']=a;return s
  if a%100==0:clock('source_rejections',setting=spec['id'],attempts=a)

def unalign(s,trial):
 rng=random.Random(seed('unalign-clock-v2',trial));n=dict(s);n['pt']=copy.deepcopy(s['frame_pt']);shifts=[];receipts=[]
 for b,strip in enumerate(s['strips']):
  atoms=[];start=0
  for j,c in enumerate(strip):
   if c==s['A']-1 or j+1==len(strip):atoms.append(strip[start:j+1]);start=j+1
  assert len(atoms)>1,'UNALIGN_NO_WORD_BOUNDARY'
  k=rng.randrange(1,len(atoms));delta=sum(map(len,atoms[:k]));rotated=sum(atoms[k:]+atoms[:k],[])
  assert 0<delta<len(strip)and collections.Counter(map(tuple,atoms))==collections.Counter(map(tuple,atoms[k:]+atoms[:k]))
  mask={t for p in s['placements']if p['body']==b for t in range(p['start'],p['start']+len(p['text']))}
  for d,c in enumerate(rotated):
   t=OPEN[b]+1+d
   if t not in mask:n['pt'][b][t]=c
  shifts.append(delta);receipts.append(digest(sorted((list(x),v)for x,v in collections.Counter(map(tuple,atoms)).items())))
 for p in s['placements']:assert n['pt'][p['body']][p['start']:p['start']+len(p['text'])]==p['text'],'NULL_OBJECT_CHANGED'
 changed=sum(n['pt'][b][t]!=s['pt'][b][t]for b in range(9)for t in range(OPEN[b]+1,OPEN[b]+1+s['spec']['W']))
 n.update(null='UNALIGN',clock_shifts=shifts,latent_atom_receipts=receipts,parent_hash=digest(s['pt']),alignment_changed=changed)
 assert changed>0,'NULL_KEEPS_ALIGNMENT';return n
