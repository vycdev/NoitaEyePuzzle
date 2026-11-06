"""Independently replay synthetic source/key seeds, never any Eye input."""
from ls1101_common import *
from ls1101_independent import encode,keyseed
from ls1101_geometry import equality_plan,input_plan

def main():
 clock('stage5_replay_before');fresh=(R/'FRESH_PLANTS1101.json').exists()
 plants=read(R/'FRESH_PLANTS1101.json' if fresh else ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 sources=read(R/'SOURCES1101.json' if fresh else ROOT/'results/bankfirst_1092_20261106/SOURCES1092.json')['books']
 dest=G/'seed_replay';assert not dest.exists();(dest/'books').mkdir(parents=True)
 form=read(ROOT/'results/crib_rung_20261102/FORM.json');code=ast.parse((ROOT/'scripts/jl964_source.py').read_text())
 topo=ast.literal_eval(next(n.value for n in code.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPO' for t in n.targets)));rows=[]
 for row,book in zip(plants,sources):
  i=row['plant'];bid=row['book'];assert bid==book['book'];assert sha(ROOT/book['normalized']['path'])==book['normalized']['sha256']
  (dest/'books'/f'text{bid}.txt').write_bytes((ROOT/book['normalized']['path']).read_bytes())
  ns=definitions(ROOT/'scripts/jl964_source.py',{'book','choose','context_groups','draw'},dict(G=dest,FORM=form,equality_plan=equality_plan,CACHE={},BOOKIDS=[bid]*4,TOPO=topo))
  seeds=(1101101000+i,1101201000+i,1101111000+i,1101123000+i) if fresh else (1092101000+i,1092201000+i,1092111000+i,1092123000+i)
  src=ns['draw'](0,seeds[0]);key=keyseed(seeds[1]);rng=random.Random(seeds[2]);a=rng.randrange(1,83);b=rng.randrange(83);key['D']=[(a*q+b)%83 for q in range(83)]
  p=dict(id=f'plant{i}',N=83,A=27,K=3,cipher=encode(key,src['pt']),tree=form['tree'],passages=form['passages'],full_size=True,solver_seed=seeds[3],language='en',crib=src['pt'],fixed={});p['class_digest']=digest(input_plan(p))
  t=dict(source=src,key=key,affine=[a,b],seeds=dict(source=seeds[0],key=seeds[1],naming=seeds[2]) if fresh else dict(seeds=seeds[0],key_seeds=seeds[1],naming_seeds=seeds[2]))
  for kind,obj,expected in [('inputs',p,row['input']),('answers',t,row['answer'])]:
   target=dest/kind/f'plant{i}.json';write(target,obj);assert sha(target)==expected['sha256'],target;rows.append(pin(target))
 write(R/'SEED_REPLAY1101.json',dict(passed=True,fresh1101_plants=4 if fresh else 0,prior1092_plants=0 if fresh else 4,characters=4108,files=rows,independent_forward_encoder=True,independent_key_sampler=True,fresh_not_reached_reason=None if fresh else 'Pilot below2/4; no fresh generation or seed replay applicable. Prior exposed plants replayed instead.'))
 clock('stage5_replay_checkpoint',fresh=fresh,plants=4)
if __name__=='__main__':main()
