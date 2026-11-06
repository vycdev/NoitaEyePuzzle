"""Regenerate each fresh puzzle source/key into new owned storage after sealing."""
from bf1092_common import *
from bf1092_geometry import equality_plan,input_plan
from bf1092_recount import encode,keyseed
import argparse
def main():
    clock('stage5_replay_before')
    if not (R/'FRESH_PLANTS1092.json').exists():
        assert not read(R/'PILOT1092.json')['passed']
        write(R/'SEED_REPLAY1092.json',dict(status='NOT_APPLICABLE',fresh_plants=0,reason='BANKFIRST_WEAK stops before Stage2 generation. Historical key-seed/physical replay is in RECOUNT1092.'))
        return
    plants=read(R/'FRESH_PLANTS1092.json')['plants'];sources=read(R/'SOURCES1092.json')['books'];full=read(R/'FULLTEXT1092.json');assert len(full['rows'])==12
    dest=G/'seed_replay';assert not dest.exists();(dest/'books').mkdir(parents=True)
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
    write(R/'SEED_REPLAY1092.json',dict(passed=True,fresh_plants=4,files=rows,independent_forward_encoder=True,independent_key_sampler=True,source_draw='Unchanged964 functions extracted into owned replay storage',outputs_sealed_before_replay=True))
    clock('stage5_replay_checkpoint',passed=True,plants=4)
if __name__=='__main__':main()
