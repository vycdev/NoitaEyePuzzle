from m79_1044_io import *
from m79_1044_reference import reference_naming,physical,geometry
import shutil
clock('stage2_build_before')
freeze=read(R/'PROPOSALS1044.json');assert freeze['status']=='FROZEN_BEFORE_BUILD_PILOTS_OR_EYE'
subprocess.run(['git','merge-base','--is-ancestor',subprocess.check_output(['git','log','-1','--format=%H','--',str(R/'PROPOSALS1044.json')],text=True).strip(),'origin/main'],check=True)
shutil.copy2(ROOT/'scripts/hy1019_engine.cpp',G/'vendor/hy1019_engine.cpp')
subprocess.run(['clang++','-O3','-std=c++17','-I'+str(G/'vendor'),str(ROOT/'scripts/m79_1044_counts.cpp'),'-o',str(G/'counts')],check=True)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cr1033_checker.cpp'),'-o',str(G/'physical_checker')],check=True)
subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/cl1030_null_detect.cpp'),'-o',str(G/'null947.dylib')],check=True)
act_ctx=dict(globals());definitions(ROOT/'scripts/hy1019_actions.py',['readers','pull'],act_ctx)
tables=[]
for n,a in [(7,3),(83,27)]:
    raw=bytes(v for x,k,z in itertools.product(range(a),repeat=3) for v in act_ctx['pull']('M61_A4',(x,k,0,0),z,a,n))
    tablepath(n,a).write_bytes(raw);independent=bytearray()
    for x,k in itertools.product(range(a),repeat=2):
        rs,chart,moves=geometry('M61_A4',n,a,x,k);hi=[chart.index(v) for v in range(n)]
        for move in moves:
            inv=[move.index(v) for v in range(n)];independent.extend(hi[inv[chart[p]]] for p in range(n))
    assert raw==independent,('ACTION_TABLE_DISAGREEMENT',n,a)
    tables.append(dict(n=n,a=a,rows=a**3,independent_rows_equal=True,table=pin(tablepath(n,a))))
for bid in [56600,56601]:
    p=ROOT/f'results/root_domain_1039_20261105/generated/books/A27_{bid}.txt';shutil.copy2(p,G/'books'/p.name)
write(R/'BUILD1044.json',dict(status='PASS',counts=pin(G/'counts'),source=pin(ROOT/'scripts/m79_1044_counts.cpp'),pinned_engine=pin(G/'vendor/hy1019_engine.cpp'),physical_checker=pin(G/'physical_checker'),null_library=pin(G/'null947.dylib'),tables=tables,pilot_books=[pin(G/'books'/f'A27_{bid}.txt') for bid in [56600,56601]],language_model_used=False))
clock('stage2_controls_before')
sets=[];faults=[];recipe_comparisons=0
for mi,model in enumerate(KEPT):
    for n in [7,83]:
        for cfg in configurations(model,n):
            assert cfg['q']==reference_naming(model,cfg['s'],cfg['d'],n)
            recipe_comparisons+=1
    cases=[];meta=[]
    for i in range(12):
        rng=random.Random(1044100000+100*mi+i);cfg=configurations(model,7)[rng.randrange(32)];w=[rng.randrange(3),rng.randrange(3),0,0]
        text=[[rng.randrange(3) for _ in range(7+j)] for j in range(3)]
        ct=physical('M61_A4',7,3,w,cfg['q'],text=text)[1]
        if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%7
        cases.extend(packet(ct,c['q'],7,3) for c in configurations(model,7));meta.append(dict(case=i,truth_config=cfg['id'],w=w,ct=ct))
    got,rec=batch('controls_'+model,cases);brute,brec=batch('brute_'+model,cases,engine='physical',brute=True)
    assert all(x['survivor_ids']==y['survivor_ids'] for x,y in zip(got,brute))
    for i in range(12):
        if i%4!=3:
            p=i*32+meta[i]['truth_config'];assert 3*meta[i]['w'][0]+meta[i]['w'][1] in got[p]['survivor_ids']
    sets.append(dict(model=model,complete_sets=12,configurations_per_set=32,n=7,a=3,all_namings_brute_enumerated_per_root=math.factorial(7),counter=rec,brute=brec))
    # Mutants enter the candidate recipe at its returned naming. Selection uses
    # complete physical brute results, not whether the production test likes it.
    for fault in ['order_instead_of_inverse','last_two_sites_swapped']:
        candidates=[]
        for p in cases:
            q=p['q'];bad=[q.index(v) for v in range(7)] if fault=='order_instead_of_inverse' else [5 if v==6 else 6 if v==5 else v for v in q]
            candidates.append({**p,'q':bad})
        badbrute,frec=batch('fault_brute_'+model+'_'+fault,candidates,engine='physical',brute=True)
        index=next((i for i,(x,y) in enumerate(zip(brute,badbrute)) if x['survivor_ids']!=y['survivor_ids']),None)
        assert index is not None,('INSENSITIVE_FAULT',model,fault)
        bad,crec=batch('fault_'+model+'_'+fault,[candidates[index]])
        assert bad[0]['survivor_ids']==badbrute[index]['survivor_ids']!=brute[index]['survivor_ids']
        faults.append(dict(model=model,path='recipe naming '+model,fault=fault,brute_selected_packet=index,caught=True,normal=brute[index]['survivor_ids'],mutant=badbrute[index]['survivor_ids'],brute=frec,counts=crec))
    write(R/'CONTROLS1044.json',dict(status='IN_PROGRESS',sets=sets,faults=faults,recipe_comparisons=recipe_comparisons))
    clock('stage2_candidate_controls_complete',candidate=model,tiny_sets=12,faults=2)
# Shared action-consumer faults, independently interpreted by physical checker.
normal=tablepath(7,3).read_bytes();shared=[]
for fault in ['inverse_pull','letter_plus_one']:
    bad=bytearray()
    for x,k,z in itertools.product(range(3),repeat=3):
        row=list(normal[((x*3+k)*3+z)*7:((x*3+k)*3+z+1)*7])
        if fault=='inverse_pull':row=[row.index(v) for v in range(7)]
        else:row=list(normal[((x*3+k)*3+(z+1)%3)*7:((x*3+k)*3+(z+1)%3+1)*7])
        bad.extend(row)
    tablepath(7,3,fault).write_bytes(bad)
    subset=cases[:64];baseline,_=batch('shared_baseline_'+fault,subset,engine='physical',brute=True)
    wrong,wrec=batch('shared_fault_brute_'+fault,subset,engine='physical',brute=True,mutant=fault)
    index=next((i for i,(x,y) in enumerate(zip(baseline,wrong)) if x['survivor_ids']!=y['survivor_ids']),None);assert index is not None
    got,crec=batch('shared_fault_'+fault,[subset[index]],mutant=fault)
    assert got[0]['survivor_ids']==wrong[index]['survivor_ids']!=baseline[index]['survivor_ids']
    shared.append(dict(fault=fault,path='P1 action consumer',caught=True,brute_selected_packet=index,brute=wrec,counts=crec))
write(R/'CONTROLS1044.json',dict(status='PASS',sets=sets,faults=faults,shared_consumer_faults=shared,recipe_comparisons=recipe_comparisons,complete_reduced_sets=48,independence='Separate recursive/matrix/naive-tree recipe construction; complete7!physical-card brute enumeration at every3x3root, restricted by each full candidate naming. No planted plaintext crib supplied to either counter. Supplied reduced truths retained9per candidate; full-size supplied truths follow in pilots.',eye_payload_read=False))
clock('stage2_controls_complete',reduced_sets=48,recipe_faults=len(faults),shared_faults=len(shared))
