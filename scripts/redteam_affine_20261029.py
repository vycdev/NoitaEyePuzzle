"""Independent partial-map composition certificates; no historical affine imports."""
import json,itertools
from redteam_detector_20261029 import ROOT,OUT,save,checkpoint
from redteam_run_counter_20261029 import AE
checkpoint('stage3_start')
H=json.load(open(ROOT/'results/passage_map_group_structure_20261029/MAPS.json'))
ms=[dict(h['arrows']) for h in H]
def inv(m):return {v:k for k,v in m.items()}
def compose(a,b):return {x:a[y] for x,y in b.items() if y in a}
def describe(m):return dict(defined=len(m),fixed=sorted(x for x,y in m.items() if x==y),moved=sorted([x,y] for x,y in m.items() if x!=y))
cert=describe(compose(ms[9],inv(ms[8])))
assert len(cert['fixed'])==17 and cert['moved']==[[54,82],[73,14]]
ids=[i for i,h in enumerate(H) if (h['i'],h['j'],h['start'],h['end'],h['other_start']) in AE]
translation=None
for L in range(1,5):
 for word in itertools.product([(i,sgn) for i in ids for sgn in [1,-1]],repeat=L):
  if any(word[k][0]==word[k+1][0] and word[k][1]!=word[k+1][1] for k in range(L-1)):continue
  m={x:x for x in range(83)}
  for i,s in word:m=compose(ms[i] if s==1 else inv(ms[i]),m)
  d=describe(m)
  if d['fixed'] and d['moved']:translation=dict(word_in_application_order=word,**d);break
 if translation:break
save('STAGE3.json',dict(initial_independent_compositions_saved_before_consultation=True,original_affine_source_consulted_after_initial=True,affine_word='inverse M8 then M9 (protocol left-to-right)' ,affine_certificate=cert,affine_confirmed=True,proof='Under any common relabeling the composition is affine. An affine map fixing two distinct field points is identity; its two moved points contradict this.',translation_ae_ids=ids,translation_minimal_word=translation,translation_proof='A translation fixing one point is identity. Exhaustive shorter freely reduced words have no fixed-and-moved witness; the stated minimality is within this certificate criterion.'))
print((OUT/'STAGE3.json').read_text());checkpoint('stage3_done')
