"""Fresh legal puzzle contrasts with Eye-length/opening structure only."""
from jc1215_common import *
import ast,ctypes,unicodedata
def load_models():
    # Same frozen physical formulas, copied to the task namespace; imports do
    # not open an input or write any historical receipt.
    for old,new in [('m1r1210_bp_models.py','jc1215_models.py'),('m1r1210_verify.py','jc1215_verify.py')]:
        text=(ROOT/'scripts'/old).read_text().replace('from m1r1210_bp_common import *','from jc1215_common import *').replace('from m1r1210_common import *','from jc1215_common import *')
        (ROOT/'scripts'/new).write_text(text)
def detect(ct):
    lib=ctypes.CDLL(str(ROOT/'generated/bp1206/independent.dylib'));f=lib.detect1065;f.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
    a=(ctypes.c_int*sum(map(len,ct)))(*sum(ct,[]));ll=(ctypes.c_int*9)(*map(len,ct));rr=(ctypes.c_int*(8192*10))();tables=(ctypes.c_int*(8192*83))();n=f(a,ll,rr,tables,8192);assert n>=0
    return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],rr[10*k:10*(k+1)])) for k in range(n)]
def pattern(row):
    d={};return [d.setdefault(x,len(d)) for x in row]
def geometry():
    tree=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');names=tree['names']
    forks={(names.index(x['a']),names.index(x['b'])):x['length'] for x in tree['pairwise_common_prefix']}
    return tree,forks
def fresh(book,seed,maps=(),mask=False):
    # Equality union, followed by contiguous public-corpus fragments. This is
    # a transparent segmented-prose law, not a natural-prose population claim.
    txt=(ROOT/book['body']['path']).read_text().lower();txt=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',txt).encode('ascii','ignore').decode()).strip()
    starts=[m.start() for m in re.finditer(r'(?<![^ ])[a-z]',txt) if m.start()+max(L)<len(txt)]
    tree,forks=geometry();base=[sum(L[:i]) for i in range(9)];uf=list(range(sum(L)))
    def root(x):
        while uf[x]!=x:uf[x]=uf[uf[x]];x=uf[x]
        return x
    def join(b,t,c,u):uf[root(base[c]+u)]=root(base[b]+t)
    for (b,c),n in forks.items():
        for t in range(n):join(b,t,c,t)
    for m in maps:
        for k in range(m['n']):join(m['i'],m['s']+k,m['j'],m['u']+k)
    if mask:
        for t,eq in enumerate(tree['mask49']):
            if eq:join(0,t,1,t)
    places=collections.defaultdict(list)
    for b,n in enumerate(L):
        for t in range(n):places[root(base[b]+t)].append((b,t))
    neq=collections.defaultdict(set)
    for (b,c),t in forks.items():
        x,y=root(base[b]+t),root(base[c]+t)
        if x==y:return None,dict(status='CONSTRUCTION_CONFLICT',reason='Literal-copy union identifies a required first-fork inequality',bodies=[b,c],cell=t)
        neq[x].add(y);neq[y].add(x)
    if mask:
        for t,eq in enumerate(tree['mask49']):
            if not eq:
                x,y=root(base[0]+t),root(base[1]+t)
                if x==y:return None,dict(status='CONSTRUCTION_CONFLICT',reason='Literal-copy union contradicts mask inequality',cell=t)
                neq[x].add(y);neq[y].add(x)
    vals={};provenance=[];rng=random.Random(seed)
    for b,n in enumerate(L):
        t=0
        while t<n:
            r=root(base[b]+t)
            if r in vals:t+=1;continue
            seq=[r]
            while t+len(seq)<n:
                z=root(base[b]+t+len(seq))
                if z in vals or z in seq or places[z]!=[(c,u+len(seq)) for c,u in places[r]]:break
                seq.append(z)
            for trial in range(10000):
                off=rng.choice(starts);vv=[ABC.index(c) for c in txt[off:off+len(seq)]];proposal=vals|dict(zip(seq,vv))
                if all(proposal[a]!=proposal[c] for a in seq for c in neq[a] if c in proposal):break
            else:return None,dict(status='SOURCE_SAMPLING_CAP',body=b,cell=t)
            vals.update(zip(seq,vv));provenance.append(dict(body=b,start=t,length=len(seq),offset=off,trial=trial));t+=len(seq)
    pt=[[vals[root(base[b]+t)] for t in range(n)] for b,n in enumerate(L)]
    assert all(next((t for t,(x,y) in enumerate(zip(pt[b],pt[c])) if x!=y),min(L[b],L[c]))==n for (b,c),n in forks.items())
    return pt,dict(status='PASS',windows=provenance)
def features(ct,maps):
    tree,forks=geometry();required=sum(forks.values());matching=sum(sum(x==y for x,y in zip(ct[b][:n],ct[c][:n])) for (b,c),n in forks.items())
    checks=[pattern(ct[m['i']][m['s']:m['t']])==pattern(ct[m['j']][m['u']:m['v']]) for m in maps]
    return dict(map_passages=sum(checks),map_total=len(maps),map_checks=checks,opening_equality_cells=matching,opening_required_cells=required,opening_pairs_exact=sum(next((t for t,(x,y) in enumerate(zip(ct[b],ct[c])) if x!=y),min(L[b],L[c]))==n for (b,c),n in forks.items()),opening_pairs=36,E1_W1_mask_matches=sum((ct[0][t]==ct[1][t])==eq for t,eq in enumerate(tree['mask49'])),mask_total=49,ciphertext_adjacent_doubles=sum(x==y for row in ct for x,y in zip(row,row[1:])))
def prepare(name='M1_STERN17',seedbase=1215010000):
    clock('stage3_prepare_'+name);assert disk('stage3_prepare');watch(True);publication();load_models()
    from jc1215_models import draw,encode,replay
    from jc1215_verify import encrypt
    parents=read(JOB/'calls/parent_M1_BEATTY17.json')['parents'];hits=detect(parents[0]['ct']);assert len(hits)==18
    maps=[{k:v for k,v in x.items() if k not in ['literal','rich']} for x in hits]
    assert all(all(pattern(p['ct'][m['i']][m['s']:m['t']])==pattern(p['ct'][m['j']][m['u']:m['v']]) for m in maps) for p in parents)
    dump('EYE_MAP_METADATA1215',dict(utc=utc(),maps=maps,source='Frozen BEATTY17 parent0 ciphertext, independently detected; all four parent certificates preserve all18 Eye passages and borders',all_four_parents_preserve=True,Eye_payload_access=0,detector=pin(ROOT/'generated/bp1206/independent.dylib')))
    cfg=next(x for x in read(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json')['runtime']['designs'] if x['name']==name)
    rows=[]
    for i,book in enumerate(read(R/'RESERVATIONS1215.json')['books']):
        seed=seedbase+i;pt,prov=fresh(book,seed);assert pt is not None
        k,s=draw(seed+100,cfg);ct=encode(cfg,k,s,pt);assert replay(cfg,k,s,pt)==ct and encrypt(cfg,k,s,pt)==ct
        tag='CONTRAST_'+name+'_'+str(i);ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(config=cfg,ct=ct));write(ap,dict(config=cfg,key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov))
        rows.append(dict(tag=tag,book=book['book'],source_seed=seed,key_seed=seed+100,input=pin(ip),answer=pin(ap),cap=1800,features=features(ct,maps),physical_reencryption_cells=1027,independent_scalar_reencryption=True))
    dump('CONTRAST_FREEZE1215_'+name,dict(utc=utc(),design=name,packets=rows,decoder=pin(ROOT/'generated/bp1206/bp1206_solver3'),config=cfg,source_pins=[pin(ROOT/f'scripts/{n}') for n in ['jc1215_stern_prepare.py','jc1215_models.py','jc1215_verify.py','jc1215_engine.py','jc1215_stern_campaign.py']],owner_rule='Diagnostic legal positives; no owner gate credit. Every contrast must SAT or cap with a recorded depth. Completed UNSAT on a physical legal packet is FAILED_CONTROL and stops Eye-meaning claims. CAPPED is UNKNOWN, never rejection.',source_law='Four book-disjoint segmented English sources; exact body lengths, all36 opening forks in plaintext; no imposed map passages or post-fork mask in baseline. Seeds and keys are not selected using solver outcomes.',pre_Eye_synthetic_precheck=True,Eye_meaning_rule='PENDING until the existing frozen Eye verdict is complete; then apply the predeclared root comparison without any solver or input change',before_solving=True,blinding='Exposed diagnostic legal witnesses, not a fresh recovery gate.'))
    dump('CONTRAST_FREEZE1215',dict(utc=utc(),design_freezes=[pin(p) for p in sorted(R.glob('CONTRAST_FREEZE1215_M1_*.json'))],cap_each=1800,owner_rule='Certified legal positives; UNSAT is FAILED_CONTROL; caps UNKNOWN; no owner gate credit',before_decoding_new_panel=True))
    clock('stage3_frozen_'+name);checkpoint('freeze four legal '+name+' contrast packets before decoder calls')
if __name__=='__main__':prepare(sys.argv[1] if len(sys.argv)>1 else 'M1_STERN17',int(sys.argv[2]) if len(sys.argv)>2 else 1215010000)
