"""One reserved fresh public-prose plant with a ranking-only false passage."""
from jp1088_common import *
from jp1088_geometry import equality_plan,input_plan,check
from jp1088_physical import physical
import urllib.request
FORM=read(ROOT/'results/crib_rung_20261102/FORM.json')
def main():
    clock('stage2_fresh_before');reservation=read(R/'RESERVATIONS1088.json');books=[];chosen=None
    for bid in reservation['reserved_ids']:
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
        try:
            if not p.exists():p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
            raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
            assert start and end and re.search(r'Language:\s*English\b',raw[:start.end()])
            txt=re.sub('[^a-z]+',' ',raw[start.end():end.start()].lower()).strip();assert len(txt)>50000
            q=G/'books'/f'text{bid}.txt';q.write_text(txt)
            books.append(dict(book=bid,url=url,raw=pin(p),normalized=pin(q),characters=len(txt),status='SELECTED'))
            chosen=bid;break
        except Exception as e:books.append(dict(book=bid,url=url,status='REJECTED',error=str(e)))
    assert chosen is not None,'PUBLIC_CORPUS_CANDIDATES_UNAVAILABLE'
    write(R/'SOURCES1088.json',dict(books=books,selected=chosen,freeze=pin(R/'FORMULATIONS1088.json')))
    seed=1088101000
    topo=next(n.value for n in ast.parse((ROOT/'scripts/jl964_source.py').read_text()).body
              if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPO' for t in n.targets))
    ns=definitions(ROOT/'scripts/jl964_source.py',{'book','choose','context_groups','draw'},
                   dict(FORM=FORM,equality_plan=equality_plan,CACHE={},BOOKIDS=[chosen]*4,
                        TOPO=ast.literal_eval(topo)))
    src=ns['draw'](0,seed)
    ks=definitions(ROOT/'results/crib_rung_20261102/pins/sampler867.py',{'build_key'})
    key=ks['build_key'](seed+100000);rng=random.Random(1088111000)
    a=rng.randrange(1,83);b=rng.randrange(83);key['D']=[(a*q+b)%83 for q in range(83)]
    ct=physical(key,src['pt']);assert check(ct)['passed']
    p=dict(id='fresh1088',N=83,A=27,K=3,cipher=ct,tree=FORM['tree'],passages=FORM['passages'],
           full_size=True,solver_seed=1088123345,language='en',crib=src['pt'],fixed={},
           cube=dict(origin=key['read'][0],path=[],depth=0))
    p['class_digest']=digest(input_plan(p))
    # The deliberately false candidate is outside every hard equality plan.
    h=dict(i=0,j=1,start=30,other_start=35,length=24,end=54,other_end=59)
    assert src['pt'][0][30:54]!=src['pt'][1][35:59]
    p['soft_passages']=[h]
    ip=G/'fresh_inputs/fresh1088.json';ap=G/'fresh_answers/fresh1088.json'
    write(ip,p);write(ap,dict(source=src,key=key,affine=[a,b],false_passage=h,
                             false_positions=sum(x!=y for x,y in zip(src['pt'][0][30:54],src['pt'][1][35:59]))))
    write(R/'SOURCE_USE1088.json',dict(reservation=pin(R/'RESERVATIONS1088.json'),
          used_ids=[chosen],books=[dict(book=chosen,seed=seed,role='fresh soft-fault plant')]))
    write(R/'FRESH1088.json',dict(seed=seed,book=chosen,input=pin(ip),answer=pin(ap),
          passage_policy='one deliberately false candidate in soft_passages; branch priority only, no equality or transport union',
          historical_recipe='964 word-window/context3 builder and867 key sampler extracted as functions into owned paths',
          controls_exposed=False,owner_gate_credit=0))
    clock('stage2_fresh_checkpoint',book=chosen,seed=seed)
if __name__=='__main__':main()
