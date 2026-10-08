import argparse, hashlib, itertools, json
from pathlib import Path
OUT=Path(__file__).resolve().parent
ALPH=(0,1,2)
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write_new(path,obj):
    assert not path.exists(),path
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def partitions(n):
    out=[]
    def rec(a,mx):
        if len(a)==n: out.append(tuple(a)); return
        for x in range(mx+2): rec(a+[x],max(mx,x))
    rec([0],0); return out
def violations(word,mapping):
    last={}; out=[]
    for pos,label in enumerate(word):
        cl=mapping[label]
        if cl in last and last[cl][0]==label: out.append((pos,label,cl,last[cl][1]))
        last[cl]=(label,pos)
    return out
def is_coarsening(fine,coarse):
    return all(coarse[i]==coarse[j] for i in range(len(fine)) for j in range(len(fine)) if fine[i]==fine[j])
def merge_classes(mapping,a,b):
    v=tuple(a if x==b else x for x in mapping); ren={}; out=[]
    for x in v:
        if x not in ren: ren[x]=len(ren)
        out.append(ren[x])
    return tuple(out)
def repair(word,mapping):
    current=tuple(mapping); steps=[]; initial=len(violations(word,current))
    for _ in range(initial+1):
        bad=violations(word,current)
        if not bad: return current,steps,True
        pos,label,cl,prev=bad[0]
        if pos==prev+1: return current,steps,False
        middle=word[prev+1:pos]
        targets=sorted({current[x] for x in middle if current[x]!=cl},key=lambda d:min(i for i,x in enumerate(current) if x==d))
        if not targets: return current,steps,False
        target=targets[0]; before={v[0] for v in bad}; nxt=merge_classes(current,cl,target)
        after={v[0] for v in violations(word,nxt)}
        assert after.issubset(before) and pos not in after
        steps.append({'violation_position':pos,'repeated_label':label,
          'merged_class_representatives':[min(i for i,x in enumerate(current) if x==cl),min(i for i,x in enumerate(current) if x==target)],
          'violation_count_before':len(before),'violation_count_after':len(after)})
        current=nxt
    raise AssertionError('repair did not terminate')
def freeze():
    menu={'alphabet':list(ALPH),'word_lengths':list(range(1,7)),
      'words':[list(w) for n in range(1,7) for w in itertools.product(ALPH,repeat=n)],
      'partitions_of_three':[list(x) for x in partitions(3)],
      'controls':{'adjacent_repeat':[0,0],'aba':[0,1,0],
        'multi_split_word':[0,1,0,2,3,2],'multi_split_partition':[[0,1],[2,3]]}}
    mpath=OUT/'SYNTHETIC_MENU.json'; write_new(mpath,menu)
    receipt={'status':'FROZEN_SYNTHETIC_ONLY_BEFORE_ENUMERATION','source_sha256':sha(Path(__file__)),
      'menu_sha256':sha(mpath),'word_count':len(menu['words']),'lengths':[1,2,3,4,5,6],
      'partition_count':len(menu['partitions_of_three']),'alphabet':list(ALPH),
      'data_policy':'synthetic symbols/sequences only; no corpus, actual input, private material, or hidden item read'}
    write_new(OUT/'STARTED.json',receipt)
    write_new(OUT/'EXECUTION.json',{'status':'STARTED_AFTER_MENU_AND_SOURCE_FREEZE','source_sha256':sha(Path(__file__)),
      'started_sha256':sha(OUT/'STARTED.json'),'menu_sha256':sha(mpath),'actual_data_opened':False})
    print(json.dumps({'status':receipt['status'],'words':receipt['word_count'],'partitions':receipt['partition_count']}))
def run():
    start=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8')); exe=json.loads((OUT/'EXECUTION.json').read_text(encoding='utf-8'))
    assert start['source_sha256']==exe['source_sha256']==sha(Path(__file__))
    assert start['menu_sha256']==exe['menu_sha256']==sha(OUT/'SYNTHETIC_MENU.json')
    menu=json.loads((OUT/'SYNTHETIC_MENU.json').read_text(encoding='utf-8')); parts=[tuple(x) for x in menu['partitions_of_three']]; words=[tuple(x) for x in menu['words']]
    total_coarsen=0; repair_maps=0; repaired=0; repair_merges=0; targeted_checks=0
    adjacent_words=[w for w in words if any(w[i]==w[i+1] for i in range(len(w)-1))]
    no_adj=[w for w in words if w not in adjacent_words]
    for w in words:
        for p in parts:
            fine={v[0] for v in violations(w,p)}
            for q in parts:
                if is_coarsening(p,q):
                    total_coarsen+=1; coarse={v[0] for v in violations(w,q)}
                    assert coarse.issubset(fine),(w,p,q,fine,coarse)
        if w not in adjacent_words:
            for p in parts:
                repair_maps+=1; fixed,steps,ok=repair(w,p)
                assert ok and not violations(w,fixed); repaired+=1; repair_merges+=len(steps)
                assert len(steps)<=len(violations(w,p))
                bad=violations(w,p)
                if bad:
                    pos,label,cl,prev=bad[0]
                    for midlabel in w[prev+1:pos]:
                        d=p[midlabel]
                        if d!=cl:
                            trial=merge_classes(p,cl,d)
                            assert pos not in {v[0] for v in violations(w,trial)}
                            targeted_checks+=1
    adjacent=(0,0); adjacent_checks=0
    for p in parts:
        assert violations(adjacent,p); fixed,steps,ok=repair(adjacent,p); assert not ok; adjacent_checks+=1
    aba=(0,1,0); legal_aba=[p for p in partitions(2) if not violations(aba,p)]; assert legal_aba==[(0,0)]
    trap=(0,1,0,2,3,2); one=(0,0,0,0); assert not violations(trap,one)
    legal_splits=[]; singleton_splits=[]
    for mask in range(8):
        left={0}|{i+1 for i in range(3) if mask>>i&1}
        if len(left)==4: continue
        side=tuple(0 if i in left else 1 for i in range(4))
        if not violations(trap,side):
            legal_splits.append(tuple(sorted(left)))
            if len(left)==1 or len(left)==3: singleton_splits.append(tuple(sorted(left)))
    assert not singleton_splits and (0,1) in legal_splits
    parts4=partitions(4); refinement_checks=0
    for fine in parts4:
        if violations(trap,fine): continue
        for coarse in parts4:
            if is_coarsening(fine,coarse): assert not violations(trap,coarse); refinement_checks+=1
    result={'status':'PASS_SYNTHETIC_THEOREM_AND_ORACLE_CHECKS','synthetic_only':True,
      'exhaustive_menu':{'words':len(words),'word_lengths':[1,2,3,4,5,6],'alphabet_size':3,'partitions_of_three':len(parts)},
      'merge_properties':{'coarsening_pairs_checked':total_coarsen,'violation_sets_monotone_nonincreasing':True,
        'maps_repaired_for_all_no_adjacent_repeat_cases':repaired,'repair_cases':repair_maps,
        'total_greedy_merges':repair_merges,'targeted_interval_merge_fixes_checked':targeted_checks,
        'termination_bound':'Each merge reduces class count, removes at least one violation, and adds none. At most C-1 merges and at most the initial violation count.'},
      'adjacent_exact_repeat_control':{'word':[0,0],'partitions_tested':adjacent_checks,'all_maps_irreparable':True,
        'all_one_legality_condition':'No body contains adjacent identical event labels.'},
      'aba_control':{'word':list(aba),'legal_two-label_partitions':[list(x) for x in legal_aba],
        'conclusion':'A-B-A forces both labels into one class; whole-class merges preserve this; legal splits must retain the must-link.'},
      'split_trap_control':{'word':list(trap),'all_one_legal':True,'legal_single_label_vs_rest_splits':singleton_splits,
        'legal_multi_label_bipartitions':[list(x) for x in legal_splits],'example_partition':[[0,1],[2,3]],
        'legal_refinement_coarsening_checks':refinement_checks},
      'design':{'merge_candidates':'For a first violation A...A, merge A’s class with any distinct class represented in the open interval. Each such merge fixes the witness and creates no violations.',
        'deterministic_smallest_loss':'With a fixed language score S_text defined for arbitrary maps, score every witness-fixing merge and choose minimum loss S_text(old)-S_text(new); tie-break by lexicographically smallest canonical map. Apply the hard recency objective only after legality, because illegal maps have channel score -infinity. This is a proposal rule, not a global optimum/recovery guarantee.',
        'legal_split':'Enumerate nontrivial bipartitions of must-link components in a class; accept only if the chronological oracle confirms legality in every body. Do not restrict to singleton moves.',
        'split_reachability':'Every legal refinement is reachable through legal bipartitions because each intermediate coarsening of a legal target remains legal. Strictly score-improving-only search is incomplete; retain non-improving legal states if coverage matters.',
        'scope':'Synthetic theorem and tiny exhaustive controls only; no actual map/candidate recovery or ranking.'}}
    write_new(OUT/'REVIEW_RESULT.json',result)
    print(json.dumps({'status':result['status'],'words':len(words),'coarsening_checks':total_coarsen,'repair_cases':repair_maps,
      'repair_merges':repair_merges,'adjacent_impossible_maps':adjacent_checks,'split_trap_legal_splits':[list(x) for x in legal_splits]}))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','run']);stage=ap.parse_args().stage
    freeze() if stage=='freeze' else run()
