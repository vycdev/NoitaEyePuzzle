"""Prospective hidden-member power/price pilot; results sealed before evaluation."""
from ks1116_sources import *
PILOT_INDEX=[0,5,11,16,22,27,33,39]
def freeze():
    clock('stage2_protocol_before_sources')
    members=read(R/'MEMBERS1116.json');selected=[members[i]for i in PILOT_INDEX]
    write(R/'PILOT_FREEZE1116.json',dict(status='FROZEN_BEFORE_SOURCE_CONTENT_AND_PLANTS',members=[dict(rank=i,uid=members[i]['uid'],geometry_id=members[i]['geometry_id'])for i in PILOT_INDEX],rule='Eight systematic ranks floor(j*39/7); all8members on all4plants and4strictnulls,64calls. Four hidden planted members selected uniformly from these eight by seed before sources; keys/naming seeded and absent from solver inputs.',pilot_books=PILOT_BOOKS,gate_books_reserved_unread=GATE_BOOKS,fallback_books=FALLBACK_BOOKS,books=[dict(book=b,role='pilot'if b in PILOT_BOOKS else'gate'if b in GATE_BOOKS else'source_only_fallback')for b in PILOT_BOOKS+GATE_BOOKS+FALLBACK_BOOKS],used_ids=[],seeds=dict(plants=list(range(1116200000,1116200004)),nulls=list(range(1116250000,1116250004))),budget=dict(seconds_per_call=30,nodes_per_call=1000000,knuth_paths_per_call=4,knuth_path_cap_seconds=10,maximum64call_seconds=4480),powered='All4true-member plants must have complete affordable exact counts with true key retained, and each pilot member must reject>=3/4strictnulls by zero keys or readable-free complete SELECTOR1076census. Nonqualifying49maskcohort gives diagnostic power only and cannot release Eye access.',priced='All40members times Eye+4parentnulls forecast <=3000seconds at one worker using1.5*maximum observed complete call time; any cap fails complete price certification. Knuth estimates are informational only, never finite upper bounds.',source_law=pin(ROOT/'scripts/ks1116_sources.py'),solver=pin(ROOT/'scripts/ks1116_native.cpp'),binary=pin(G/'kshare'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),Eye_reads=0))
    checkpoint('stage2 freeze hidden-member pilot sources nulls budgets and verdict rules',extra=['.gitignore'])
def make_inputs():
    clock('stage2_source_generation_before');members=[read(R/'MEMBERS1116.json')[i]for i in PILOT_INDEX];cases=[];sources=[];attempts=[];used=[]
    pooled=(R/'SOURCE_PREFLIGHT_AMENDMENT1116.json').exists()
    if pooled:
        for b in PILOT_BOOKS+FALLBACK_BOOKS:
            try:sources.append(fetch(b))
            except Exception as ex:attempts.append(dict(book=b,error=repr(ex)))
        write(G/'source_progress.json',dict(books=sources,attempts=attempts))
    for i,book in enumerate(PILOT_BOOKS):
        seed=1116200000+i;member=random.Random(seed).choice(members);answer=None
        for b in ([]if pooled else[book]+FALLBACK_BOOKS):
            if b in used:continue
            try:
                rec=fetch(b);sources.append(rec);candidate=natural(member['model'],seed,b)
            except Exception as ex:attempts.append(dict(case=i,book=b,error=repr(ex)));continue
            if 'ciphertext'not in candidate:attempts.append(dict(case=i,**candidate));continue
            answer=candidate;used.append(b);break
        if pooled:
            candidate=natural_pool(member['model'],seed,[r['book']for r in sources])
            write(G/f'source_pool_case{i}.json',candidate if 'ciphertext'not in candidate else dict(status='SUPPORT_FOUND',source=candidate['source']))
            if 'ciphertext'in candidate:answer=candidate
        assert answer is not None,('SOURCE_SUPPORT_EXHAUSTED',i)
        answer['member_uid']=member['uid'];answer['catalogue_rank']=PILOT_INDEX[members.index(member)]
        path=G/f'pilot/answer{i}.json';write(path,answer);pkt=G/f'pilot/plant{i}.json';write(pkt,dict(ciphertext=answer['ciphertext'],seed=seed))
        cases.append(dict(case=i,seed=seed,packet=pin(pkt),answer=pin(path),books=answer.get('books',[answer.get('book')]),mask49_matches_frozen=answer['source']['mask49_matches_frozen']))
        print('PLANT_SOURCE_READY',i,cases[-1]['books'],answer['source']['mask49_matches_frozen'],flush=True)
    prepare_nulls();nulls=[]
    for i in range(4):
        parent=read(ROOT/cases[i]['packet']['path'])['ciphertext'];ct,cert=strict_null(parent,1116250000+i);p=G/f'pilot/null{i}.json';write(p,dict(ciphertext=ct,certificate=cert));nulls.append(dict(case=i,seed=1116250000+i,packet=pin(p),changes=cert['changes'],certificate=cert))
    write(R/'SOURCES1116.json',dict(books=sources,used_ids=sorted(set(q['book']for q in sources)),source_attempts=attempts,gate_ids_reserved_unread=GATE_BOOKS))
    write(R/'PILOT_INPUT_SEAL1116.json',dict(cases=cases,nulls=nulls,source_attempts=attempts,before_solver_calls=True,qualifying49mask=all(c['mask49_matches_frozen']for c in cases),solver_inputs='Ciphertext and trial public member only. Planted key/map/member not passed to search; evaluation after every output is sealed. Same-process file separation is procedural, not a claim of OS isolation.'))
    clock('stage2_inputs_sealed',plants=4,nulls=4,changes=[v['changes']for v in nulls]);checkpoint('stage2 seal four fresh prose parents strict nulls and all64calls before search')
def calls():
    clock('stage2_calls_before');members=[read(R/'MEMBERS1116.json')[i]for i in PILOT_INDEX];seal=read(R/'PILOT_INPUT_SEAL1116.json');rows=[]
    for kind,packets in [('plant',seal['cases']),('null',seal['nulls'])]:
        for case,packet in enumerate(packets):
            ct=read(ROOT/packet['packet']['path'])['ciphertext']
            for member in members:
                clock('stage2_call_before',kind=kind,case=case,uid=member['uid'])
                r=run(member['model'],ct,f"pilot_{kind}{case}_u{member['uid']}",seconds=30,cap=1000000,probes=4,allkeys=True)
                rows.append(dict(kind=kind,case=case,uid=member['uid'],result=compact(r)))
                write(G/'pilot/progress.json',rows);print('PILOT_CALL',kind,case,member['uid'],r['status'],r['complete_key_count'],r['nodes'],r['seconds'],r['knuth_estimated_nodes'],flush=True)
    write(R/'PILOT_OUTPUT_SEAL1116.json',dict(rows=rows,before_answer_evaluation=True,all64outputs_sealed=True))
    clock('stage2_outputs_sealed',calls=len(rows));checkpoint('stage2 seal64exact search outputs before planted-answer evaluation')
def compact(r):return {k:v for k,v in r.items()if k not in ['keys','profile']}
if __name__=='__main__':
    {'freeze':freeze,'inputs':make_inputs,'calls':calls}[sys.argv[1]]()
