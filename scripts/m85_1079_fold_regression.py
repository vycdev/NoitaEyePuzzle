"""Additional fixed-engine coverage after inspecting the preserved old prefix.
No historical plant is solved or regraded; no Eye input is opened.
"""
from m85_1079_solver import *
from m85_1079_fold_model import forward
from m85_1079_nulls import canon

def main():
 clock('closeout_repeated_prefix_regression_start');frozen=read(R/'FOLD_FREEZE1079.json');assert sha(G/'fold')==frozen['binary']['sha256'];rows=[]
 for i,prefix in enumerate([[0,0,2],[0,2,0],[0,2,2],[26,26,0]]):
  ss=1079600100+i;rng=random.Random(ss);key=rng.randrange(531360);pt=[[rng.randrange(27)for _ in range(n)]for n in L];pt[0][:3]=prefix;ct=forward(key,pt);aa,bb=[(3,11),(17,26),(42,70),(81,1)][i];sig=[(aa*y+bb)%83 for y in range(83)];named=[[sig[y]for y in r]for r in ct]
  old,oc=solve('FOLDMOB',ct,f'fold_regression_oracle{i}',mode='affine',cap=120,limit=100000,binary=ROOT/'generated/fm1077/affine',extra=['1']);new,nc=solve('FOLDMOB',named,f'fold_regression_new{i}',mode='affine',cap=120,limit=100000,extra=['0',str((aa-1)*83+bb)]);expected={(w['key'],tuple(map(tuple,w['text'])))for w in old['witnesses']};actual={(w['key'],tuple(map(tuple,w['text'])))for w in new['witnesses']};assert old['status']==new['status']=='COMPLETE'and expected==actual and (key,tuple(map(tuple,pt)))in actual
  rows.append(dict(seed=ss,prefix_source=prefix,first3pattern=canon(ct[0][:3]),whole_reset_domain=531360,nonempty=True,witnesses=len(actual),complete_key_text_sets_equal=True,oracle=oc,optimized=nc))
 write(R/'POSTFREEZE_FOLD_PREFIX_REGRESSION1079.json',dict(purpose='Preserved1077problematic first3glyphs are41,55,55(pattern0,1,1). Existing four prefreeze cases cover0,1,0and marker repeats. Add XYY,XXY,XXXand fixed-marker repeats against full scans without changing frozen engine, settings, gates or Eye outcomes.',frozen_binary_unchanged=pin(G/'fold'),cases=rows,old1077plant_not_solved_or_regraded=True,eye_read=False))
 clock('closeout_repeated_prefix_regression_complete');checkpoint('cover XYY XXY XXX and marker prefixes with unchanged frozen FOLD engine')
if __name__=='__main__':main()
