"""Fresh four-book full-text puzzle benchmark after the frozen pilot gate."""
from bf1092_common import *
from bf1092_geometry import equality_plan,input_plan,check
from bf1092_physical import physical
from bf1092_calls import call
from bf1092_pilot import grade,ANATOMY
import urllib.request
FORM=read(ROOT/'results/crib_rung_20261102/FORM.json')
def generate():
    assert read(R/'PILOT1092.json')['passed']
    freeze=read(R/'BANKFIRST1092.json');books=[];plants=[]
    topo=ast.literal_eval(next(n.value for n in ast.parse((ROOT/'scripts/jl964_source.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPO' for t in n.targets)))
    builder=definitions(ROOT/'results/crib_rung_20261102/pins/sampler867.py',{'build_key'})['build_key']
    for i,bid in enumerate(read(R/'RESERVATIONS1092.json')['reserved_ids']):
        assert clock('stage2_before_source',plant=i)<115*60-1000
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rawpath=G/'books'/f'pg{bid}.txt';rawpath.parent.mkdir(exist_ok=True)
        rawpath.write_bytes(urllib.request.urlopen(url,timeout=30).read());raw=rawpath.read_text(encoding='utf-8-sig')
        start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
        assert start and end and re.search(r'Language:\s*English\b',raw[:start.end()]),('PUBLIC_SOURCE_NOT_ENGLISH',bid)
        txt=re.sub('[^a-z]+',' ',raw[start.end():end.start()].lower()).strip();assert len(txt)>50000,('PUBLIC_SOURCE_TOO_SHORT',bid)
        norm=G/'books'/f'text{bid}.txt';norm.write_text(txt)
        books.append(dict(book=bid,url=url,raw=pin(rawpath),normalized=pin(norm),characters=len(txt)))
        ns=definitions(ROOT/'scripts/jl964_source.py',{'book','choose','context_groups','draw'},dict(FORM=FORM,equality_plan=equality_plan,CACHE={},BOOKIDS=[bid]*4,TOPO=topo))
        seed=freeze['stage2']['seeds'][i];src=ns['draw'](0,seed);key=builder(freeze['stage2']['key_seeds'][i]);rng=random.Random(freeze['stage2']['naming_seeds'][i]);a=rng.randrange(1,83);b=rng.randrange(83);key['D']=[(a*q+b)%83 for q in range(83)]
        cipher=physical(key,src['pt']);assert check(cipher)['passed']
        p=dict(id=f'plant{i}',N=83,A=27,K=3,cipher=cipher,tree=FORM['tree'],passages=FORM['passages'],full_size=True,solver_seed=1092123000+i,language='en',crib=src['pt'],fixed={})
        p['class_digest']=digest(input_plan(p));ap=G/'fresh_answers'/f'plant{i}.json';write(ap,dict(source=src,key=key,affine=[a,b],seeds={k:freeze['stage2'][k][i] for k in ('seeds','key_seeds','naming_seeds')}))
        ip=G/'fresh_inputs'/f'plant{i}.json';write(ip,p)
        plants.append(dict(plant=i,book=bid,input=pin(ip),answer=pin(ap),true_origin=key['read'][0],wrong_origin=(key['read'][0]+1)%83,source_seed=seed))
    write(R/'SOURCES1092.json',dict(books=books,used_ids=[z['book'] for z in books]))
    write(R/'FRESH_PLANTS1092.json',dict(plants=plants,separation='Known-plaintext benchmark, source text deliberately supplied. Outputs sealed before evaluator answer reads; same-executor procedural separation, not technical blinding.',owner_gate_credit=0))
    return plants
def main():
    clock('stage2_before');plants=generate();rows=[]
    for row in plants:
        for arm,wrong,cap in [('KL',False,480),('KL',True,180),('K',False,240)]:
            assert clock('stage2_before_call',plant=row['plant'],arm=arm,wrong=wrong)<115*60-cap-30
            p=read(ROOT/row['input']['path']);p['cube']=dict(origin=row['wrong_origin'] if wrong else row['true_origin'],path=[],depth=0)
            if arm=='KL':p['affine_prior']=True
            name=f'fresh{row["plant"]}_{arm}_{"wrong" if wrong else "true"}'
            z,s=call(p,name,cap,'fulltext')
            if wrong:
                r=dict(name=name,status=z['status'],seconds=s['seconds'],call=s,anatomy={k:z[k] for k in ANATOMY if k in z},reencryption=False)
                if z['status']=='SAT':
                    from bf1092_run import verify
                    verify(p,z['key'],z['plaintext']);r['reencryption']=True;r['status']='WRONG_ORIGIN_SAT'
            else:r=grade(p,z,s,ROOT/row['answer']['path'])
            r.update(plant=row['plant'],arm=arm,wrong_origin=wrong);rows.append(r)
            write(R/'FULLTEXT_CHECKPOINT1092.json',dict(rows=rows));clock('stage2_call_checkpoint',name=name,status=r['status'],seconds=r['seconds'])
    tr=[z for z in rows if z['arm']=='KL' and not z['wrong_origin']];wr=[z for z in rows if z['wrong_origin']]
    passed=sum(z['status']=='RECOVERED' for z in tr)>=3 and sum(z['status']=='UNSAT' for z in wr)>=3
    write(R/'FULLTEXT1092.json',dict(passed=passed,verdict='FULLTEXT_RELIABLE' if passed else 'FULLTEXT_PARTIAL',rows=rows,recovered_plants=[z['plant'] for z in tr if z['status']=='RECOVERED'],owner_gate_credit=0))
    clock('stage2_checkpoint',passed=passed,true_recoveries=sum(z['status']=='RECOVERED' for z in tr),wrong_UNSAT=sum(z['status']=='UNSAT' for z in wr))
if __name__=='__main__':main()
