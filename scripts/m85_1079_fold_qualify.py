from m85_1079_solver import *
from m85_1079_fold_model import forward

def main():
 clock('stage4_repeated_prefix_qualification_start');rows=[];priced=None
 for i,(aa,bb)in enumerate([(2,7),(5,19),(31,80),(82,3)]):
  ss=1079600000+i;rng=random.Random(ss);key=rng.randrange(531360);pt=[[rng.randrange(27)for _ in range(n)]for n in L]
  # Three repeated-label prefix geometries, including the fixed-space marker.
  prefix=[[0,0,1],[0,0,1,0],[26,26,0],[0,0,1,26]][i];pt[0][:len(prefix)]=prefix;ct=forward(key,pt);assert len(set(ct[0][:3]))<3,'Engineering prefix must exercise repeated-label branch';sigma=[(aa*y+bb)%83 for y in range(83)];named=[[sigma[y]for y in r]for r in ct]
  old,oc=solve('FOLDMOB',ct,f'fold_oracle{i}',mode='affine',cap=120,limit=100000,binary=ROOT/'generated/fm1077/affine',extra=['1'])
  new,nc=solve('FOLDMOB',named,f'fold_new{i}',mode='affine',cap=120,limit=100000,extra=['0',str((aa-1)*83+bb)])
  expected={(w['key'],tuple(map(tuple,w['text'])))for w in old['witnesses']};actual={(w['key'],tuple(map(tuple,w['text'])))for w in new['witnesses']};assert old['status']==new['status']=='COMPLETE'and expected==actual and (key,tuple(map(tuple,pt)))in actual,(i,old['status'],new['status'],len(expected),len(actual))
  for w in new['witnesses']:assert forward(w['key'],w['text'],naming(w))==named
  rows.append(dict(seed=ss,paid_key=key,affine=[aa,bb],whole_resets=531360,first3pattern=ct[0][:3],prefix_source=prefix,nonempty=True,witnesses=len(actual),equal_complete_key_text_sets=True,oracle=oc,optimized=nc))
  if i==0:priced=named
 obj,pc=solve('FOLDMOB',priced,'fold_repeated_full6806_price',mode='affine',cap=120,limit=100000)
 write(R/'FOLD_CONTROLS1079.json',dict(cases=rows,all_pass=True,full_domain_price=pc,full6806complete=obj['status']=='COMPLETE'))
 write(R/'FOLD_FREEZE1079.json',dict(before_fresh_fold_plant=True,controls=pin(R/'FOLD_CONTROLS1079.json'),files=[pin(ROOT/'scripts'/v)for v in ['m85_1079_fold.cpp','m85_1079_fold_recipe.hpp','m85_1079_fold_model.py','m85_1079_campaign.py','m85_1079_solver.py','m85_1079_eye.py','m85_1079_sources.py']],binary=pin(G/'fold'),model='Exactly1077FOLDMOB, full531360PGL2(F81)resets and6806affine names, unchanged fixed source ranks, bank, actions, reset, source prior, owner rule,selector120secondcap100000key limit.',proof='For each numeric-affine map, find earliest prefix of body0 containing three distinct active labels below82. Let Ty be the unique projectivity taking(0,1,infinity)to these anchors. Apply inverseTy to all labels, retaining marker82. The normalized prefix may repeat or contain82. Enumerate all531360resets compatible with this canonical prefix once; cache each reset, unique decoded prefix, and state after the entire prefix. Verify each cached state on every remaining label of all9bodies. Reconstruct original reset Ty composed canonical reset. This is a bijection of the entire paid reset group; no source/label tuple or legal key is lost. If fewer than3active labels occur, retain full scan. Cache keys include the whole normalized prefix, so marker and repeated patterns are never conflated.',pilot_seed=1079700000,gate_seed=1079800000,eye_null_seed=1079960000,price=pc,selector_pin=pin(G/'readability27.npy'),owner_rule=read(R/'FREEZE1079.json')['owner_rule'],null_law='Retain1077commonuniform83labelpermutation, meaningful only in affine scope. Four plant nulls percohort andfourEyeparentnulls; any emitting/unresolved blocks,>=2NULL_LOOSE.',source_law=read(ROOT/'results/exact_census2_1075_20261105/FREEZE1075.json')['source_law'],scope='6806of83!namings; identity subset overlaps historical work, no new identity coverage credit. No1077cohort regraded.'))
 clock('stage4_repeated_prefix_qualified',full6806price=pc['seconds'],status=obj['status']);checkpoint('qualify FOLDMOB repeated prefixes against four full reset scans and freeze fresh affine campaign')
if __name__=='__main__':main()
