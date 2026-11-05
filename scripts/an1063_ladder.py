"""Conditional untied P1 annealing ladder; never invoked after FALSE_LEGAL."""
from an1063_common import *
from an1063_continue import encode,opening_pairs
def build():
    assert read(R/'PILOT_GRADES1063.json')['ladder_admitted']
    clock('stage2_build_before')
    src=(ROOT/'scripts/tp1057_engine.cpp').read_text()
    src=src.replace('if(argc!=3)return 8;','if(argc!=4)return 8;root_slice=stod(argv[3]);')
    src=src.replace('void anneal(State root){','''double root_slice=0; bool sliced_unfinished=false;
struct AnnealMemory { bool initialized=false; vector<int> labels,sites; array<int,NN> q,bestq; Evaluation current,best; };
map<pair<int,int>,AnnealMemory> memories;
void anneal(State root){
 auto root_began=Clock::now();''')
    start=src.index(' vector<int> labels,sites;',src.index('void anneal(State root)'))
    end=src.index(' uniform_real_distribution<double>',start)
    src=src[:start]+''' auto& memory=memories[{keyword[0],keyword[1]}];
 auto& labels=memory.labels;auto& sites=memory.sites;auto& q=memory.q;
 auto& current=memory.current;auto& bestq=memory.bestq;auto& best=memory.best;
 if(!memory.initialized){
  for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);
  for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
  q=root.q;shuffle(sites.begin(),sites.end(),rng);
  for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
  current=evaluate(root,q);bestq=q;best=current;memory.initialized=true;
  cout<<"{\\"type\\":\\"chain_init\\",\\"keyword\\":["<<keyword[0]<<","<<keyword[1]<<",0,0]}"<<endl;
 }
'''+src[end:]
    assert src.count('while(!expired()){')==1
    src=src.replace('while(!expired()){','while(!expired() && (root_slice<=0 || chrono::duration<double>(Clock::now()-root_began).count()<root_slice)){')
    src=src.replace(' copy(keyword,keyword+4,best_word.begin());best_q=bestq;', ' if(root_slice>0 && !expired())sliced_unfinished=true;\n copy(keyword,keyword+4,best_word.begin());best_q=bestq;')
    src=src.replace('   State audit=initial;', '   auto root_started=Clock::now();\n   State audit=initial;')
    needle='   if(!capped&&!limited)keywords_finished++;'
    assert needle in src
    src=src.replace(needle,'''   cout<<"{\\"type\\":\\"root_finish\\",\\"keyword\\":["<<w0<<","<<w1<<",0,0],\\"seconds\\":"<<chrono::duration<double>(Clock::now()-root_started).count()<<",\\"elapsed\\":"<<chrono::duration<double>(Clock::now()-began).count()<<"}"<<endl;
   if(!capped&&!limited)keywords_finished++;''')
    src=src.replace('  for(auto word:root_order){','  for(int round=0;;round++){\n  for(auto word:root_order){')
    src=src.replace('  }\n done:', '  }\n  if(root_slice<=0 || !sliced_unfinished)break;\n  }\n done:')
    src=src.replace('(capped?"UNKNOWN":limited?"WITNESS_LIMIT":witnesses?"EXHAUSTIVE":"EMPTY")','(limited?"WITNESS_LIMIT":(capped||sliced_unfinished)?"UNKNOWN":witnesses?"EXHAUSTIVE":"EMPTY")')
    path=ROOT/'scripts/an1063_engine.cpp';path.write_text(src)
    subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(G/'engine')],check=True)
    write(R/'BUILD1063.json',dict(source=pin(path),binary=pin(G/'engine'),parent=pin(ROOT/'scripts/tp1057_engine.cpp'),changes='Identical P1 proposals, fitness, reheating and RNG. Optional per-root clock slice, persistent current/best chain state, cycling through all729roots until globalcap; root_finish timing; sliced incompleteness remains UNKNOWN. Untiedmode0, sameopening-equality components.',threads=1))
    clock('stage2_build_checkpoint')
def call(name,p,order=(),slice_seconds=0,arm=2,actions=None,model=None,expected_exit=0):
    ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';ep=G/f'outputs/{name}.err'
    assert not any(z.exists() for z in [ip,op,ep]),('no repeated native calls',name)
    base,extra=encode(p,0,[],opening_pairs(p['ct']),order,arm);ip.write_text(base+extra)
    began=time.monotonic()
    with ip.open() as fi,op.open('w') as fo,ep.open('w') as fe:
        z=subprocess.run([str(G/'engine'),str(actions or OLD/'generated/tables/A27.actions'),str(model or OLD/'generated/tables/A27_order5.bin'),str(slice_seconds)],stdin=fi,stdout=fo,stderr=fe,timeout=p['cap']+25)
    assert z.returncode==expected_exit,(name,z.returncode)
    out=[json.loads(line) for line in op.read_text().splitlines()]
    if expected_exit==0:assert out[-1]['type']=='summary'
    result=dict(name=name,input=pin(ip),output=pin(op),stderr=pin(ep),wall_seconds=time.monotonic()-began,cap=p['cap'],slice_seconds=slice_seconds,summary=out[-1] if out else None,exit_code=z.returncode,emissions=sum(v['type']=='witness' for v in out))
    with (G/'LADDER_NATIVE_CALLS1063.jsonl').open('a') as f:f.write(canon(result)+'\n')
    return result,out
def table(n,a):
    buf=bytearray()
    for x,k in itertools.product(range(a),repeat=2):
        _,h,moves=keyspace(n,a,x,k);inverse_h={v:j for j,v in h.items()}
        for move in moves:
            inverse_move={v:j for j,v in enumerate(move)};buf.extend(inverse_h[inverse_move[h[p]]] for p in range(n))
    p=G/f'tables/A{a}_N{n}.actions';p.write_bytes(buf);return p
def controls():
    clock('stage2_controls_before');rng=random.Random(1063100000);act=table(11,3);checks=[]
    for i in range(4):
        n,a=11,3;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
        text=[[rng.randrange(a) for _ in range(12)],[rng.randrange(a) for _ in range(11)]];text[1][:2]=text[0][:2]
        ct=encrypt(w,q,text,a,n);given=q[:]
        for y in rng.sample(range(n),3):given[y]=-1
        free=[y for y,v in enumerate(given) if v<0];sites=[v for v in range(n) if v not in given];expected=set()
        for x,k in itertools.product(range(a),repeat=2):
            for perm in itertools.permutations(sites):
                qq=given[:]
                for y,v in zip(free,perm):qq[y]=v
                if decode_legal([x,k,0,0],qq,ct,[[],[]],a,n) is not None:expected.add(((x,k,0,0),tuple(qq)))
        p=dict(n=n,a=a,ct=ct,cr=[[],[]],q=given,cap=2,limit=100000,enumerate_unused=1,seed=1063110000+i)
        for label,slice_seconds in [('A',0),('B',.01)]:
            z,out=call(f'control_{i}_{label}',p,slice_seconds=slice_seconds,arm=0,actions=act,model='-')
            got={(tuple(v['keyword']),tuple(v['q'])) for v in out if v['type']=='witness'}
            assert got==expected and z['summary']['status'] in ['EMPTY','EXHAUSTIVE']
            checks.append(dict(case=i,arm=label,keys=len(got),enumerated_tuples=54,call=z))
    full=[];faults=[]
    for i in range(2):
        rng=random.Random(1063120000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);text=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encrypt(w,q,text,27)
        p=dict(n=83,a=27,ct=ct,cr=text,q=q,dom=[[v] for v in w],seed=1063130000+i,cap=2)
        for label,slice_seconds in [('A',0),('B',.01)]:
            z,out=call(f'control_full{i}_{label}',p,slice_seconds=slice_seconds);h=next(v for v in out if v['type']=='witness')
            assert decode_legal(h['keyword'],h['q'],ct,text,27)==text
            assert encrypt(h['keyword'],h['q'],text,27)==ct;full.append(dict(case=i,arm=label,characters=1027,call=z))
        if i==0:
            bad=dict(p,q=q[:]);bad['q'][0]=bad['q'][1]
            z,_=call('control_fault_duplicate',bad,expected_exit=3);faults.append(dict(fault='duplicate card name',caught=True,call=z))
            bad=dict(p,cr=[r[:] for r in text]);bad['cr'][0][0]=(bad['cr'][0][0]+1)%27
            z,_=call('control_fault_crib',bad);assert not z['emissions'];faults.append(dict(fault='wrong supplied letter',caught=True,call=z))
            bad=dict(p,ct=[r[:] for r in ct]);bad['ct'][-1][-1]=(bad['ct'][-1][-1]+1)%83
            z,_=call('control_fault_ciphertext',bad);assert not z['emissions'];faults.append(dict(fault='wrong final puzzle symbol',caught=True,call=z))
    rng=random.Random(1063140000);ct=[[rng.randrange(83) for _ in range(n)] for n in L]
    p=dict(n=83,a=27,ct=ct,cr=[[] for _ in ct],seed=1063141000,cap=.1)
    incomplete,out=call('control_slice_unknown',p,order=[0],slice_seconds=.01)
    assert not incomplete['emissions'] and incomplete['summary']['status']=='UNKNOWN','Sliced stochastic remainder must not become an EMPTY proof'
    assert sum(v['type']=='chain_init' for v in out)==1 and sum(v['type']=='root_finish' for v in out)>=2,'Sliced root must keep its chain rather than initialize every turn'
    write(R/'CONTROLS1063.json',dict(status='PASS',reduced_complete_sets=checks,full_key_controls=full,faults=faults,sliced_incompleteness=incomplete,scope='Exact answer-set controls validate legality consumer and both root-policy settings. They do not prove stochastic search completeness.'))
    clock('stage2_controls_checkpoint',complete_sets=8,full_controls=4,faults=3)
if __name__=='__main__':globals()[sys.argv[1]]()
