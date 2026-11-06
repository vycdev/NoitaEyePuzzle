"""Frozen member-hidden synthetic power and price pilot, two exact arms."""
from ks1119_sources import *
from ks1119_controls import compact
IDS=[31,99,197,253,301,345,407,459]
def freeze():
    clock('stage2_protocol_before_sources')
    write(R/'PILOT_FREEZE1119.json',dict(status='FROZEN_BEFORE_SOURCE_CONTENT_AND_PLANTS',member_ids=IDS,key_prior='Member uniform over the8IDs; random reset permutation and balanced9/9/9map shuffled by plant seed; model and keys hidden from trial calls.',seeds=dict(plants=list(range(1119200000,1119200004)),nulls=list(range(1119250000,1119250004))),pilot_books=PILOT_CANDIDATES,gate_books_reserved_unread=GATE_CANDIDATES,source_law=pin(ROOT/'scripts/ks1119_sources.py'),solver=pin(ROOT/'scripts/ks1119_native.cpp'),binary=pin(G/'kshare2'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),armK=dict(seconds_per_call=60,nodes_per_call=10000000,knuth_paths=16,path_cap_seconds=2,all_canonical_keys=True),armW=dict(windows=[24,49,98],seconds_per_call=5,nodes_per_call=1000000,stop_at_first_witness=True),POWERED_K='All4true-member plants complete exact count and retain true key. Every8trial member has>=3/4nulls with complete zero keys or complete readable-free SELECTOR1076census.',POWERED_W='At smallest W: all4true-member plants survive SAT, and at least4/8members have>=3/4null EMPTY. Caps remain unknown.',PRICED='For arm and chosenW: all64pilot calls decisive;1.5*maximum total call wall seconds*200 <=3000. Includes initialization and probes. No Knuth mean is a price certificate. Joined-prose parents must match49mask/forks/no-doubles. Any caps disqualify completion pricing.',REQUEST='Ready only if qualifying and all calls decisive with forecast <=144000s but >3000s, or all static16path estimates untruncated with relativeSE<=.25 and projected completion <=144000s. Sampling is diagnostic and draft is never submitted.',Eye_reads=0))
    checkpoint('stage2 freeze two-arm pilot sources budgets and verdict rules')
def inputs():
    clock('stage2_sources_before');sources=[];attempts=[]
    for book in PILOT_CANDIDATES:
        try:sources.append(fetch(book));print('SOURCE',book,sources[-1]['title'],flush=True)
        except Exception as ex:attempts.append(dict(book=book,error=repr(ex)))
    assert len(sources)>=4
    members={r['uid']:r for r in read(R/'MEMBERS1119.json')};cases=[]
    for i in range(4):
        seed=1119200000+i;uid=random.Random(seed).choice(IDS);a=fragmented(members[uid]['model'],seed,[r['book']for r in sources]);a['member_uid']=uid
        ans=G/f'pilot/answer{i}.json';write(ans,a);pkt=G/f'pilot/plant{i}.json';write(pkt,dict(ciphertext=a['ciphertext'],seed=seed));cases.append(dict(case=i,seed=seed,packet=pin(pkt),answer=pin(ans),books=a['books'],mask49_matches_frozen=a['source']['mask49_matches_frozen']))
        print('PLANT',i,'mask',True,flush=True)
    prepare_nulls();nulls=[]
    for i in range(4):
        parent=read(ROOT/cases[i]['packet']['path'])['ciphertext'];ct,cert=strict_null(parent,1119250000+i);p=G/f'pilot/null{i}.json';write(p,dict(ciphertext=ct,certificate=cert));nulls.append(dict(case=i,seed=1119250000+i,packet=pin(p),changes=cert['changes'],certificate=cert))
    write(R/'SOURCES1119.json',dict(books=sources,used_ids=[r['book']for r in sources],attempts=attempts,gate_reserved_unread=GATE_CANDIDATES))
    write(R/'PILOT_INPUT_SEAL1119.json',dict(cases=cases,nulls=nulls,before_solver_calls=True,qualifying49mask=all(c['mask49_matches_frozen']for c in cases),separation='Trial calls read only ciphertext plus trial public member; answer files are procedurally sealed, not OS isolated. All outputs pushed before answer evaluation.'))
    clock('stage2_inputs_sealed',plants=4,nulls=4);checkpoint('stage2 seal four joined-prose parents strict nulls before all256calls')
def calls():
    clock('stage2_calls_before');members={r['uid']:r for r in read(R/'MEMBERS1119.json')};seal=read(R/'PILOT_INPUT_SEAL1119.json');rows=[]
    for arm,W in [('W',24),('W',49),('W',98),('K',None)]:
        for kind,packets in [('plant',seal['cases']),('null',seal['nulls'])]:
            for case,packet in enumerate(packets):
                ct=read(ROOT/packet['packet']['path'])['ciphertext'];ct=[r[:W]for r in ct]if W else ct
                for uid in IDS:
                    clock('stage2_call_before',arm=arm,W=W,kind=kind,case=case,uid=uid)
                    label=f'pilot_{arm}{W or 0}_{kind}{case}_u{uid}'
                    r=run(members[uid]['model'],ct,label,seconds=60 if arm=='K'else 5,cap=10000000 if arm=='K'else 1000000,probes=16 if arm=='K'else 0,allkeys=True,stopfirst=arm=='W')
                    rows.append(dict(arm=arm,W=W,kind=kind,case=case,uid=uid,result=compact(r)));write(G/'pilot/progress.json',rows)
                    print('PILOT',len(rows),arm,W,kind,case,uid,r['status'],r['nodes'],r['learned_nogoods'],r['nogood_hits'],flush=True)
    assert len(rows)==256
    write(R/'PILOT_OUTPUT_SEAL1119.json',dict(rows=rows,before_answer_evaluation=True,all256outputs_sealed=True))
    clock('stage2_outputs_sealed',calls=256);checkpoint('stage2 seal256two-arm outputs before planted-answer evaluation')
if __name__=='__main__':{'freeze':freeze,'inputs':inputs,'calls':calls}[sys.argv[1]]()
