"""Pin predecessor puzzle tools, replay a known plant, freeze, then count Eyes."""
from pd1272_common import *

def stage0():
    clock('stage0_before')
    paths={
        'e861f1100':['scripts/ms1269_common.py','scripts/ms1269_controls.py','scripts/ws1262_common.py','scripts/kc1152_models.py','scripts/tc2_1165_models.py','scripts/wd1259_model.py','results/mapshape_1269_20261110/SOURCES.json','results/mapshape_1269_20261110/CORRECTNESS.json'],
        'de42436ee':['scripts/fx1271_controls.py','scripts/fx1271_common.py','results/fixedpts_1271_20261110/STAGE0.json','results/fixedpts_1271_20261110/PROTOCOL.json','scripts/rw1264_sources.py'],
        '6c56d1b48':['scripts/ec1267_model.py','results/editcells_1267_20261110/REPAIRED_CONTRACT.json'],
        'e993ae0e5':['scripts/oc1251_common.py','scripts/oc1251_closure.py']}
    pins=[]
    for rev,pp in paths.items():
        for p in pp:
            b=subprocess.check_output(['git','show',rev+':'+p],timeout=30)
            assert b==(ROOT/p).read_bytes(),p
            dest=G/'frozen'/Path(p).name; dest.write_bytes(b)
            pins.append(dict(commit=rev,original=p,**pin(dest)))
    dump('PINS',pins)
    # Reproduce the first historical plant reverified in 1271, including exact
    # source offsets, legal moves, reset deck and 1027 emitted public labels.
    ns=dict(globals());defs(G/'frozen/oc1251_common.py',{'DSU','pos','source_partition'},ns)
    defs(G/'frozen/ms1269_common.py',{'explicit'},ns)
    ns['source_dsu']=lambda ws,base,edits:ns['source_partition'](ns['explicit'](ws,edits),base)
    defs(G/'frozen/ms1269_controls.py',{'source','_groups'},ns)
    c=read(G/'frozen/REPAIRED_CONTRACT.json')['selections']['S3']
    e=read(G/'frozen/STAGE0.json')['checks'][0]
    b=read(G/'frozen/SOURCES.json')['books']
    book=next(x for x in b if x['language']==e['language'] and x['book_index']==e['book_index'])
    p=ROOT/book['body']['path']; assert pin(p)==book['body']
    s=unicodedata.normalize('NFKD',p.read_text().lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s)
    corpus=[26 if c==' ' else ord(c)-97 for c in s]
    pt,offsets=ns['source'](c,corpus,e['seed'])
    deck,moves,meta=key_factory()(e['law'],e['seed']+10**7)
    h=hashlib.sha256(json.dumps([pt,deck,moves]).encode()).hexdigest()
    assert h==e['source_key_hash'] and offsets==e['source_offsets']
    ct=encode(pt,deck,moves); assert physical(pt,deck,moves)==ct
    dump('STAGE0',dict(passed=True,plant_source='1271 STAGE0 check0 (exact1269 plant)',source_key_hash=h,expected_hash=e['source_key_hash'],source_offsets=offsets,characters=sum(L),ciphertext_hash=hashlib.sha256(json.dumps(ct).encode()).hexdigest(),physical_replay=True,prior_measurements=[dict(note='notes/DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md',count='56/900 in [L,L+25)',control='different random-deck/control laws; not the primary deduplicated16'),dict(note='notes/POST_DIVERGENCE_RETURNS_20261029.md',result='source-independent power gate failed; no Eye main'),dict(note='notes/K0_POSTFORK_LAG_PROFILE_20261030.md',count='Eye S2=66, lags1..32 all36 pairs; old K0 prior')],identical_primary_with_matched_controls_found=False))
    clock('stage0_complete',passed=True,known_key_plants=1)

def freeze():
    clock('stage1_freeze_before')
    p=dict(version='pd1272-v1',start_utc=START.isoformat(),limit_seconds=9000,framing='data/derived/messages.json values[1:], zero-based original c1, conventional header retained',message_order=NAMES,lengths=L,opening_tree=PAIRS,dedup_rule='One pair per internal opening-tree node, lexicographically first pair in declared message order; chosen before new Eye count',dedup_pairs=DEDUP,primary='Sum literal same-position agreements over dedup pairs in [L,L+16), including forced mismatch at d=0',secondary='All36 pairs, H8/16/32/full and full distance curve, descriptive only',models=dict(P='Independent fresh contiguous prose suffix for EACH child at EVERY opening-tree split; only the exact shared tree is projected',T='At each split the first child keeps the parent continuation; later children copy it and independently substitute each site with probability1/8, choosing uniformly among26 other A27 symbols; fork labels forced distinct'),source='Two fresh alias-checked public narrative works per language, A27 accent fold including SPACE; book alternates by packet index. Openings forcibly projected, no other Eye masks or candidate windows imposed.',keys='Exact1262 L1249/W(s)/C0nd priors, readers3a, random reset labels, all729 no-double constraints; W(s) is support of T after common+1; row0 identity T in narrow laws',pilot=dict(references_per_law_language_model=1024,reference_laws=['C0nd','L1249'],heldout_per_law_language_model=10,pass_rule='In EACH language under P, at least8/10 L1249 stand-ins have upper raw p<0.00125 against C0nd, AND at least8/10 C0nd stand-ins have lower raw p<0.00125 against L1249. T descriptive power table also reported; fail stops main.',known_key_plants=10),main=dict(conditional_on_pilot=True,per_law_language_model=2048,laws=LAWS,store='Per-packet scalar counts and distance-count curve only; no packet texts or keys'),tails=dict(C0nd='upper',L1249='lower',W4='lower',W8='lower',W16='lower descriptive'),p='(1+#reference values >= observed)/(N+1) upper; <= lower; ties included',bonferroni=8,reject='For an eligible law, corrected p<.01 in BOTH languages under EACH of P and T. W16 descriptive.',minimum_corrected_p_pilot=8/1025,minimum_corrected_p_main=8/2049,seeds='1272000000000+phase*10^9+I(FI)*10^8+I(T)*10^7+index, phase check0/reference1/standin2/main3; key seed adds10^10*(law_index+1), order C0nd,L1249,W4,W8,W16',workers=1,max_processes_or_threads=2,no_eye_key_fits=True,no_eye_decoders=True,baseline='Requested1/82 reference reported. Exact independent uniform no-double chains from an unequal fork have p_d=(1-6724^-d)/83, d0=0; pair cells are dependent.')
    assert p['minimum_corrected_p_pilot']<.01
    dump('PROTOCOL',p);clock('stage1_frozen')

def stage1():
    clock('stage1_eye_before');p=read(R/'PROTOCOL.json')
    x=read(ROOT/'data/derived/messages.json')['messages']
    ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==L
    old=read(ROOT/'results/divergence_text_hunt_20261023/PROFILES.json')['pairs']
    a=read(ROOT/'results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json')
    base=[(tuple(u),tuple(v)) for u,v in a['mask']]
    # Report both direct membership and its transitive closure to avoid confusing
    # a published spanning-edge representation with all covered body pairs.
    ns=dict(globals());defs(G/'frozen/oc1251_common.py',{'DSU','pos'},ns)
    ds=ns['DSU'](sum(L))
    for u,v in base:ds.union(ns['pos'](u),ns['pos'](v))
    edge={tuple(sorted((u,v))) for u,v in base}
    ws=read(G/'frozen/REPAIRED_CONTRACT.json')['selections']['S3']['original_windows']
    covered={tuple(sorted(((w['i'],w['s']+k),(w['j'],w['t']+k)))) for w in ws for k in range(w['n'])}
    rows=[];curves=[];cells=[]
    for i,j,l in PAIRS:
        assert lcp(ct[i],ct[j])==l
        prior=next(r for r in old if r['a']==list(x)[0]) if False else old[len(rows)]
        assert prior['common_prefix']==l
        bits=[int(ct[i][t]==ct[j][t]) for t in range(l,min(L[i],L[j]))]
        assert ''.join(map(str,bits))==prior['post_divergence_mask']
        def overlap(t):
            ab=tuple(sorted(((i,t),(j,t))))
            return dict(mask_direct=ab in edge,mask_transitive=ds.find(OFF[i]+t)==ds.find(OFF[j]+t),S3_window=ab in covered)
        hh={}
        for h in (8,16,32,9999):
            ts=[l+d for d,v in enumerate(bits[:h]) if v]
            hh[str(h)]=dict(agreements=len(ts),opportunities=len(bits[:h]),baseline_1_82=len(bits[:h])/82,exact_no_double_expected=sum((1-6724.0**(-d))/83 for d in range(len(bits[:h]))),overlap={k:sum(overlap(t)[k] for t in ts) for k in ('mask_direct','mask_transitive','S3_window')})
        rows.append(dict(i=i,j=j,a=NAMES[i],b=NAMES[j],L=l,dedup=(i,j,l) in DEDUP,windows=hh,equal_positions=[l+d for d,v in enumerate(bits) if v],curve=bits))
        for d,v in enumerate(bits):
            if v:cells.append(dict(i=i,j=j,t=l+d,d=d,dedup=(i,j,l) in DEDUP,**overlap(l+d)))
    for scope,selected in [('raw',rows),('dedup',[r for r in rows if r['dedup']])]:
        cc=[]
        for d in range(max(len(r['curve']) for r in selected)):
            den=sum(d<len(r['curve']) for r in selected);n=sum(r['curve'][d] for r in selected if d<len(r['curve']))
            cc.append(dict(d=d,agreements=n,opportunities=den,rate=n/den))
        curves.append(dict(scope=scope,curve=cc))
    totals={scope:{h:{k:sum(r['windows'][h][k] for r in rs) for k in ('agreements','opportunities','baseline_1_82','exact_no_double_expected')} for h in ('8','16','32','9999')} for scope,rs in [('raw',rows),('dedup',[r for r in rows if r['dedup']])]}
    groups={str(l):{h:dict(agreements=sum(r['windows'][h]['agreements'] for r in rows if r['L']==l),opportunities=sum(r['windows'][h]['opportunities'] for r in rows if r['L']==l)) for h in ('8','16','32','9999')} for l in (2,5,9,20,24)}
    dump('EYE',dict(totals=totals,groups=groups,pairs=rows,curves=curves,agreements=cells,primary=totals['dedup']['16']['agreements'],baseline_caveat='1/82 is the maximum one-step collision when predecessors coincide, not the exact unequal-branch no-double expectation; exact unequal-start chain reference also supplied.',input_pin=pin(ROOT/'data/derived/messages.json'),historical_all36_masks_reproduced=True))
    clock('stage1_complete',totals=totals,primary=totals['dedup']['16']['agreements'])

if __name__=='__main__':
    stage0();freeze();stage1()
