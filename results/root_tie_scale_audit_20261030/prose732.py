"""Report-only LOO shared-prefix natural-text posterior; no cipher machinery."""
from run732 import *
from projection716 import train

def suffix_index(tokens):
 # Positive byte alphabet avoids NUL-truncation ambiguities in fixed strings.
 arr=(np.asarray(tokens,dtype=np.uint8)+1)
 windows=np.lib.stride_tricks.sliding_window_view(arr,26).copy()
 words=windows.view('S26').reshape(-1);order=np.argsort(words,kind='stable');return words[order],order

def group_range(sorted_words,key):
 lo=int(np.searchsorted(sorted_words,np.bytes_(key+b'\x00'*(26-len(key))),side='left'))
 hi=int(np.searchsorted(sorted_words,np.bytes_(key+b'\xff'*(26-len(key))),side='right'))
 return lo,hi

def eligible(sorted_words,level,minimum):
 prefixes=sorted_words.astype(f'S{level}');keys,starts,counts=np.unique(prefixes,return_index=True,return_counts=True);out={}
 for key,start,count in zip(keys,starts,counts):
  if count<minimum:continue
  raw=key.tobytes();parts={}
  for j in range(int(start),int(start+count)):
   value=sorted_words[j].tobytes()[level];parts.setdefault(value,[]).append(j)
  if len(parts)>=minimum:out[raw]=parts
 return out

def shape_candidates(tokens):
 words,order=suffix_index(tokens)
 e24=eligible(words,24,3);e20=eligible(words,20,3);e9={};e5={};e2={}
 def parts(key,level):
  lo,hi=group_range(words,key);out={}
  for j in range(lo,hi):out.setdefault(words[j].tobytes()[level],[]).append(j)
  return out
 for key in e20:
  parent=key[:9]
  if parent not in e9:
   p=parts(parent,9)
   if len(p)>=2:e9[parent]=dict(parts=p,children=[])
  if parent in e9:e9[parent]['children'].append(key)
 for key in e9:
  parent=key[:5]
  if parent not in e5:
   p=parts(parent,5)
   if len(p)>=3:e5[parent]=dict(parts=p,children=[])
  if parent in e5:e5[parent]['children'].append(key)
 for left in e24:
  prefix=left[:2]
  for right in e5:
   if right[:2]==prefix and left[2]!=right[2]:e2.setdefault(prefix,[]).append((left,right))
 return words,order,e24,e20,e9,e5,e2

def construct_windows(tokens,book,target=256):
 words,order,e24,e20,e9,e5,e2=shape_candidates(tokens);rng=random.Random(732500000+book);packets=[]
 for rep in range(target if e2 else 0):
  root=rng.choice(sorted(e2));left,right=rng.choice(e2[root]);p012=e24[left];p356=e5[right];k9=rng.choice(p356['children']);k20=rng.choice(e9[k9]['children']);roots=[None]*9
  for b,c in zip((0,1,2),rng.sample(sorted(p012),3)):roots[b]=rng.choice(p012[c])
  others=[c for c in p356['parts'] if c!=k9[5]]
  for b,c in zip((3,5),rng.sample(others,2)):roots[b]=rng.choice(p356['parts'][c])
  p9=e9[k9]['parts'];roots[4]=rng.choice(p9[rng.choice([c for c in p9 if c!=k20[9]])])
  for b,c in zip((6,7,8),rng.sample(sorted(e20[k20]),3)):roots[b]=rng.choice(e20[k20][c])
  starts=[int(order[j]) for j in roots];text=[tokens[s:s+26].tolist() for s in starts]
  assert old.tree(text)==old.PREFIX,('natural shape',book,starts,old.tree(text))
  packets.append(dict(starts=starts,root_prefix=list(root),text=text))
 return packets,dict(eligible24=len(e24),eligible20=len(e20),eligible9=len(e9),eligible5=len(e5),eligible_root2=len(e2),eligible_root_plans=sum(map(len,e2.values())))

def trie_score(text,tables,A,k,one=True):
 # Prefix-trie factorization: each common latent token counted once.
 # Only first k positions can depend on clock0; first k+1 for clocks0+1.
 depth=k if one else k+1;nodes=set(tuple(body[:t+1]) for body in text for t in range(min(depth,len(body))))
 total=0.
 for node in nodes:
  order=min(len(node),k);code=0
  for x in node[-order:]:code=code*A+x
  total+=float(tables[order-1][code])
 return total

def score(packet,tables,A,k):
 text=packet['text'];one=[];two=[]
 for a in range(A):
  changed=[b.copy() for b in text]
  for b in changed:b[0]=a
  one.append(trie_score(changed,tables,A,k,True))
  row=[]
  for c in range(A):
   for b in changed:b[1]=c
   row.append(trie_score(changed,tables,A,k,False))
  two.append(row)
 def posterior(logs):
  x=np.asarray(logs);w=np.exp2(x-x.max());return w/w.sum()
 p=posterior(one);q=posterior(two)
 return dict(one_clock_max=float(p.max()),two_clocks_joint_max=float(q.max()),two_clocks_first_token_marginal_max=float(q.sum(axis=1).max()),true_root=int(text[0][0]),true_second=int(text[0][1]))

def prepare():
 clock('prose_before_windows');fr=read('WIDE_SOURCE_FREEZE.json');packets=[];counts=[]
 for fold in fr['folds']:
  seq=np.load(ROOT/fold['cache']);begin=int(.8*len(seq));windows,cs=construct_windows(seq[begin:],fold['book']);counts.append(dict(book=fold['book'],language=fold['language'],**cs,windows=len(windows)))
  for i,w in enumerate(windows):
   w.update(book=fold['book'],language=fold['language'],id=str(732500000+1000*fold['book']+i),starts=[begin+x for x in w['starts']]);packets.append(w)
  print('prose windows',fold['book'],counts[-1],flush=True)
 save('generated/prose/windows.json',dict(rows=packets));save('PROSE_FREEZE.json',dict(status='FROZEN_BEFORE_SCORING',windows_sha256=digest(ROOT/'generated/prose/windows.json'),counts=counts,order=[1,2,3],alpha='1/2',law='256 plans/book sampled uniformly root2 prefix, then compatible24/5 plans, then20/9 descendants, then distinct next letters and occurrence positions; repeats allowed. Exact published tree on nine natural contiguous26-token windows. Last20%heldout only; all training excludes book. This is a conditional window prior, not independent samples of roots or a machine posterior.',score='Each unique latent prefix-trie token counted once under ordinary order-k Markov model (k-1 previous tokens). One unknown root clock: normalize over allA values. Two unknown shared clocks: normalize overA² pairs; report joint MAP and first-token marginal MAP separately.',code_sha256=digest(ROOT/'prose732.py'),checkpoint=clock('prose_windows_frozen')))

def run():
 clock('prose_before_score');fr=read('WIDE_SOURCE_FREEZE.json');freeze=read('PROSE_FREEZE.json');assert digest(ROOT/'generated/prose/windows.json')==freeze['windows_sha256'];packets=read('generated/prose/windows.json')['rows'];rows=[]
 # Independent posterior sanity: uniform scorer has 1/A,1/A² maxima.
 toy=dict(text=[[0,1,2,0],[0,1,1,0]])
 uniform=[np.full(3**j,-math.log2(3)) for j in (1,2,3)]
 for k in (1,2,3):
  c=score(toy,uniform,3,k);assert abs(c['one_clock_max']-1/3)<1e-14 and abs(c['two_clocks_joint_max']-1/9)<1e-14
 for fold in fr['folds']:
  A=len(fold['alphabet']);seqs=[]
  for bid in fold['training_books']:
   other=next(f for f in fr['folds'] if f['book']==bid);x=np.load(ROOT/other['cache']);seqs.append(x[:int(.6*len(x))])
  tables=train(seqs,A)
  for k in (1,2,3):
   vals=[score(p,tables,A,k) for p in packets if p['book']==fold['book']]
   row=dict(book=fold['book'],language=fold['language'],A=A,k=k,n=len(vals),one_clock_max_mean=statistics.mean(v['one_clock_max'] for v in vals) if vals else None,two_clocks_joint_max_mean=statistics.mean(v['two_clocks_joint_max'] for v in vals) if vals else None,two_clocks_first_token_marginal_max_mean=statistics.mean(v['two_clocks_first_token_marginal_max'] for v in vals) if vals else None)
   rows.append(row)
  print('prose score',fold['book'],rows[-1],flush=True)
 save('PROSE_ROWS.json',dict(rows=rows))
 pooled=[]
 for lang in ('en','fi'):
  for k in (1,2,3):
   rs=[r for r in rows if r['language']==lang and r['k']==k and r['n']]
   pooled.append(dict(language=lang,k=k,books=len(rs),one_clock_max_mean=statistics.mean(r['one_clock_max_mean'] for r in rs) if rs else None,two_clocks_joint_max_mean=statistics.mean(r['two_clocks_joint_max_mean'] for r in rs) if rs else None,two_clocks_first_token_marginal_max_mean=statistics.mean(r['two_clocks_first_token_marginal_max_mean'] for r in rs) if rs else None))
 save('STAGE5_PROSE.json',dict(status='REPORT_ONLY',pooled=pooled,counts=freeze['counts'],warning='Mean maximum posterior over one token (or one pair) under one fixed scorer and conditional natural-window source. Shared copies contribute once; this is not a machine result, recovery probability, or a ceiling for all language models. Reused roots/books/windows are dependent; no binomial intervals.',checkpoint=clock('stage5_complete')))

if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
