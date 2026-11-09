"""Postprocess existing frozen call seals: a direct S2 reset-copy contradiction.

No solver or new Eye/parent source read. This exports the rejecting constraint
from already sealed calls as required by the task. It never changes a verdict.
"""
from ac1217_models import *

def main():
 clock('stage5_export_existing_call_certificates');ds={d['name']:d for d in read(R/'HYBRIDS1217.json')['hosts']};pairs=[(a,b)for group in(range(3),range(3,9))for a,b in itertools.combinations(group,2)]
 # Model-only proof/control before examining any existing call input.
 checks=0
 for d in ds.values():
  for k in range(16):
   for a,b in pairs:
    assert local(a,ALIGN[a])==local(b,ALIGN[b])==0
    for letter in range(27):assert emit(d,k,a,ALIGN[a],0,letter)==emit(d,k,b,ALIGN[b],0,letter);checks+=1
 sk=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2'];classes={tuple(cell):j for j,cl in enumerate(sk)for cell in cl};rows=[];positives=[]
 tags=[]
 for route,name in [('gated','EYE1217'),('tail','TAIL1217')]:
  for rr in read(R/(name+'.json'))['rows']:
   d=ds[rr['name']];prefix='Eye_'if route=='gated'else'tail_Eye_';tags.append((d,prefix+d['name']))
   for j,_ in enumerate(rr['parents']):tags.append((d,('parent_'if route=='gated'else'tail_parent_')+d['name']+'_'+str(j)))
   if route=='gated':
    for j,_ in enumerate(rr['contrasts']):positives.append((d,'contrast_'+d['name']+'_'+str(j)))
 for d,tag in tags+positives:
  seal=read(R/('SEAL_'+tag+'.json'));ip=ROOT/seal['input']['path'];op=ROOT/seal['output']['path'];assert pin(ip)==seal['input']and pin(op)==seal['output'];spec=read(ip);out=read(op);ct=spec['ct'];cert=None
  for a,b in pairs:
   for j in range(34):
    left=(a,ALIGN[a]+j);right=(b,ALIGN[b]+j)
    assert all(classes[(a,ALIGN[a]+u)]==classes[(b,ALIGN[b]+u)]for u in range(j+1))
    if ct[left[0]][left[1]]!=ct[right[0]][right[1]]:
     cert=dict(constraint='RESET_COPY_REQUIRES_IDENTICAL_GLYPHS',left=list(left),right=list(right),copy_offset=j,copy_entrances=[[a,ALIGN[a]],[b,ALIGN[b]]],left_glyph=ct[left[0]][left[1]],right_glyph=ct[right[0]][right[1]],S2_equal_prefix_length=j+1,all16orientations=True,all83factorial_namings=True);break
   if cert:break
  if(d,tag)in positives:assert cert is None and out['status']=='SAT';continue
  assert cert is not None and out['status']=='UNSAT'and out['branches']==0,(tag,cert,out['status']);rows.append(dict(name=d['name'],tag=tag,sealed_input=seal['input'],sealed_output=seal['output'],certificate=cert,seconds=out['seconds'],solver_status_unchanged=True))
 dump('DEATH_CERTIFICATES1217',dict(status='PASS',utc=utc(),theorem='At each copied-core entrance the inherited1216schedule resets both letter memory and atlas clock to the same0. S2 equates every source letter of a copied prefix. Induction therefore keeps states, local clocks, stencil slots, physical sites and emitted glyphs identical across that prefix for any shared orientation and naming. The first unequal sealed glyph pair contradicts this necessary equality. This proof is independent of language, naming search, mechanical orientation and which of the frozen seven memory laws is used.',model_checks=checks,rows=rows,SAT_legal_contrasts_checked=len(positives),no_new_Eye_or_parent_source_contact=True,no_new_solver_call=True,scope='Exactly the frozen common atlas/reset plus literal-copy S2hypotheses. It does not reject an isomorphism-only plaintext relation or the unmodified1216hosts with different source assumptions.',next='Test public body-specific suffix atlas permutations on fresh synthetic plants, retaining the exact S2copy decoder and existing prefix admission. Such permutations can make equal copied text emit isomorphic rather than identical glyph blocks.'))
 checkpoint('stage5 export direct reset-copy contradiction certificates from22sealed calls')
 print(json.dumps(dict(calls=len(rows),positive_contrasts=len(positives),model_checks=checks,coordinates=sorted({tuple(x['certificate']['left']+x['certificate']['right'])for x in rows}))))
if __name__=='__main__':main()
