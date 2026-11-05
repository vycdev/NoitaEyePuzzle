"""Finite conditional ambiguity certificates; no actual-input access or fit."""
from pd1086_models import *
from pd1086_recount import literal

def minimum_anchors(truth_key,alternatives):
 inverse=[truth_key.index(g)for g in range(83)];covers={}
 for g in range(83):
  mask=sum((1<<i)for i,w in enumerate(alternatives)if w['naming'].index(g)!=inverse[g])
  if mask:covers.setdefault(mask,g)
 goal=(1<<len(alternatives))-1;items=sorted((g,mask)for mask,g in covers.items());trials=[]
 for k in range(len(items)+1):
  memo=set()
  def search(covered,left,path):
   if covered==goal:return path
   if left==0 or(covered,left)in memo:return None
   memo.add((covered,left));missing=goal&~covered;bit=missing&-missing
   choices=[(g,m)for g,m in items if m&bit];choices.sort(key=lambda z:(-(z[1]&missing).bit_count(),z[0]))
   for g,mask in choices:
    result=search(covered|mask,left-1,path+[g])
    if result is not None:return result
   return None
  got=search(0,k,[]);trials.append(dict(anchor_count=k,states=len(memo),feasible=got is not None))
  if got is not None:return [dict(glyph=g,initial_position=inverse[g])for g in got],trials
 raise AssertionError('Full naming must distinguish distinct legal texts')

def main():
 clock('obstruction_before');rows=[];props=read(R/'PROPOSALS1086.json');oracle=read(R/'ACTION_ORACLE1086.json')
 for r in oracle['rows']:
  if r['status']!='COMPLETE'or r['classes']<=1:continue
  idx=int(r['label'][-1]);case=next(v for v in props['rows']if v['recipe']==r['recipe'])['cases'][idx];saved=read(ROOT/case['artifact']['path']);m=saved['recipe'];truth=saved['plaintext'];ct=saved['ciphertext'];witnesses=read(ROOT/r['output']['path'])['witnesses'];alts=[w for w in witnesses if w['text']!=truth];assert len(alts)+1==len(witnesses)
  for w in witnesses:assert literal(m['bank'],m['actions'],w['text'],w['naming'],w['classmap'])==ct
  anchors,trials=minimum_anchors(saved['naming'],alts);survive=[w for w in witnesses if all(w['naming'].index(a['glyph'])==a['initial_position']for a in anchors)];assert len(survive)==1 and survive[0]['text']==truth
  far=max(alts,key=lambda w:sum(a!=b for x,y in zip(truth,w['text'])for a,b in zip(x,y)));distance=sum(a!=b for x,y in zip(truth,far['text'])for a,b in zip(x,y));cp=G/f'outputs/ambiguity_{r["label"]}.json';write(cp,dict(planted=truth,planted_key=saved['naming'],planted_classmap=saved['classmap'],alternative=far,ciphertext=ct,anchors=anchors));rows.append(dict(recipe=r['recipe'],case=idx,provided_action_classes=True,exact_conditional_classes=len(witnesses),farthest_planted_distance=distance,allowed_errors_at98percent=20,disjoint98percent_balls=distance>40,smallest_conditional_glyph_anchor_count=len(anchors),anchors=anchors,minimum_cardinality_search=trials,remaining_class_count=1,certificate=pin(cp)))

 unrestricted=[]
 for row in read(R/'POWER_CP1086.json')['rows']:
  for c in row['calls']:
   if c['kind']!='plant':continue
   saved=read(ROOT/c['development']['path']);ct=saved['ciphertext'];m=saved['recipe'];truth=saved['plaintext'];o=read(ROOT/c['call']['output']['path'])
   for j,w in enumerate(o['witnesses']):
    distance=sum(a!=b for x,y in zip(truth,w['text'])for a,b in zip(x,y))
    if not distance:continue
    assert literal(m['bank'],m['actions'],truth,saved['naming'],saved['classmap'])==ct
    assert literal(m['bank'],m['actions'],w['text'],w['naming'],w['classmap'])==ct
    p=G/f'outputs/unrestricted_ambiguity_{row["recipe"]}{c["case"]}_{j}.json';write(p,dict(planted=truth,planted_key=saved['naming'],planted_classmap=saved['classmap'],alternative=w,ciphertext=ct));unrestricted.append(dict(recipe=row['recipe'],case=c['case'],hamming_distance=distance,disjoint98percent_balls=distance>40,exact_both_key_reencryption=True,certificate=pin(p)))
 write(R/'OBSTRUCTION1086.json',dict(rows=rows,unrestricted_witness_pairs=unrestricted,scope='ExactfinitePORT7namingambiguitywithallactionclassesrevealed;everyalternativeisakey/textthatreencryptsexactly. Minimalanchorsareprovedonlywithinthecompletedconditionalmatchingclassset,notgloballyunderunknownhistories. A distance>40givesdisjoint98percentballsforanunrestrictedplaintextprior;itdoesnotexcludeacorpus/languagepriorfromselectingtheplantedmember. OtherunrestrictedfamiliesremainUNKNOWN;noclass-explosiontheoremisclaimed.',sufficient_restriction='Revealedactionclassesalonegiveuniqueplaintextin9completeddevelopmentcases;PORT7addsthecertifiedminimumconditionalnaminganchors. H27case1stillcappedwiththeclasssequencegiven.',no_gate_credit=True));clock('obstruction_complete',certificates=len(rows));checkpoint('certify conditional PORT7 ambiguity and minimum naming anchors')
if __name__=='__main__':main()
