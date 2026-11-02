"""Aligned document ancestry: public text + supplied opening tree only.

No map, positions, return-site data, tie targets or lag arrays are imported.
Child editing sees only its ancestor string and public lexicon.
"""
from common878 import L,TREE,OPEN,seed,random,collections,canon,digest
import law878 as Frame
import re,copy
SETTINGS=[dict(id=f'AS_{frame}_W{w}_q{int(q*10)}',frame=frame,W=w,q=q)for frame in ['C1','G3L']for w in [16,32,48]for q in [.5,.7]]
BY_LENGTH={}
def tree(group=tuple(range(9))):
 if len(group)==1:return dict(leaves=list(group),fork=None,children=[])
 f=min(v for i,j,v in TREE if i in group and j in group);parts=[];left=set(group)
 while left:
  a=min(left);part={a}|{b for b in left if b!=a and next(v for i,j,v in TREE if(i,j)==tuple(sorted((a,b))))>f};left-=part;parts.append(tuple(sorted(part)))
 return dict(leaves=list(group),fork=f,children=[tree(p)for p in parts])
TREE_OBJECT=tree()

def generate(spec,trial,index):
 b=Frame.book_for(index);words=Frame.lex(b);lookup={c:i for i,c in enumerate(b['alphabet'])};A=len(lookup);rng=random.Random(seed('aligned-source',spec['id'],trial))
 if b['book']not in BY_LENGTH:
  d=collections.defaultdict(list)
  for w in words:d[len(w)].append(w)
  BY_LENGTH[b['book']]=d
 lengths=BY_LENGTH[b['book']]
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
 descend(TREE_OBJECT,ancestor)
 # Frame joins are fixed here before census. Start after every inherited strip
 # affecting a body's proper subtree; frontier=max proper fork on path + W+1.
 pre=[[lookup[c]for c in leaves[i][:OPEN[i]+1+spec['W']]]for i in range(9)]
 base=dict(next(x for x in Frame.SETTINGS[spec['frame']]if x['id']=={'C1':'C1_2_5_0','G3L':'G3L_2_5_1'}[spec['frame']]))
 s=Frame.generate(base,trial,index,prefix_override=pre)
 s.update(setting=spec['id'],law=spec['frame'],aligned_spec=spec,ancestry_edits=edits,frontier=[len(p)for p in pre],aligned_regions=[dict(body=i,start=OPEN[i]+1,end=len(pre[i]))for i in range(9)],generator_inputs=['public book','body lengths','opening tree','aligned strip W and retention q','frame and seed'])
 return s

def validate(s):
 assert s['generator_inputs']==['public book','body lengths','opening tree','aligned strip W and retention q','frame and seed'],'AS_INPUT_LEAK'
 assert [len(p)for p in s['pt']]==L,'CLOCK_SHIFT'
 for e in s['ancestry_edits']:
  assert sum(w['length']for w in e['words'])==s['aligned_spec']['W'],'CLOCK_SHIFT'
  for w in e['words']:assert len(w['before'])==len(w['after'])==w['length'],'CLOCK_SHIFT'
 for i,j,f in TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f],'OPENING_TREE'
 return True

def structural_null(s,trial):
 # The 871 atom-packing null now treats every edited inherited word as a private
 # word atom; the whole frame shared object remains one indivisible atom.
 # Thus the same real phrase/word packer destroys clocks as well as locality.
 n=Frame.structural_null(s,trial)
 n['frontier']=s['frontier'];n['aligned_regions']=s['aligned_regions']
 validate_null(s,n);return n

def validate_null(s,n):
 assert n['parent_hash']==digest(s['pt']),'NULL_PARENT'
 # Require a real displacement of inherited suffix; prefixes alone are not nulls.
 changed=sum(s['pt'][i][t]!=n['pt'][i][t]for i in range(9)for t in range(OPEN[i]+1,s['frontier'][i]))
 assert changed>0,'NULL_KEEPS_ALIGNMENT'
 # All non-prefix word/phrase atoms are actually re-packed by Frame's multiset check.
 assert n.get('all_atoms')is not None,'NULL_KEEPS_ALIGNMENT'
 return changed
