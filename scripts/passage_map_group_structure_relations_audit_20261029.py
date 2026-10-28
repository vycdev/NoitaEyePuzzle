"""Independent two-pair enumeration and disclosed post-observation identity audit."""
import itertools,json,time
from passage_map_group_structure_20261029 import OUT,GEN,read,put,clock

def run():
 clock('stage4 independent relation provenance audit');H=read(OUT/'MAPS.json');es=[]
 for h in H:
  d=dict(h['arrows']);es.extend([(d,h['i'],h['j'],h['start'],h['end'],h['offset'],h.get('packet',0)),({y:x for x,y in d.items()},h['j'],h['i'],h['start']+h['offset'],h['end']+h['offset'],-h['offset'],h.get('packet',0))])
 def positional(word):
  a=[es[k] for k in word];shift=0;lo=-10**6;hi=10**6
  for e in a:lo=max(lo,e[3]-shift);hi=min(hi,e[4]-shift);shift+=e[5]
  return a[0][1]==a[-1][2] and shift==0 and lo<hi and all(x[2]==y[1] and x[6]==y[6] for x,y in zip(a,a[1:]))
 pairs=[]
 for a,b in itertools.product(range(36),repeat=2):
  d={x:es[b][0][y] for x,y in es[a][0].items() if y in es[b][0]};pairs.append((a,b,d))
 rows=[];cyclic_pos=products=unexplained=0
 for a,b,d in pairs:
  if (a^1)==b:continue
  for c,e,f in pairs:
   if (b^1)==c or (c^1)==e:continue
   z={x:f[y] for x,y in d.items() if y in f}
   if len(z)<3 or any(x!=y for x,y in z.items()):continue
   w=[a,b,c,e]
   if positional(w):continue
   q=w.copy()
   while len(q)>1 and (q[0]^1)==q[-1]:q=q[1:-1]
   p1=bool(q) and any(positional(q[k:]+q[:k]) for k in range(len(q)))
   p2=any(positional((w[k:]+w[:k])[:s]) and positional((w[k:]+w[:k])[s:]) for k in range(4) for s in range(1,4))
   kind='conjugate_of_timed_word' if p1 else 'product_of_timed_words' if p2 else 'not_removed_by_this_symbolic_audit'
   cyclic_pos+=p1;products+=(not p1 and p2);unexplained+=(not p1 and not p2)
   rows.append(dict(word=w,domain=len(z),kind=kind))
 observed=read(OUT/'EYE_STRUCTURE.json')
 assert len(rows)==observed['identity_words_all']==2480
 assert (cyclic_pos,products,unexplained)==(observed['identity_conjugates_of_timed'],observed['identity_products_of_timed'],observed['identity_not_inherited'])
 put(GEN/'RELATION_PROVENANCE_ROWS.json',rows)
 put(OUT/'RELATION_PROVENANCE_AUDIT.json',dict(independent_count=len(rows),exact_match_frozen_count=True,conjugates_of_timed_words=cyclic_pos,products_of_timed_words=products,residual_words=unexplained,post_observation=True,no_new_p_value=True,scope='Syntactic timed-word classification only. A timed subword may act nontrivially outside its positional overlap, so these flags do NOT certify inherited identity maps or positional origin. See STRICT_RELATION_AUDIT.json and IDENTITY_PROVENANCE_DEFINITIONS.json. Frozen primary count and controls remain unchanged; no new p-value or independence claim.',clock=clock('stage4 relation provenance audit checkpoint')))
 print(len(rows),cyclic_pos,products,unexplained,flush=True)
if __name__=='__main__':run()
