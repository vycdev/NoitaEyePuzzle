"""Fresh joined-prose plants with 1065 geometry; no target inputs."""
from cc1071_rule import *
definitions(ROOT/'scripts/rt1065_controls.py',{'opening','lcp','plaintext','encode'},globals())
definitions(ROOT/'scripts/rt1052_physical.py',{'keyspace','encrypt','decode_legal'},globals())
def old_actions(kind,key):
    # Load scientific definitions only, never their bookkeeping imports.
    ns=dict(globals());tree=ast.parse((ROOT/'scripts/m82_1061_models.py').read_text())
    nodes=[n for n in tree.body if not isinstance(n,(ast.Import,ast.ImportFrom))]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen1061_recipes_readonly','exec'),ns)
    return [ns['action'](kind,key,a) for a in range(27)]
def make_key(kind,seed):
    rng=random.Random(seed)
    if kind=='A4':
        w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
        return dict(kind=kind,w=w,q=q)
    reset=list(range(83));rng.shuffle(reset);bank=[3*a for a in range(27)]
    if kind in ['RAIL3','SD_SWAP']:
        key=[rng.randrange(27),rng.randrange(25 if kind=='RAIL3' else 27),rng.randrange(83)]
        actions=old_actions(kind,key)
    else:
        key=None;actions=[]
        for a in range(27):
            slope=rng.randrange(1,83) if kind=='AFFINE83' else rng.choice([-1,1])
            allowed=[b for b in range(83) if bank[a] not in {(slope*x+b)%83 for x in bank}]
            shift=rng.choice(allowed);actions.append([(slope*x+shift)%83 for x in range(83)])
    assert all(bank[a] not in {actions[a][x] for x in bank} for a in range(27)), 'universal no-double witness'
    return dict(kind=kind,actions=actions,bank=bank,reset=reset,recipe_key=key)
def emit(key,text):
    if key['kind']=='A4':return encrypt(key['w'],key['q'],text,27)
    return encode(key['actions'],key['bank'],key['reset'],text)[0]
def prepare_sources():
    inv=read(G/'freshness_1071_inventory.json');hashes=set(inv['hashes']);r=read(R/'RESERVATIONS1071.json');rows=[];reject=[]
    for role,count in [('stage2_candidate',12),('stage4_candidate',3)]:
        for b in r['books']:
            if b['role']!=role:continue
            bid=b['book'];url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/pg{bid}.txt'
            try:
                if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=35).read())
                raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw);assert lang and 'English' in lang[1]
                lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
                norm=unicodedata.normalize('NFKD',raw[lo.end():hi.start()]).encode('ascii','ignore').decode().lower();norm=' '.join(re.sub('[^a-z]+',' ',norm).split());assert len(norm)>20000
                np=G/f'books/A27_{bid}.txt';np.write_text(norm+'\n');collapsed=hashlib.sha256(norm.replace(' ','').encode()).hexdigest()
                assert not ({sha(p),sha(np),collapsed}&hashes),'prior source hash'
                assert not any(c['raw']['sha256']==sha(p) or c['collapsed_sha256']==collapsed for c in rows),'duplicate own book'
            except (OSError,AssertionError,UnicodeError) as e:
                reject.append(dict(book=bid,error=str(e)));continue
            rows.append(dict(book=bid,role=role,url=url,raw=pin(p),normalized=pin(np),collapsed_sha256=collapsed,characters=len(norm)))
            if sum(z['role']==role for z in rows)==count:break
        assert sum(z['role']==role for z in rows)==count,('Reserved English sources insufficient',role,reject)
    write(R/'SOURCES1071.json',dict(books=rows,rejected=reject,before_any_fresh_plant=True));return rows
def generate():
    clock('stage2_before')
    freeze=read(R/'CERTRULE1071.json');assert freeze['status']=='FROZEN'
    assert not (R/'VALIDATION_PLANTS1071.json').exists(),'No second fresh cohort'
    sources=prepare_sources()
    genfreeze=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_fresh_plant=True,rule=pin(R/'CERTRULE1071.json'),generator=pin(Path(__file__)),sources=pin(R/'SOURCES1071.json'),families=['RAIL3','RAIL3','SD_SWAP','SD_SWAP']+['A4']*4+['AFFINE83']*2+['DIHEDRAL83']*2,no_doubles='RAIL3/SD_SWAP original legal action; A4 physical chart; affine/dihedral each source action selected uniformly among shifts whose inverse image of its reader lies outside bank. Each guarantees no adjacent equality for all source pairs.',null_law='Four paired histogram-matched post-opening shuffles of plants0,4,8,10; retain opening through largest fork+1, every body histogram, machine/key/reset, framing and universal no-double. No imposed post-opening copies. Chance equality is measured, no output-driven redraw.',joint_entry='CORES_SOUND only; no solver price if weak.',seeds=dict(source=1071100000,key=1071200000,null=1071300000))
    write(R/'GENERATOR_FREEZE1071.json',genfreeze)
    checkpoint('Pin fresh copy-core validation generator and sources before plants',['scripts/cc1071_plants.py','results/copy_cores_1071_20261105'])
    rows=[]
    for i,kind in enumerate(genfreeze['families']):
        book=sources[i];text,windows=plaintext(1071100000+i,Path(book['normalized']['path']).read_text().strip());key=make_key(kind,1071200000+i);ct=emit(key,text)
        assert list(map(len,ct))==L and all(x!=y for row in ct for x,y in zip(row,row[1:]));assert all(lcp(ct[a],ct[b])==opening(a,b) for a,b in itertools.combinations(range(9),2))
        ip=G/f'inputs/plant{i}.json';ap=G/f'answers/plant{i}.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=text,key=key,windows=windows,book=book['book']))
        rows.append(dict(id=f'plant{i}',kind='plant',family=kind,book=book['book'],source_seed=1071100000+i,key_seed=1071200000+i,input=pin(ip),answer=pin(ap)))
    for n,i in enumerate([0,4,8,10]):
        parent=read(rows[i]['answer']['path']);rng=random.Random(1071300000+n);text=[]
        for j,body in enumerate(parent['plaintext']):
            cut=max(opening(min(j,k),max(j,k)) for k in range(9) if j!=k)+1;tail=body[cut:];rng.shuffle(tail);text.append(body[:cut]+tail)
        assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(text,parent['plaintext']))
        assert all(lcp(text[a],text[b])==opening(a,b) for a,b in itertools.combinations(range(9),2))
        ct=emit(parent['key'],text);assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
        ip=G/f'inputs/null{n}.json';ap=G/f'answers/null{n}.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=text,key=parent['key'],parent=i))
        rows.append(dict(id=f'null{n}',kind='null',family=rows[i]['family'],source_seed=1071300000+n,input=pin(ip),answer=pin(ap)))
    write(R/'VALIDATION_PLANTS1071.json',dict(cases=rows,plants=12,nulls=4,generated_after_rule_freeze=True,rule_sha256=sha(R/'CERTRULE1071.json')))
    clock('stage2_inputs_sealed',plants=12,nulls=4)
def apply():
    clock('stage2_blind_apply_before');rule=read(R/'CERTRULE1071.json')['selected']['rule'];rows=[]
    for case in read(R/'VALIDATION_PLANTS1071.json')['cases']:
        p=case['input'];assert sha(p['path'])==p['sha256'];packet=read(p['path'])['ciphertext'];hits=detect(packet);assert hits==independent_detect(packet)
        out=certify(packet,hits,rule);out['detected']=hits;op=G/f'outputs/{case["id"]}.json';write(op,out);rows.append(dict(id=case['id'],output=pin(op),detected=len(hits),certified=len(out['cores'])))
    write(R/'OUTPUT_SEAL1071.json',dict(cases=rows,answers_read_by_application=False,utc=dt.datetime.now(dt.timezone.utc).isoformat(),rule_sha256=sha(R/'CERTRULE1071.json')))
    clock('stage2_outputs_sealed',calls=len(rows))
    checkpoint('Seal all sixteen frozen copy-core outputs before fresh grading',['results/copy_cores_1071_20261105'])
def evaluate():
    clock('stage2_grade_before');cases=read(R/'VALIDATION_PLANTS1071.json')['cases'];outs=read(R/'OUTPUT_SEAL1071.json')['cases'];rows=[]
    for case,out in zip(cases,outs):
        assert case['id']==out['id'];assert sha(out['output']['path'])==out['output']['sha256'];assert sha(case['answer']['path'])==case['answer']['sha256']
        g=grade(read(out['output']['path'])['cores'],read(case['answer']['path'])['plaintext']);rows.append(dict(id=case['id'],kind=case['kind'],family=case['family'],**g))
    total=pooled([r for r in rows if r['kind']=='plant']);nullwindows=sum(r['windows'] for r in rows if r['kind']=='null')
    sound=total['false_position_rate'] is not None and total['false_position_rate']<=.02 and total['plants_with_no_false_window']>=10 and total['retention']>=.5 and nullwindows<=1
    write(R/'FRESH_RESULT1071.json',dict(verdict='CORES_SOUND' if sound else 'CORES_WEAK',pooled=total,null_windows=nullwindows,rows=rows,criteria=read(R/'CERTRULE1071.json')['fresh_success']))
    clock('stage2_complete',verdict='CORES_SOUND' if sound else 'CORES_WEAK',pooled=total,null_windows=nullwindows)
if __name__=='__main__':
    dict(generate=generate,apply=apply,evaluate=evaluate)[sys.argv[1]]()
