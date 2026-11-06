"""Regenerate exact964 and1088 synthetic packets into NEW owned storage."""
from jp1088_common import *
from jp1088_geometry import equality_plan,input_plan
from jp1088_recount import encode
import argparse,urllib.request
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=G/'seed_replay');a=ap.parse_args()
    dest=a.output.resolve();assert dest.is_relative_to(G.resolve()) and not dest.exists()
    # Do not open the1088 answer commitment before the formal output is sealed.
    assert (G/'benchmark/K_fresh1088_soft.seal.json').is_file() or (
        (R/'RECOUNT1088.json').is_file() and read(R/'RECOUNT1088.json')['passed']), 'FORMAL_FRESH_OUTPUT_NOT_SEALED'
    dest.mkdir(parents=True);(dest/'books').mkdir()
    oldbooks=read(OLD/'BOOKS.json')['rows'];fresh=read(R/'FRESH1088.json')
    ownbook=next(x for x in read(R/'SOURCES1088.json')['books'] if x['status']=='SELECTED')
    pins=[]
    for book in oldbooks+[dict(book=fresh['book'],url=ownbook['url'],normalized_sha256=ownbook['normalized']['sha256'],raw_sha256=ownbook['raw']['sha256'])]:
        bid=book['book'];out=dest/'books'/f'text{bid}.txt'
        original=OLD/'generated/books'/out.name if bid!=fresh['book'] else G/'books'/out.name
        if original.exists():text=original.read_text()
        else:
            data=urllib.request.urlopen(book['url'],timeout=40).read();assert hashlib.sha256(data).hexdigest()==book['raw_sha256']
            raw=data.decode('utf-8-sig');s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
            assert s and e;text=re.sub('[^a-z]+',' ',raw[s.end():e.start()].lower()).strip()
        out.write_text(text);assert sha(out)==book['normalized_sha256'];pins.append(pin(out))
    form=read(ROOT/'results/crib_rung_20261102/FORM.json')
    sourcecode=ast.parse((ROOT/'scripts/jl964_source.py').read_text())
    topo=ast.literal_eval(next(n.value for n in sourcecode.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPO' for t in n.targets)))
    names={'book','choose','context_groups','draw'}
    builder=definitions(ROOT/'results/crib_rung_20261102/pins/sampler867.py',{'build_key'})['build_key']
    packets=[];answers=[];files=[];metadata=read(OLD/'INPUTS.json')
    for i,(name,bid,seed,naming) in enumerate([('plant0',30160,964101000,964111000),('plant1',30162,964101001,964111001),('null',209,964171000,964181000)]):
        ns=definitions(ROOT/'scripts/jl964_source.py',names,dict(G=dest,FORM=form,equality_plan=equality_plan,CACHE={},BOOKIDS=[bid]*4,TOPO=topo))
        src=ns['draw'](0,seed);key=builder(seed+100000);rng=random.Random(naming);aa=rng.randrange(1,83);bb=rng.randrange(83)
        if i<2:key['D']=[(aa*q+bb)%83 for q in range(83)]
        p=dict(id=name,N=83,A=27,K=3,cipher=encode(key,src['pt']),tree=form['tree'],passages=form['passages'],full_size=True,
               solver_seed=964120000+i,language='en',crib=[[-1]*n for n in L]);p['class_digest']=digest(input_plan(p))
        t=dict(source=src,key=key,affine=[aa,bb],input_digest=digest(p));packets.append(p);answers.append(t)
        old=next(x for x in metadata['jobs'] if x['id']==name)
        for kind,obj in [('inputs',p),('answers',t)]:
            target=dest/kind/(name+'.json');write(target,obj)
            expected=old['input' if kind=='inputs' else 'answer']['sha256'];assert sha(target)==expected,(name,kind)
            files.append(pin(target))
    for arm in metadata['arms']:
        tag=arm['id'];idx=2 if tag.startswith('NULL') else 0 if tag.endswith('plant0') else 1
        mode=tag[-1] if idx==2 else tag.split('_')[0];p=copy.deepcopy(packets[idx]);p['arm']=tag;p['fixed']={}
        if mode in ('K','KL'):p['crib']=copy.deepcopy(answers[0 if idx==2 else idx]['source']['pt'])
        if mode=='KL':p['affine_prior']=True
        if mode=='L':
            dd=answers[idx]['key']['D']
            if idx==2:
                rng=random.Random(964191000);aa=rng.randrange(1,83);bb=rng.randrange(83);dd=[(aa*q+bb)%83 for q in range(83)]
            p['fixed']['D']=dd
        out=dest/'inputs'/(tag+'.json');write(out,p);assert sha(out)==arm['input_sha256'];files.append(pin(out))
    for row in read(R/'HISTORICAL_CUBES1088.json')['calls']:
        p=read(dest/'inputs'/(row['arm']+'.json'));p['cube']=row['cube']
        out=dest/'benchmark_inputs'/(row['id']+'.json');write(out,p);assert sha(out)==row['input']['sha256'];files.append(pin(out))
    for row in read(R/'LATENT_AFFINE_PLAN1088.json')['rows']:
        i=int(row['arm'][-1]);p=copy.deepcopy(packets[i]);p['fixed']={};p['affine_prior']=True;p['cube']=row['cube']
        if row['rung']=='P2_KL':
            for b,n in enumerate([48,48,48,10,18,10,40,40,40]):p['crib'][b][:n]=answers[i]['source']['pt'][b][:n]
        out=dest/'benchmark_inputs'/(row['id']+'.json');write(out,p);assert sha(out)==row['input']['sha256'];files.append(pin(out))
    for row in read(R/'BENCHMARK1088.json')['rows']:
        if row['rung'] not in ('P2','P0'):continue
        i=int(row['arm'][-1]);p=copy.deepcopy(packets[i]);p['fixed']={};p['cube']=row['cube']
        if row['rung']=='P2':
            for b,n in enumerate([48,48,48,10,18,10,40,40,40]):p['crib'][b][:n]=answers[i]['source']['pt'][b][:n]
        out=dest/'benchmark_inputs'/(row['id']+'.json');write(out,p);assert sha(out)==row['call']['input']['sha256'];files.append(pin(out))
    ns=definitions(ROOT/'scripts/jl964_source.py',names,dict(G=dest,FORM=form,equality_plan=equality_plan,CACHE={},BOOKIDS=[fresh['book']]*4,TOPO=topo))
    src=ns['draw'](0,1088101000);key=builder(1088201000);rng=random.Random(1088111000);aa=rng.randrange(1,83);bb=rng.randrange(83)
    key['D']=[(aa*q+bb)%83 for q in range(83)]
    p=dict(id='fresh1088',N=83,A=27,K=3,cipher=encode(key,src['pt']),tree=form['tree'],passages=form['passages'],full_size=True,
           solver_seed=1088123345,language='en',crib=src['pt'],fixed={},cube=dict(origin=key['read'][0],path=[],depth=0))
    p['class_digest']=digest(input_plan(p));h=dict(i=0,j=1,start=30,other_start=35,length=24,end=54,other_end=59);p['soft_passages']=[h]
    t=dict(source=src,key=key,affine=[aa,bb],false_passage=h,false_positions=sum(x!=y for x,y in zip(src['pt'][0][30:54],src['pt'][1][35:59])))
    for kind,obj,expected in [('fresh_inputs',p,fresh['input']),('fresh_answers',t,fresh['answer'])]:
        out=dest/kind/'fresh1088.json';write(out,obj);assert sha(out)==expected['sha256'];files.append(pin(out))
    receipt=dict(passed=True,files=files,books=pins,destination=str(dest.relative_to(ROOT)),
          no_historical_or_formal_output_changed=True,method='Pinned public normalized texts; extracted source draw and key sampler; independent forward physical encoding; exact serialized packet/answer SHA equality.')
    write(dest/'REPLAY_RESULT.json',receipt)
    if not (R/'SEED_REPLAY1088.json').exists():write(R/'SEED_REPLAY1088.json',receipt)
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<12600:
        clock('stage6_seed_replay_checkpoint',files=len(files),books=len(pins),passed=True)
    else:print(canon(dict(stage='historical_seed_replay',files=len(files),books=len(pins),passed=True,historical_receipts_unchanged=True)))
if __name__=='__main__':main()
