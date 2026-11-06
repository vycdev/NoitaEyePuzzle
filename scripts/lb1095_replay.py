"""Replay the four pinned exposed plants; no new1095 plants after control stop."""
from lb1095_common import *
from lb1095_geometry import equality_plan,input_plan
from lb1095_recount import encode,keyseed

def main():
 clock('stage5_replay_before')
 plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants'];sources=read(ROOT/'results/bankfirst_1092_20261106/SOURCES1092.json')['books']
 dest=G/'prior_seed_replay';assert not dest.exists();(dest/'books').mkdir(parents=True)
 form=read(ROOT/'results/crib_rung_20261102/FORM.json');code=ast.parse((ROOT/'scripts/jl964_source.py').read_text())
 topo=ast.literal_eval(next(n.value for n in code.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPO' for t in n.targets)))
 rows=[]
 for row,book in zip(plants,sources):
  i=row['plant'];bid=row['book'];assert bid==book['book'];assert sha(ROOT/book['normalized']['path'])==book['normalized']['sha256']
  bp=dest/'books'/f'text{bid}.txt';bp.write_bytes((ROOT/book['normalized']['path']).read_bytes())
  ns=definitions(ROOT/'scripts/jl964_source.py',{'book','choose','context_groups','draw'},dict(G=dest,FORM=form,equality_plan=equality_plan,CACHE={},BOOKIDS=[bid]*4,TOPO=topo))
  src=ns['draw'](0,1092101000+i);key=keyseed(1092201000+i);rng=random.Random(1092111000+i);a=rng.randrange(1,83);b=rng.randrange(83);key['D']=[(a*q+b)%83 for q in range(83)]
  p=dict(id=f'plant{i}',N=83,A=27,K=3,cipher=encode(key,src['pt']),tree=form['tree'],passages=form['passages'],full_size=True,solver_seed=1092123000+i,language='en',crib=src['pt'],fixed={});p['class_digest']=digest(input_plan(p))
  t=dict(source=src,key=key,affine=[a,b],seeds=dict(seeds=1092101000+i,key_seeds=1092201000+i,naming_seeds=1092111000+i))
  for kind,obj,expected in [('inputs',p,row['input']),('answers',t,row['answer'])]:
   target=dest/kind/f'plant{i}.json';write(target,obj);assert sha(target)==expected['sha256'];rows.append(pin(target))
 write(R/'SEED_REPLAY1095.json',dict(passed=True,prior_exposed_plants=4,prior_characters=4108,new1095_plants=0,new1095_seed_replay='NOT_APPLICABLE: FAILED_CONTROL before Stage3 generation',files=rows,independent_forward_encoder=True,independent_key_sampler=True,source_draw='Unchanged964 functions extracted into owned storage',outputs_sealed_before_replay=True))
 clock('stage5_replay_checkpoint',passed=True,prior_plants=4,new_plants=0)
if __name__=='__main__':main()
