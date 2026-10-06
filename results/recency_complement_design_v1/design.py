from itertools import product
from pathlib import Path
import json, time


def legal(pool, bodies):
    pool=set(pool)
    for body in bodies:
        projected=[x for x in body if x in pool]
        if any(a==b for a,b in zip(projected,projected[1:])):
            return False
    return True


def complement_legal_by_projection(pool, alphabet, bodies):
    outside=set(alphabet)-set(pool)
    for body in bodies:
        projected=[x for x in body if x in outside]
        if any(a==b for a,b in zip(projected,projected[1:])):
            return False
    return True


def complement_legal_by_return_gap(pool, alphabet, bodies):
    inside=set(pool); outside=set(alphabet)-inside
    for body in bodies:
        for i,x in enumerate(body):
            if x not in outside: continue
            for y in body[i+1:]:
                if y==x: return False
                if y in outside: break
    return True


def partitions(xs):
    if not xs:
        yield ()
        return
    h,*tail=xs
    for p in partitions(tail):
        yield ((h,),)+p
        for i,b in enumerate(p):
            yield p[:i]+((h,)+b,)+p[i+1:]


def words(n,max_len):
    a=range(n)
    for k in range(max_len+1):
        yield from product(a,repeat=k)


def test():
    t0=time.perf_counter(); word_tests=0; subsets=0; legal_pool_checks=0
    for n in range(1,6):
        a=tuple(range(n))
        for w in words(n,5):
            bodies=(w,)  # each body resets independently
            for mask in range(1<<n):
                s={i for i in a if mask>>i&1}
                p=complement_legal_by_projection(s,a,bodies)
                g=complement_legal_by_return_gap(s,a,bodies)
                assert p==g,(n,w,s,p,g)
                subsets+=1
                if legal(s,bodies):
                    legal_pool_checks+=1
                    # Exhaustively tested below that legal blocks in a legal partition
                    # always have legal complements.
            word_tests+=1
    partition_body_cases=0; legal_partitions=0
    for n in range(1,6):
        a=tuple(range(n)); ps=list(partitions(list(a)))
        short=list(words(n,3))
        # For each body pair, bodies are reset; legality is checked independently.
        for w1 in short:
            for w2 in short:
                bodies=(w1,w2)
                for part in ps:
                    if all(legal(block,bodies) for block in part):
                        legal_partitions+=1
                        for block in part:
                            assert complement_legal_by_projection(block,a,bodies)
                            assert complement_legal_by_return_gap(block,a,bodies)
                    partition_body_cases+=1
    # Counterexample to the weaker rule “S is legal”: S={1} is legal but its
    # complement {0,2} is not for body 0,1,0. A full legal partition cannot use it.
    a=(0,1,2); body=((0,1,0),); S={1}
    assert legal(S,body)
    assert not complement_legal_by_projection(S,a,body)
    assert not complement_legal_by_return_gap(S,a,body)
    assert not legal({0,2},body)
    # Positive 83-label fixed-partition control. Every body contains each label
    # at most once, so all chosen blocks and complements are legal. Body boundaries reset.
    a=tuple(range(83)); part=tuple(tuple(range(i,min(i+3,83))) for i in range(0,83,3))
    bodies=(tuple(range(83)),tuple(reversed(range(83))))
    assert len(part)==28 and sum(map(len,part))==83 and all(len(b)<=3 for b in part)
    assert all(legal(b,bodies) and complement_legal_by_projection(b,a,bodies) for b in part)
    # Forced equality: a return A ... A with all interior labels already in one
    # equality component forces A into that component in every valid partition.
    def closure(n,words0):
        comps=[{i} for i in range(n)]
        def root(x):
            for c in comps:
                if x in c:return c
        merges=[]
        changed=True
        while changed:
            changed=False
            for w in words0:
                for i,x in enumerate(w):
                    for j in range(i+1,len(w)):
                        if w[j]!=x: continue
                        interior=w[i+1:j]
                        if interior:
                            # All interior must be in one component.
                            cs=[c for c in comps if any(y in c for y in interior)]
                            if len(cs)==1 and all(y in cs[0] for y in interior):
                                c=cs[0]
                                if x not in c:
                                    xcomp=next(c0 for c0 in comps if x in c0)
                                    merged=set(c)|set(xcomp)
                                    comps[:]=[c0 for c0 in comps if not (c0 & merged)]
                                    comps.append(merged); changed=True; merges.append((x,sorted(merged)))
                        break
        return sorted([sorted(c) for c in comps],key=lambda c:c[0]),merges
    # ABA forces A=B through the base case with one interior label.
    aba,aba_merges=closure(2,[(0,1,0)])
    assert aba==[[0,1]]
    # With no ABA pattern no unions are inferred.
    no_aba,none=closure(3,[(0,1,2)])
    assert no_aba==[[0],[1],[2]] and not none
    # Validate forced equality is sound against all full partitions on n<=5 and
    # all single-body words through length 5: every valid partition co-locates each inferred pair.
    forced_checks=0
    for n in range(1,6):
        a=tuple(range(n)); ps=list(partitions(list(a)))
        for w in words(n,5):
            comps,_=closure(n,[w])
            forced={tuple(c) for c in comps if len(c)>1}
            for part in ps:
                if all(legal(b,(w,)) for b in part):
                    owner={x:i for i,b in enumerate(part) for x in b}
                    for c in forced:
                        assert len({owner[x] for x in c})==1,(n,w,part,c)
                    forced_checks+=1
    propagated,propagated_merges=closure(4,[(1,2,1),(0,1,2,0)])
    assert propagated==[[0,1,2],[3]] and any(m[0]==0 for m in propagated_merges)
    propagation_partition_checks=0
    for part in partitions([0,1,2,3]):
        if all(legal(b,((1,2,1),(0,1,2,0))) for b in part):
            owner={x:i for i,b in enumerate(part) for x in b}
            assert len({owner[x] for x in (0,1,2)})==1
            propagation_partition_checks+=1
    return {'status':'PASS_SYNTHETIC_COMPLEMENT_AND_EQUALITY_CONTROLS','actual_data_read':False,'single_body_words_tested':word_tests,'subset_complement_equivalence_checks':subsets,'legal_pool_cases':legal_pool_checks,'two_reset_body_partition_cases':partition_body_cases,'legal_partitions_checked':legal_partitions,'legal_S_illegal_complement_counterexample':{'alphabet':[0,1,2],'body':[0,1,0],'S':[1],'complement':[0,2]},'fixed83_partition_control':{'labels':83,'partition_sizes':[3]*27+[2],'bodies':'forward and reverse; independent resets','all_blocks_and_complements_legal':True},'forced_equality':{'rule':'if every interior label between two equal occurrences belongs to one forced-equivalence component, merge the repeated label into that component; iterate to fixed point','ABA_control_components':aba,'no_ABA_control_components':no_aba,'sound_partition_checks':forced_checks,'propagation_control_components':propagated,'propagation_control_merge_log':propagated_merges,'propagation_control_partition_checks':propagation_partition_checks},'runtime_seconds':round(time.perf_counter()-t0,6)}

if __name__=='__main__':
    r=test(); Path(__file__).with_name('result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')




