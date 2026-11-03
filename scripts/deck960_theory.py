"""Synthetic-only Stage1: finite checks of the universal face-renaming theorem."""
from deck960_layouts import *
import random, shutil, concurrent.futures, multiprocessing

class Checker:
    def __init__(self):
        self.lib=C.CDLL(str(G/'checks960.dylib'))
        P=C.c_void_p
        self.lib.check960.argtypes=[C.c_int,C.c_int,P,P,P,P,P,C.c_int,C.c_int,C.c_int,P]
        self.lib.check960.restype=C.c_uint64
        self.lib.maps960.argtypes=[C.c_int,C.c_int,P,P]
    def maps(self,A,rule,key):
        out=(C.c_int*(A*83))()
        self.lib.maps960(A,RULES.index(rule),arr(key),out)
        return [list(out[a*83:(a+1)*83]) for a in range(A)]
    def check(self,A,rule,key,d0,d1,h,plain,length,count,badread=0):
        st=(C.c_uint64*3)()
        result=self.lib.check960(A,RULES.index(rule),arr(key),arr(d0),arr(d1),arr(h),plain,length,count,badread,st)
        assert result==st[2]
        return list(st)

def worker(rule):
    check=Checker()
    ri=RULES.index(rule)
    small=arr([a for pt in itertools.product(range(2),repeat=7) for a in pt])
    rows=[]
    tests=[]
    for ai,A in enumerate([27,30]):
        engine=Engine(G/('engine946.dylib' if A==27 else 'engine942.dylib'),A,rule)
        for name in IDS:
            summary=dict(rule=rule,layout=name,A=A,label='DECK_SAME_AS_NAMING',parameters=len(parameters(name)),reduced_words=64,small_bodies=0,small_characters=0,full_bodies=0,full_characters=0,affine_bodies=0,affine_characters=0,base_expansion_checks=0,errors=0)
            hashes=[]
            for wi,word in enumerate(itertools.product(range(2),repeat=6)):
                key=list(word)+[1,0]
                d0=base(word)
                actual,moves=engine.expanded(key)
                assert actual==d0 and moves==check.maps(A,rule,key),'FAILED_CONTROL:POSITIONAL_MAPS'
                summary['base_expansion_checks']+=1
                seed=960100000+10000*ai+100*ri+wi
                rng=random.Random(seed)
                plain=arr([rng.randrange(A) for _ in range(1027)])
                for q in parameters(name):
                    d1=deck(name,word,q)
                    h=renaming(d0,d1)
                    s=check.check(A,rule,key,d0,d1,h,small,7,128)
                    f=check.check(A,rule,key,d0,d1,h,plain,0,-9)
                    assert not s[2] and not f[2],('FAILED_CONTROL:EQUIVARIANCE',A,rule,name,key,q,s,f)
                    summary['small_bodies']+=s[0];summary['small_characters']+=s[1]
                    summary['full_bodies']+=f[0];summary['full_characters']+=f[1]
                    hashes.append(digest(dict(word=list(word),parameter=q,renaming=h,seed=seed)))
            # Nontrivial affine labels and unrestricted words are separate from
            # the exhaustive binary-word/control alphabet; no language fitting.
            for pi,q in enumerate(parameters(name)):
                seed=960110000+10000*ai+1000*ri+100*IDS.index(name)+pi
                rng=random.Random(seed)
                word=[rng.randrange(A) for _ in range(6)]
                plain=arr([rng.randrange(A) for _ in range(1027)])
                for trial in range(3):
                    m,o=(1,0) if trial==0 else (rng.randrange(2,83),rng.randrange(1,83))
                    key=word+[m,o]
                    d0,d1=base(word,m,o),deck(name,word,q,m,o)
                    actual,moves=engine.expanded(key)
                    assert actual==d0 and moves==check.maps(A,rule,key)
                    h=renaming(d0,d1)
                    s=check.check(A,rule,key,d0,d1,h,plain,0,-9)
                    assert not s[2]
                    summary['affine_bodies']+=s[0];summary['affine_characters']+=s[1]
                    summary['base_expansion_checks']+=1
            summary['test_commitment']=digest(hashes)
            rows.append(summary)
    write(G/f'theory_{rule}.json',rows)
    return rows

def old951():
    """Reproduce only the pinned finite naming specification, without its imports."""
    out={}
    for family in ['KM','CT','G5']:
        maps=set()
        for a,b in itertools.product(range(27),repeat=2):
            for fill in (range(2) if family=='KM' else [0]):
                if family=='KM':
                    prefix=[x for c in [a,b] for x in range(c,83,27)]
                    h=list(dict.fromkeys(prefix+list(range(83))[::1 if fill==0 else -1]))
                elif family=='CT':
                    columns=list(dict.fromkeys([a,b]+list(range(27))))
                    h=[x for c in columns for x in range(c,83,27)]
                else:
                    rank=27*a+b
                    digit=list(itertools.permutations(range(5)))[rank%120]
                    order=list(itertools.permutations(range(3)))[(rank//120)%6]
                    def glyph(x):
                        d=[x//25,(x//5)%5,x%5]
                        return tuple(digit[d[j]] for j in order)
                    h=sorted(range(83),key=glyph)
                m=(h[1]-h[0])%83
                if not (m and all(h[x]==(m*x+h[0])%83 for x in range(83))):
                    maps.add(tuple(h))
        out[family]=maps
    expected=read(ROOT/'results/naming_nonaffine_20261103/MENU_FREEZE.json')
    for row in expected['families']:
        assert len(out[row['family']])==row['nonaffine_distinct_maps']
    return out

def naming_and_pairs():
    old=old951()
    records=[]
    for name in IDS:
        tested=0;overlap={k:0 for k in old};outside=None
        affine=0;key_dependent=False
        first=None
        # This is the raw induced output map at the same complete rule word,
        # not a proof about all possible equivalent reparameterizations of it.
        for word in itertools.product(range(2),repeat=6):
            for q in parameters(name):
                h=renaming(base(word),deck(name,word,q))
                if first is None:first=h
                elif h!=first:key_dependent=True
                tested+=1
                fam=[k for k,v in old.items() if tuple(h) in v]
                for k in fam:overlap[k]+=1
                m=(h[1]-h[0])%83
                affine+=int(bool(m and all(h[x]==(m*x+h[0])%83 for x in range(83))))
                if not fam and outside is None:
                    outside=dict(word=list(word),parameter=list(q),map=h,map_sha256=digest(h))
        records.append(dict(layout=name,A=27,induced_maps_checked=tested,raw_map_membership_951=overlap,affine_maps=affine,outside_951_witness=outside,depends_on_existing_word_or_parameter=key_dependent,exact_correlated_affine_family_tested_by951=False,scope='same-word output-map membership only; no claim of family exclusion, no claim that all these namings were already searched'))
    # Check all pairwise arrows and their cocycle composition without encrypting.
    pair_count=0;literal_equal=0;triples=0
    aliases={}
    for word in itertools.product(range(2),repeat=6):
        ds=[(name,q,deck(name,word,q)) for name in IDS for q in parameters(name)]
        anchor=base(word)
        hs=[renaming(anchor,d) for name,q,d in ds]
        for i,(n,q,di) in enumerate(ds):
            for j,(n2,q2,dj) in enumerate(ds):
                h=renaming(di,dj)
                assert all(h[di[p]]==dj[p] for p in range(83))
                assert all(h[hs[i][x]]==hs[j][x] for x in range(83))
                pair_count+=1;triples+=1
                if i<j and di==dj:
                    literal_equal+=1
                    key=n+' == '+n2
                    aliases[key]=aliases.get(key,0)+1
    result=dict(prior951_distinct_map_counts={k:len(v) for k,v in old.items()},rows=records,ordered_pair_bijection_checks=pair_count,anchor_composition_checks=triples,literal_alias_pairs=literal_equal,literal_alias_counts=aliases,all_layouts_same_under_unrestricted_correlated_face_renaming=True,all_layouts_same_under_affine_only=False)
    write(R/'NAMING_OVERLAP.json',result)
    return result

def faults():
    c=Checker();rule='H3';A=30
    rng=random.Random(960199999)
    word=[rng.randrange(A) for _ in range(6)];key=word+[17,23]
    d0=base(word,17,23);d1=deck('ROW_MAJOR',word,(),17,23)
    h=renaming(d0,d1);plain=arr([rng.randrange(A) for _ in range(1027)])
    baseline=c.check(A,rule,key,d0,d1,h,plain,0,-9)
    assert not baseline[2]
    inv=[h.index(x) for x in range(83)]
    altered=d1[:];altered[0],altered[1]=altered[1],altered[0]
    rows=[dict(fault='wrong bijection direction',stats=c.check(A,rule,key,d0,d1,inv,plain,0,-9)),dict(fault='wrong initial deck order',stats=c.check(A,rule,key,d0,altered,h,plain,0,-9)),dict(fault='shifted read bank',stats=c.check(A,rule,key,d0,d1,h,plain,0,-9,1))]
    assert all(x['stats'][2]>0 for x in rows),'FAILED_CONTROL:FAULT_NOT_CAUGHT'
    write(R/'FAULTS.json',dict(seed=960199999,baseline=baseline,caught=len(rows),rows=rows,stage='theorem checker, not a Stage2 search-engine fault campaign'))

def run():
    workers=clock('stage1_proof_checks_before')
    started=time.monotonic()
    assert sha(R/'DECK_MENU.json')==read(R/'MENU_SEAL.json')['sha256']
    assert read(R/'REPLAY.json')['label']=='PASS' and not (R/'FAILED_CONTROL.json').exists()
    # Copy949 exactly; compilation and all caches target this task only.
    source=ROOT/'scripts/engrt949_enum.cpp';target=ROOT/'scripts/deck960_reference949.cpp'
    shutil.copyfile(source,target)
    assert sha(source)==sha(target)==read(R/'PINS.json')['files']['scripts/engrt949_enum.cpp']
    command=['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/deck960_checks.cpp'),'-o',str(G/'checks960.dylib')]
    subprocess.run(command,check=True)
    write(R/'BUILD.json',dict(command=command,files={str(p.relative_to(ROOT)):sha(p) for p in [target,ROOT/'scripts/deck960_checks.cpp',G/'checks960.dylib']}))
    rows=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        futures={pool.submit(worker,rule):rule for rule in RULES}
        for future in concurrent.futures.as_completed(futures):
            rows+=future.result()
            write(R/'THEORY_PROGRESS.json',dict(rules_finished=sorted(set(r['rule'] for r in rows)),rows=len(rows),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
            print('Finished '+futures[future]+' theory checks',flush=True)
    # Both workers have exited before serial pair/naming checks.
    charge('stage1_parallel_build_and_checks',time.monotonic()-started,workers)
    started=time.monotonic()
    overlap=naming_and_pairs();faults()
    cells=[]
    for rule in RULES:
        for name in IDS:
            rs=[r for r in rows if r['rule']==rule and r['layout']==name]
            assert len(rs)==2
            totals={k:sum(r[k] for r in rs) for k in ['small_bodies','small_characters','full_bodies','full_characters','affine_bodies','affine_characters','base_expansion_checks','errors']}
            cells.append(dict(rule=rule,layout=name,label='DECK_SAME_AS_NAMING',proof='h[D0(p)]=D1(p); pull permutations commute with face renaming, and reader/action choices do not inspect faces.',alphabets=[27,30],prior951_exact_family_tested=False,checks=totals))
    write(R/'EQUIVALENCE_CHECKS.json',dict(label='ALL_SAME_AS_NAMING',deck_new_cells=0,same_as_naming_cells=len(cells),rows=cells,per_alphabet_rows=rows,scope='universal theorem plus finite checks; not an Eye exclusion'))
    charge('stage1_serial_naming_pairs_faults',time.monotonic()-started)
    clock('stage1_checkpoint',label='ALL_SAME_AS_NAMING',same_cells=48,new_cells=0)

if __name__=='__main__':
    try:
        run()
    except BaseException as e:
        write(R/'FAILED_CONTROL.json',dict(label='FAILED_CONTROL',error=repr(e)))
        raise
