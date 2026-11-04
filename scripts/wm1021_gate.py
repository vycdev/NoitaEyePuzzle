"""One conditional fresh owner gate for the usable tolerant block arm."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_search import call
from wm1021_regenerate import strong
import urllib.request

def freeze():
    pilot=read(R/'PILOT1021.json')
    cell=next(c for c in pilot['cells']if c['design']=='BLK4_reverse'and c['consumer']=='gated')
    assert cell['qualified']
    assert read(R/'PUBLIC_MENU_DIAGNOSTIC1021.json')['entries_with_possible_first2']==0
    assert (R/'WHOLE_POWER1021.json').exists(),'Complete the conditional Stage3first'
    clock('stage4_freeze_before')
    # Refresh committed source-only identities; no runtime answer or Eye data.
    from wm1021_stage0 import metadata
    subprocess.run(['git','fetch','origin','main'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
    ref=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    names=subprocess.check_output(['git','ls-tree','-r','--name-only',ref,'results'],cwd=ROOT,text=True).splitlines()
    allowed=[p for p in names if len(Path(p).parts)==3 and re.search(r'(1004|100[6-9]|101[0-9]|1020)',Path(p).parts[1])
             and re.search(r'SOURCE|BOOK|RESERV|FRESHNESS|MODELS',Path(p).name,re.I)and p.endswith('.json')]
    write(G/'gate_metadata_allowlist.json',dict(ref=ref,paths=allowed))
    ids=set(read(R/'FRESHNESS1021.json')['excluded_ids']);hashes=set(read(R/'FRESHNESS1021.json')['excluded_hashes']);audit=[]
    for p in allowed:
        raw=subprocess.check_output(['git','show',ref+':'+p],cwd=ROOT)
        try:a,b=metadata(json.loads(raw))
        except ValueError:continue
        ids|=a;hashes|=b;audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),books=sorted(a)))
    ids.update(b['book']for b in read(R/'SOURCES1021.json')['books']);ids.update([77835,77020])
    write(G/'gate_source_audit.json',audit)
    choices=sorted(set(range(77000,79500))-ids);random.Random(1021500000).shuffle(choices)
    write(R/'GATE_RESERVATIONS1021.json',dict(before_plants=True,seed=1021500000,candidate_order=choices,
        metadata_sha256=sha(G/'gate_source_audit.json'),snapshot=ref))
    books=[];rejected=[]
    for bid in choices:
        guard(30,deadline=12900)
        try:
            p=G/f'books/gate_pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
            raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',raw,re.M)
            start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
            assert start and end and lang and lang[1].strip()=='English'
            body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower())
            text=' '.join(re.sub('[^a-z]+',' ',body).split());assert len(text)>50000
            normalized=hashlib.sha256(text.encode()).hexdigest()
            assert not {sha(p),normalized}&hashes
            q=G/f'books/GATE_A27_{bid}.txt';q.write_text(text)
            books.append(dict(book=bid,A=27,url=url,path=str(q.relative_to(ROOT)),raw_sha256=sha(p),normalized_sha256=sha(q),
                title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),characters=len(text)))
            ids.add(bid);hashes|={sha(p),normalized}
        except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
        if len(books)==4:break
    assert len(books)==4,'PUBLIC_GATE_SOURCE_TIME_LIMIT'
    write(R/'GATE_SOURCES1021.json',dict(books=books,rejected=rejected,before_plants=True))
    descriptor=read(LANE1/'results/tolerant_windows_1015_20261104/MENU1015.json')
    arm=next(a for a in descriptor['arms']if a['A']==27);mp=LANE1/arm['path'];assert sha(mp)==arm['sha256']
    menu=read(mp);mapped=[];spec=next(s for s in menu_designs()if s['id']=='BLK4_reverse')
    for kind in ['real','D1','D2']:
        for local,e in enumerate(menu[kind],1):
            original=[[ABC[27].index(c)for c in row]for row in e['prefixes']]
            assert list(map(len,original))==SHAPE
            full=[r+[-1]*(n-len(r))for r,n in zip(original,L)]
            mapped.append(dict(rank=len(mapped)+1,local_rank=local,kind=kind,id=e['id'],crib=known(full,SHAPE,spec)))
    write(G/'EYE_MENU1021.json',mapped)
    files={n:sha(ROOT/n)for n in ['scripts/wm1021_gate.py','scripts/wm1021_eye.py','scripts/wm1021_gated.cpp',
        'scripts/wm1021_search.py','scripts/wm1021_plants.py','scripts/tq1011_certificate.py','scripts/wm1021_physical.py',
        'scripts/wm1021_common.py','scripts/wm1021_designs.py','scripts/wm1021_models.py','scripts/wm1021_regenerate.py','scripts/wm1021_nulls.py']}
    gate=dict(A=27,design=spec,consumer='gated',cap=60,limit=1,alphabet=ABC[27],shape=SHAPE,e=1,orth=True,
        word_domain=729,naming='all83!permutations',selection='first complete key; all12outputs sealed before answers',
        plant_seeds=[1021600000+i for i in range(4)],null_seeds=[1021620000+i for i in range(8)],
        crib_error_seeds=[1021640000+i for i in range(4)],source_sha256=sha(R/'GATE_SOURCES1021.json'),files=files,
        binary_sha256=sha(G/'gated'),table_sha256=sha(G/'tables/A27.actions'),
        null_binary_sha256=sha(G/'null_938_943.dylib'),
        rule='At least3/4 at98%or more, unchanged1011certificate for every residual, legal exact9bodyreencryption; all8matched nulls exhaustive EMPTY. Any null cap or missing call blocks Eye.',
        first_plant_price_limit=2700,max_gate_native_seconds=720,
        source_law='Same original-book-window projection through exact public copy/fork/49mask constraints as power; one paid error at last supplied original slot per body. Four new source books. No continuous-prose claim.',
        best_usable_arm_reason='Pure relation has3/4power but all402frozen guesses violate necessary first2constraints under this design. Tolerant arm has2/4and8/8empty negatives; its4200entries survive the first2necessary check. No stronger source-admission claim.')
    write(R/'GATE1021.json',gate)
    indices=[]
    for i in range(4):indices.append(sorted(random.Random(1021700000+i).sample(range(2000),100)))
    write(R/'EYE_RUN1021.json',dict(gate_sha256=sha(R/'GATE1021.json'),A=27,consumer='gated',design=spec,
        packet_sha256=read(R/'PINS1021.json')['pins']['packet_hash_only']['sha256'],
        original_menu_path=str(mp),original_menu_sha256=sha(mp),mapped_menu_sha256=sha(G/'EYE_MENU1021.json'),
        order=['real2000','D1_2000','D2_200'],entries=len(mapped),null_seeds=[1021900000+i for i in range(4)],
        null_real_menu_zero_based_indices=indices,null_calls=400,null_rule='Four stronger959parents; all100frozen real guesses per parent exhaustive EMPTY before any Eye fitting; cap/unrun blocks parent.',
        maximum_machine_seconds=2400,task_research_cap_seconds=12000,per_call_cap=60,
        key_rule='Every key is only a candidate until full original-order text reviewed; exact re-encryption required; readable text triggers ALERT/Tier2.',
        remaining_rule='No retries or added guesses. Exact unstarted/capped ranks and hashes go in REQUEST_DRAFT_1021.'))
    clock('stage4_freeze_checkpoint',books=[b['book']for b in books],menu=len(mapped))

def menu_designs():return __import__('wm1021_designs').menu()

def published():
    p=read(R/'GATE_PUBLISHED1021.json');assert p['gate_sha256']==sha(R/'GATE1021.json')and p['eye_sha256']==sha(R/'EYE_RUN1021.json')
    subprocess.run(['git','merge-base','--is-ancestor',p['commit'],'origin/main'],cwd=ROOT,check=True)
    gate=read(R/'GATE1021.json')
    for name,expected in gate['files'].items():assert sha(ROOT/name)==expected,name
    assert sha(G/'gated')==gate['binary_sha256']and sha(G/'null_938_943.dylib')==gate['null_binary_sha256']
    return p

def prepare():
    published();assert not(G/'GATE_STARTED1021.json').exists()
    write(G/'GATE_STARTED1021.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    from wm1021_plants import make
    gate=read(R/'GATE1021.json');plans=[]
    for i,book in enumerate(read(R/'GATE_SOURCES1021.json')['books']):
        ans,ct=make((ROOT/book['path']).read_text(),27,gate['plant_seeds'][i],spec=gate['design']);ans['book']=book
        cr=[row[:n]for row,n in zip(ans['original'],SHAPE)];rng=random.Random(gate['crib_error_seeds'][i])
        for row in cr:
            a=row[-1];opts=[b for b in range(27)if b!=a and not any(ABC[27][a]in g and ABC[27][b]in g for g in ['vw','ck'])];row[-1]=rng.choice(opts)
        full=[r+[-1]*(n-len(r))for r,n in zip(cr,L)];p=dict(A=27,ciphertext=ct,crib=known(full,SHAPE,gate['design']))
        write(G/'answers'/f'GATE_p{i}.json',ans);write(G/'inputs'/f'GATE_p{i}.json',p)
        for j in range(2):write(G/'inputs'/f'GATE_p{i}_null{j}.json',dict(p,ciphertext=strong(ct,gate['null_seeds'][2*i+j])))
        plans.append(dict(i=i,packet_sha256=sha(G/'inputs'/f'GATE_p{i}.json'),answer_sha256=sha(G/'answers'/f'GATE_p{i}.json')))
    write(R/'GATE_INPUT_SEAL1021.json',dict(before_calls=True,plans=plans))

def run():
    published();clock('stage4_gate_before');prepare();gate=read(R/'GATE1021.json');results=[]
    for i in range(4):
        for kind in ['plant','null0','null1']:
            suffix=''if kind=='plant'else'_'+kind;p=read(G/'inputs'/f'GATE_p{i}{suffix}.json')
            s,h=call(f'GATE_p{i}_{kind}','gated',p['ciphertext'],p['crib'],27,cap=60,e=1,orth=True,limit=1)
            results.append(dict(summary=s,hits=h))
            if i==0 and kind=='plant':
                estimate=12*s['wall_seconds'];write(R/'GATE_PRICE1021.json',dict(projected_seconds=estimate,limit=2700))
                if estimate>2700:raise RuntimeError('GATE_PRICE_EXCEEDS_45_MINUTES')
    write(G/'gate_results_sealed.json',results)
    write(R/'GATE_OUTPUT_SEAL1021.json',dict(before_answers=True,results_sha256=sha(G/'gate_results_sealed.json'),
        outputs=[dict(tag=r['summary']['tag'],sha256=r['summary']['output_sha256'])for r in results]))
    import types
    checker=types.ModuleType('wm_gate_checker');src=(ROOT/'scripts/tq1011_certificate.py').read_text().replace('from tq1011_common import *','from wm1021_common import *').replace('from tol1001_physical import','from wm1021_physical import');exec(src,checker.__dict__)
    from wm1021_physical import decode,encrypt
    grades=[]
    for i in range(4):
        r=next(z for z in results if z['summary']['tag']==f'GATE_p{i}_plant');ans=read(G/'answers'/f'GATE_p{i}.json');p=read(G/'inputs'/f'GATE_p{i}.json');cert=None
        if r['hits']:
            h=r['hits'][0];text=decode('M61_A4',h['w'],h['q'],p['ciphertext'],27);assert encrypt('M61_A4',h['w'],h['q'],text,27)==p['ciphertext']
            cert=checker.certificate(dict(w=h['w'],q=h['q'],text=text),ans,p['ciphertext'],27)
        grades.append(dict(i=i,passes=bool(cert and checker.passes(cert)),certificate=cert))
    neg=[r['summary']for r in results if not r['summary']['tag'].endswith('_plant')]
    passed=sum(g['passes']for g in grades)>=3 and len(neg)==8 and all(n['status']=='EMPTY'for n in neg)
    write(R/'GATE_RESULT1021.json',dict(passed=passed,plant_passes=sum(g['passes']for g in grades),plants=4,grades=grades,
        negative_calls=len(neg),negative_keys=sum(n['witnesses']for n in neg),negative_caps=sum(n['status']=='UNKNOWN'for n in neg),native_calls=len(results)))
    clock('stage4_gate_checkpoint',passed=passed,plant_passes=sum(g['passes']for g in grades))
if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    else:run()
