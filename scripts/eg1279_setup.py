from eg1279_model import *

def run():
    clock('stage0_before')
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=9000,max_workers=1,max_processes=2,initial_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),eye_key_fit=False,eye_decoder=False))
    files=['scripts/'+s for s in ('ec1267_model.py','ec1267_common.py','ec1267_oracle.cpp','m61_core751.cpp','pd1272_common.py','pd1272_controls.py','pq1274_common.py','rs1277_algebra.py','kc1152_models.py','tc2_1165_models.py','wd1259_model.py','ws1262_common.py')]
    files+=['results/'+s for s in ('editcells_1267_20261110/REPAIRED_CONTRACT.json','editcells_1267_20261110/PROOF_S3.json','overlap_1251_20261110/WINDOWS.json','postdivtext_1274_20261110/EYE.json','resync_1277_20261110/NO_DOUBLE.json')]
    pins=[]
    for f in files:
        p=pin(ROOT/f);p['commit']=subprocess.check_output(['git','log','-1','--format=%H','--',f],text=True).strip();pins.append(p)
    dump('PINS',pins)
    for src,dest in [('eg1279_oracle.cpp','oracle.dylib'),('eg1279_detect.cpp','detect.dylib')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dest)],check=True)
    ct=eye();assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
    original=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
    ws=read(ROOT/'results/overlap_1251_20261110/WINDOWS.json')['windows'][:18]
    found=discover(ct);want={(w['i'],w['s'],w['j'],w['t'],w['n']) for w in ws}
    got={(w['i'],w['s'],w['j'],w['t'],w['n']) for w in found};assert want==got,(len(want),len(got),want-got,got-want)
    branch=original['S3'];inst=Instance(ct,ws,branch['background']);out=inst.solve(cap=300,enumerate_cap=1,known_upper=2)
    edits=[[6,70],[7,83]];assert out['status']=='EXACT' and out['minimum']==2 and branch['best_edit_cells']==edits
    assert inst.oracle(edits)['close'] and independent(ct,ws,branch['background'],edits)['survives']
    assert primary(ct)==12 and len(adjacent(ct))==59
    assert adjacent(ct)==read(ROOT/'results/resync_1277_20261110/NO_DOUBLE.json')['full']['witnesses']
    dump('STAGE0',dict(all_passed=True,windows=found,minimum=out['minimum'],lower=out['lower'],selected_edits=edits,primary=[12,80],adjacent=59,minimum_seconds=out['seconds']))
    clock('stage0_checkpoint',all_passed=True)

def stage1():
    clock('stage1_before')
    original=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
    openings=[[[i,t],[j,t]] for i,j,n in PAIRS for t in range(n)]
    counts={};branches={}
    for tag in ('S3','U'):
        br=original[tag];base=br['background'];copy=br['source_equalities'];pg=partition(L,openings);bg=partition(L,base);allg=partition(L,base+copy)
        counts[tag]=dict(total_positions=sum(L),opening_rank=sum(L)-len(pg),opening_classes=len(pg),background_rank=sum(L)-len(bg),background_extra_rank=len(pg)-len(bg),copy_rank=len(bg)-len(allg),free_hidden_letter_classes=len(allg),positions_in_nonsingleton_classes=sum(len(g) for g in allg if len(g)>1),nonsingleton_classes=sum(len(g)>1 for g in allg),named_letters_known=0)
        branches[tag]=dict(edit_cells=br['best_edit_cells'],windows=[dict(w,offset=w['t']-w['s']) for w in br['original_windows']],fixed_background=base,retained_copy_equalities=copy,classes=allg,selection_scope='S3 complete optimum; U chosen among first5000 enumerated optima, separately counted')
    tiny=[]
    for lens,edges,expected in [([3,3],[[[0,0],[1,0]],[[0,1],[1,1]]],4),([2,2,2],[[[0,0],[1,0]],[[1,0],[2,0]],[[0,0],[2,0]]],4),([3,3],[[[0,0],[1,1]],[[0,1],[1,2]],[[0,0],[0,1]]],3)]:
        groups=partition(lens,edges);assert len(groups)==expected
        # Independent reachability over the tiny labelled graph.
        vertices=[(b,t) for b,n in enumerate(lens) for t in range(n)];adj=collections.defaultdict(set)
        for a,b in edges:adj[tuple(a)].add(tuple(b));adj[tuple(b)].add(tuple(a))
        seen=set();components=0
        for v in vertices:
            if v in seen:continue
            components+=1;todo=[v];seen.add(v)
            while todo:
                for w in adj[todo.pop()]:
                    if w not in seen:seen.add(w);todo.append(w)
        assert components==expected;tiny.append(dict(lengths=lens,edges=edges,expected=expected,dsu=len(groups),flood_fill=components))
    dump('EYE_GEOMETRY',dict(version='eg1279-v1',body_order=NAMES,lengths=L,coordinates='zero-based body clocks; original c1=0; marker c0 removed',opening_tree=NODES,opening_pairs=PAIRS,selected_branch='S3',S3=branches['S3'],U_separate_count_only=branches['U'],counts=counts,warning='Conditional hidden-letter equality classes; neither known letter names nor source authentication. Never combine branches.'))
    dump('STAGE1',dict(counts=counts,tiny_checks=tiny,all_passed=True));clock('stage1_checkpoint',counts=counts)
if __name__=='__main__':run();stage1()
