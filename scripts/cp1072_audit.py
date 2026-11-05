"""Executable true-key copy-premise tests, without importing old task runtimes."""
from cp1072_common import *

OLD=ROOT/'results/m69c_989_20261103'
def m69_engine():
    ns=definitions(ROOT/'scripts/m69c_989_native.py',{'Native'},dict(G=OLD/'generated',flatten=lambda x:sum(x,[]),split=lambda x:[list(x[o:o+n])for o,n in zip(OFF,L)]))
    ns.update(MENU=(OLD/'generated/NSM989.txt').read_text().splitlines(),JAVA=read(OLD/'generated/JAVA_NEGATIVE989.json')['entries'],CACHE={})
    nodes=[n for n in ast.parse((ROOT/'scripts/m69c_989_engine.py').read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'MenuSeed','effective','load','Engine'}]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen989_classes_only','exec'),ns)
    return ns

def plant(seed):
    """All actual18 passage equalities and36 exact forks; no language premise."""
    rng=random.Random(seed);par=list(range(1027))
    def root(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    def union(x,y):par[root(x)]=root(y)
    for i,j,n in TREE:
        for t in range(n):union(OFF[i]+t,OFF[j]+t)
    maps=read(R/'MAPS1072.json')['detected_passages']
    for h in maps:
        for d in range(h['n']):union(OFF[h['i']]+h['s']+d,OFF[h['j']]+h['u']+d)
    unequal=collections.defaultdict(set)
    for i,j,n in TREE:
        x,y=root(OFF[i]+n),root(OFF[j]+n);assert x!=y;unequal[x].add(y);unequal[y].add(x)
    h=maps[0]
    x,y=root(OFF[h['i']]+h['t']),root(OFF[h['j']]+h['v']);assert x!=y
    unequal[x].add(y);unequal[y].add(x)
    values={}
    for r in sorted({root(i)for i in range(1027)},key=lambda r:-len(unequal[r])):
        values[r]=rng.choice([a for a in range(27)if a not in {values[q]for q in unequal[r]if q in values}])
    pt=[[values[root(o+t)]for t in range(n)]for o,n in zip(OFF,L)]
    framing(pt);assert all(equal(pt,m)for m in maps)
    return pt,maps,dict(seed=seed,source='Fresh locally generated integer symbols on the exact Eye fork/passage equality graph.',classes=len(values))

def equal(pt,h):return pt[h['i']][h['s']:h['t']]==pt[h['j']][h['u']:h['v']]
def variants(pt,maps):
    rows=[('base',pt,maps)]
    for d in [1,2,3]:
        m=copy.deepcopy(maps);m[0]['t']+=d;m[0]['v']+=d;m[0]['n']+=d
        assert not equal(pt,m[0]);rows.append((f'overextend{d}',pt,m))
    bad=copy.deepcopy(pt);h=maps[0]
    # Body0 appears in no other passage. This preserves every other copy cell.
    assert all(m['i']!=0 and m['j']!=0 for m in maps[1:])
    for t in range(h['s'],h['t']):bad[h['i']][t]=(bad[h['i']][t]+1)%27
    framing(bad);assert not equal(bad,h)and all(equal(bad,m)for m in maps[1:])
    rows.append(('noncopy',bad,maps));return rows

def native(binary,args,ct,label):
    packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
    ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';assert not op.exists();ip.write_text(packet)
    t=time.monotonic();p=subprocess.run([str(binary),*map(str,args)],input=packet,text=True,capture_output=True,check=True,timeout=90)
    op.write_text(p.stdout);out=json.loads(p.stdout)
    rec=dict(label=label,input=pin(ip),output=pin(op),seconds=time.monotonic()-t,args=args)
    with(G/'CALLS1072.jsonl').open('a')as f:f.write(canon(rec)+'\n')
    return out,rec

def build(name,path):
    copied=G/f'{name}.cpp';shutil.copyfile(path,copied);binary=G/name
    subprocess.run(['clang++','-O3','-std=c++17',str(copied),'-o',str(binary)],check=True)
    assert sha(copied)==sha(path)
    return binary,dict(name=name,original=pin(path),owned_copy=pin(copied),binary=pin(binary),source_identical=True)

def main():
    clock('stage1_before');assert(R/'PINS1072.json').exists()
    rows=[];builds=[]
    E=m69_engine();V=definitions(ROOT/'scripts/m69c_989_reference.py',{'Rand','ordering','tables','codec'})
    freeze=read(OLD/'FREEZE989.json');gates={r['id']:r for r in read(OLD/'GATE_RESULTS989.json')['rows']}
    for qi,q in enumerate(freeze['proposals']):
        if gates[q['id']]['label']!='GATED':continue
        clock('stage1_before_consumer',consumer=q['id'])
        pt,maps,source=plant(1072000000+qi);index=random.Random(1072010000+qi).randrange(*q['domain']);key=E['effective'](q['mode'],index)if q['mode']else index;e=E['Engine'](q['mode']);proof=[]
        for label,text,metadata in variants(pt,maps):
            ct=V['codec'](q['j'],key,text);assert e.codec(q['j'],index,text)==ct
            out=e.sweep(q['j'],ct,index,index+1,40);assert out['complete']and out['hits']==[index],(q['id'],label,out)
            assert V['codec'](q['j'],key,ct,True)==text and e.codec(q['j'],index,ct,True)==text
            framing(ct);ip=G/f'inputs/{q["id"]}_{label}.json';op=G/f'outputs/{q["id"]}_{label}.json'
            write(ip,dict(ciphertext=ct,passages=metadata));write(op,out)
            proof.append(dict(kind=label,true_key_kept=True,exact_reencryption=1027,input=pin(ip),output=pin(op),false_passages=sum(not equal(text,m)for m in metadata),no_doubles=all(a!=b for r in ct for a,b in zip(r,r[1:])),metadata_not_passed_to_solver=True))
        rows.append(dict(consumer=q['id'],classification='COPY_FREE',key=index,effective_seed=key,source=source,proof=proof,kernel='Key986::codec + exact initial-deal filter; sweep986/sweepmenu989',passage_equalities_enforced=[],opening_equalities_enforced=[],other='All1027 symbols must lie in the current27-reader image; every body reset; no crib or language score. Initial-deal filter checks only first1 leading/first4 delayed outputs of body0, an exact necessary legality test.',reject_correct_openings_but_false_passage=False))
    arith,rec=build('arith',clone(1)/'scripts/m81_1054_engine.cpp');builds.append(rec)
    deck,rec=build('deck',clone(2)/'scripts/m82_1061_engine.cpp');builds.append(rec)
    fold,rec=build('fold',clone(2)/'scripts/ss1062_engine.cpp');builds.append(rec)
    triple,rec=build('triple',clone(2)/'scripts/rt1065_decode_v3.cpp');builds.append(rec)
    D=definitions(clone(2)/'scripts/m82_1061_models.py',{'action','encode','permutation_unrank','wreath_element','wreath_generators','permutation_parity'})
    T=definitions(clone(2)/'scripts/rt1065_decode_v3.py',{'physical'},{'wreath_element':D['wreath_element'],'wreath_generators':D['wreath_generators']})
    A=definitions(clone(1)/'scripts/m81_1054_solver.py',{'physical'})
    for i,model in enumerate(['QROW','TRIROW','RAIL3','SD_SWAP','FOLD4','SD_TRIPLE']):
        clock('stage1_before_consumer',consumer=model);pt,maps,source=plant(1072020000+i)
        key=[7,5,11,23]if model in ['QROW','TRIROW']else 1072030000%2**24 if model=='SD_TRIPLE'else [3,4,19]
        proof=[]
        for label,text,metadata in variants(pt,maps):
            if model in ['QROW','TRIROW']:
                ct=A['physical'](model,key,text);args=[['QROW','TRIROW'].index(model),83,27,0,*key];binary=arith
            elif model=='SD_TRIPLE':ct=T['physical'](key,text);args=[27,27,2**24,0,key];binary=triple
            else:ct=D['encode'](model,key,text);args=[['FOLD4','RAIL3','SD_SWAP'].index(model),83,27,0,*key];binary=fold if model=='FOLD4'else deck
            out,call=native(binary,args,ct,f'{model}_{label}')
            kept=out['legal_keys']==1 and out['text']==text if model=='SD_TRIPLE'else out['keys']==[key]and out['plaintext']==text
            assert kept,(model,label,out)
            framing(ct);assert sum(map(len,text))==1027
            proof.append(dict(kind=label,true_key_kept=True,exact_reencryption=1027,call=call,false_passages=sum(not equal(text,m)for m in metadata),no_doubles=all(a!=b for r in ct for a,b in zip(r,r[1:])),metadata_not_passed_to_solver=True))
        rows.append(dict(consumer=model,classification='COPY_FREE',key=key,source=source,proof=proof,passage_equalities_enforced=[],opening_equalities_enforced=[],reject_correct_openings_but_false_passage=False,other='Every observed output must admit a lawful source symbol; reset each body; full forward finalizer for arithmetic/deck. SD_TRIPLE exactly intersects paid reset-digit domains. No map, passage, opening crib, source or language score reaches these kernels.'))
    write(R/'CONTROLS1072.json',dict(status='PASS',consumers=len(rows),true_key_tests=sum(len(x['proof'])for x in rows),builds=builds,classification_rule='COPY_FREE requires the same true key retained on baseline, each1/2/3letter right extension, and a replacement first passage; plus code proof of no passage parameter or comparison.',plant_scope='Exact lengths,36 opening forks,all18 actual passage source equalities at baseline. Mutation preserves17other passage equalities and every fork. Random source symbols are a functional control,not a language recovery gate. Ciphertext no-double facts recorded individually; no redraw or claimed natural source.'))
    write(R/'PREMISE1072.json',dict(status='PASS',consumers=rows,copy_dependent=[],unclear=[],old_empty_verdicts_conditional_on_copies=[],conclusion='Detected-copy premises affect source construction and invariant screens,not these finite native legality censuses. Old finite empty results stand within their frozen recipes/domains; no source-free group exclusion follows.',stage1_new_recovery_gate_credit=0,per_consumer_output_lists_not_decoded_as_Eye=True))
    clock('stage1_checkpoint',consumers=len(rows),classification='ALL_COPY_FREE',true_key_tests=sum(len(x['proof'])for x in rows))
if __name__=='__main__':main()
