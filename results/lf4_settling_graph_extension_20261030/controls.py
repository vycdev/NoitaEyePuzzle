"""Prospective physical, abstract-decision, serialization and semantic controls."""
import collections
import copy
import itertools
import random
import shutil
import time
from pathlib import Path
import engines as a
import physical_b as b
import graph as gr
import verify as v


def equal_dirs(left, right):
    left, right = Path(left), Path(right)
    names = sorted(p.name for p in left.iterdir() if p.is_file())
    v.require(names == sorted(p.name for p in right.iterdir() if p.is_file()), "rebuild file set")
    for name in names:
        v.require((left/name).read_bytes() == (right/name).read_bytes(), "rebuild bytes: "+name)
    return names


def instrument(name):
    # (target,x,y) for each input, plus designated C states; all are total.
    definitions = {
        "absorbing_compatible": ([[[0,0,0],[0,1,1]]], {0}),
        "non_C_compatible_cycle": ([[[1,0,0],[1,0,0]],[[0,1,1],[0,1,1]]], set()),
        "recurrent_conflict": ([[[0,0,0],[0,0,1]]], set()),
        "delayed_exit_conflict": ([[[0,0,0],[1,0,1]],[[1,1,1],[1,1,1]]], {1}),
        "finite_uniform_bound": ([[[1,0,0],[1,0,0]],[[1,0,1],[1,0,1]]], {1}),
    }
    edges, compatible = definitions[name]
    nodes = [dict(state=[name, i], C=i in compatible,
                  edges=[[letter]+e for letter, e in enumerate(row)]) for i, row in enumerate(edges)]
    return dict(format="step415.instrument.v1", key=dict(N=2,A=2),
                roots=[dict(left=[],right=[],node=0)], nodes=nodes,
                parents=[[-1,-1]]+[[0,0 if name in ("non_C_compatible_cycle", "finite_uniform_bound") else 1]
                                      for _ in nodes[1:]],
                expanded=len(nodes),complete=True,stop=None)


def brute_bad(g):
    """Full partial-bijection product, used only as a small independent oracle."""
    n = g["key"]["N"]
    answer = []
    for root in range(len(g["nodes"])):
        initial = (root, (-1,)*n)
        seen, todo, bad = {initial}, collections.deque([initial]), False
        while todo and not bad:
            node, f = todo.popleft()
            for _, dest, x, y in g["nodes"][node]["edges"]:
                if (f[x] != -1 and f[x] != y) or any(i != x and t == y for i, t in enumerate(f)):
                    bad = True
                    break
                nf = list(f)
                nf[x] = y
                state = dest, tuple(nf)
                if state not in seen:
                    seen.add(state)
                    todo.append(state)
        answer.append(bad)
    return answer


def hand_cases():
    k = a.spec(6,3)
    s = (tuple(range(6)), (), 0)
    ns, y = a.tick(k, s, 0)
    v.require(ns == ((3,1,5,0,4,2),(0,),3) and y == 3, "guard restoration hand case")
    s = a.reset(k)
    ns, y = a.tick(k,s,1)
    v.require(ns == ((3,4,2,0,1,5),(1,),2) and y == 2, "absent hand case")
    same = (tuple(range(6)), (), -1)
    v.require(a.compatible((same,same)), "both absent compatible")
    v.require(not a.compatible((same,(same[0],(),0))), "one absent incompatible")
    v.require(not a.compatible(((same[0],(0,),0),(same[0],(0,0),0))), "history length retained")
    v.require(not a.compatible(((same[0],(0,1),0),(same[0],(1,0),0))), "history tuple retained")
    count = 0
    for n, alpha in ((6,2),(6,3),(7,2)):
        k, kb = a.spec(n,alpha), b.key(n,alpha)
        v.require(k["U"] == kb["U"], "independent key arrays")
        for label, perm, parity in [("S",k["S"],alpha%2)]+[("U",u,(alpha-1)%2) for u in k["U"]]:
            v.require(sorted(perm) == list(range(n)), label+" permutation")
            v.require(sum(perm[i]>perm[j] for i in range(n) for j in range(i+1,n))%2 == parity, label+" parity")
        for letter, u in enumerate(k["U"]):
            v.require(letter not in [u[j] for j in range(alpha)], "U_a(R) exclusion")
        for hlen in range(4):
            for h in itertools.product(range(alpha),repeat=hlen):
                for p in range(-1,n):
                    s = (tuple(range(n)),h,p)
                    for letter in range(alpha):
                        ns, y = a.tick(k,s,letter)
                        bs, by = b.tick(kb,b.from_deck(s),letter)
                        v.require(ns == b.to_deck(bs) and y == by, "hand engine equality")
                        v.require(y != p, "hand no double")
                        v.require(a.decode(k,s,y) == letter == b.decode(kb,b.from_deck(s),y), "hand inverse decode")
                        v.require(a.undo_deck(k,ns[0],letter) == s[0], "hand inverse deck")
                        count += 1
    return dict(hand_transitions=count, guard_restore=True, absent=True, history_lengths=True,
                parity=True, exclusions=True)


def oracle(n, alpha):
    k, kb = a.spec(n,alpha), b.key(n,alpha)
    cache_a, cache_b = {}, {}
    paths, arm_ticks, conflicts0, conflicts3 = 0, 0, 0, 0
    roots_a, roots_b = a.roots(k), b.roots(kb)
    v.require(roots_a == roots_b, "oracle reset roots")

    def astep(s, letter):
        nonlocal arm_ticks
        if (s,letter) not in cache_a:
            ns, y = a.tick(k,s,letter)
            v.require(a.decode(k,s,y) == letter and a.undo_deck(k,ns[0],letter) == s[0], "oracle A inverse")
            cache_a[(s,letter)] = ns,y
        arm_ticks += 1
        return cache_a[(s,letter)]

    def bstep(s, letter):
        if (s,letter) not in cache_b:
            loc = b.from_deck(s)
            ns, y = b.tick(kb,loc,letter)
            v.require(b.decode(kb,loc,y) == letter and b.undo_locations(kb,ns[0],letter) == loc[0], "oracle B inverse")
            cache_b[(s,letter)] = b.to_deck(ns),y
        return cache_b[(s,letter)]

    def visit(pair, arrows, depth):
        nonlocal paths, conflicts0, conflicts3
        paths += 1
        for burn in (0,3):
            ar = arrows[burn:]
            direct = a.kernel(ar)
            mapped = a.partial_map(ar,n) is not None
            v.require(direct == mapped, "kernel versus partial injection")
            if not direct:
                if burn == 0:
                    conflicts0 += 1
                else:
                    conflicts3 += 1
        if depth == 8:
            return
        for letter in range(alpha):
            l,x = astep(pair[0],letter)
            r,y = astep(pair[1],letter)
            bl,bx = bstep(pair[0],letter)
            br,by = bstep(pair[1],letter)
            v.require((l,r,x,y) == (bl,br,bx,by), "oracle physical discrepancy")
            v.require(x != pair[0][2] and y != pair[1][2], "oracle doubles")
            visit((l,r), arrows+[(x,y)], depth+1)

    for _,_,pair in roots_a:
        visit(pair,[],0)
    return dict(N=n,A=alpha,max_common_length=8,roots=len(roots_a),paths=paths,
                arm_ticks=arm_ticks,conflict_paths_burn0=conflicts0,conflict_paths_burn3=conflicts3,
                distinct_arm_transitions=len(cache_a),status="PASS")


def rehash(dest):
    gr.dump(Path(dest)/"SEAL.json", {p.name: gr.digest(p) for p in sorted(Path(dest).iterdir())
                                    if p.is_file() and p.name != "SEAL.json"})


def prepare(dest):
    dest = Path(dest)
    dest.mkdir(parents=True,exist_ok=False)
    receipt = dict(hand=hand_cases(), instruments={}, physical={}, faults=[], oracles=[])
    expected = {"absorbing_compatible": (True,True,True,0),
                "non_C_compatible_cycle": (False,True,True,0),
                "recurrent_conflict": (False,False,False,None),
                "delayed_exit_conflict": (False,True,False,None),
                "finite_uniform_bound": (True,True,True,1)}
    for name, targets in expected.items():
        first, second = dest/name, dest/(name+"_rebuild")
        for location in (first,second):
            gr.write_bundle(location,instrument(name))
            s = v.bundle(location,instrument=True)
            v.require(tuple(s[key] for key in ("C_entrance","eventual","uniform","uniform_bound")) == targets, "instrument wrong verdict")
            g,c = gr.load(location/"GRAPH.json"),gr.load(location/"CERTIFICATES.json")
            v.require(brute_bad(g) == [d>=0 for d in c["bad_distance"]], "partial-product disagreement")
        receipt["instruments"][name] = dict(summary=s,identical_files=equal_dirs(first,second))
    # Physical C machinery with a genuinely non-involutory face map, needed to
    # catch an erroneous inverse-arrow convention that binary swap maps conceal.
    nc = dict(N=3,A=2,S=[0,1,2],U=[[1,0,2],[0,2,1]],mode="LF4",guard=True)
    rows = [((),(),(((0,1,2),(),-1),((1,2,0),(),-1)))]
    d = a.reset(nc)
    d01 = a.tick(nc,a.tick(nc,d,0)[0],1)[0][0]
    d10 = a.tick(nc,a.tick(nc,d,1)[0],0)[0][0]
    v.require(d01 == (1,2,0) and d10 == (2,0,1), "noncommuting control unexpectedly commutes")
    for name,k,rr in [("noncommuting",nc,rows),
                      ("K0",a.spec(6,2,mode="K0"),None),
                      ("guard_off",a.spec(6,2,guard=False),None)]:
        left,right = dest/name,dest/(name+"_rebuild")
        gr.write_bundle(left,gr.build(k,root_rows=rr))
        gr.write_bundle(right,b.construct(k,root_rows=rr))
        s = v.bundle(left,k,rr)
        v.bundle(right,k,rr)
        receipt["physical"][name] = dict(summary=s,identical_files=equal_dirs(left,right))
    # Exact small random instruments exercise the monitor criterion against a
    # full partial-bijection product, including forward and reverse conflicts.
    rng = random.Random(415)
    for trial in range(48):
        nodes = [dict(state=i,C=False,edges=[[a0,rng.randrange(4),rng.randrange(3),rng.randrange(3)]
                                           for a0 in range(2)]) for i in range(4)]
        g = dict(nodes=nodes,key=dict(N=3,A=2),complete=True,
                 roots=[dict(node=i) for i in range(4)],parents=[[-1,-1]]*4)
        c = gr.certify(g)
        v.require(brute_bad(g) == [d>=0 for d in c["bad_distance"]], "random monitor equivalence")
    receipt["random_full_product_checks"] = 48

    # Every cap/status branch is a serialized rehearsal, not just an exception.
    receipt["caps"] = {}
    kcap = a.spec(6,2)
    for name,kwargs in (("state",dict(max_states=16)),("time",dict(max_seconds=0)),
                        ("storage",dict(max_bytes=32768)),("pilot",dict(limit=1))):
        d1,d2 = dest/("cap_"+name),dest/("cap_"+name+"_rebuild")
        gr.write_bundle(d1,gr.build(kcap,**kwargs))
        gr.write_bundle(d2,b.construct(kcap,**kwargs))
        s = v.bundle(d1,kcap)
        v.bundle(d2,kcap)
        v.require(s["status"] == "CAPPED" and all(s[p] == "UNKNOWN" for p in ("C_entrance","eventual","uniform")), "cap promoted")
        receipt["caps"][name] = dict(summary=s,identical_files=equal_dirs(d1,d2))
    for repetition in range(2):
        gr.write_bundle(dest/("cap_product_"+str(repetition)),instrument("finite_uniform_bound"),product_seconds=0)
        s = v.bundle(dest/("cap_product_"+str(repetition)),instrument=True)
        v.require(s["C_entrance"] is True and s["eventual"] is True and s["uniform"] == "UNKNOWN", "product cap damaged weaker claims")
    receipt["caps"]["product"] = dict(summary=s,identical_files=equal_dirs(dest/"cap_product_0",dest/"cap_product_1"))

    # Every semantic carrier is changed AND rehashed. Two fresh copies of each
    # carrier are reconstructed before freeze and rejected by the same consumer.
    faults = []
    def add(name, source, filename, mutate, key=None, roots=None, abstract=False):
        faults.append((name,source,filename,mutate,key,roots,abstract))
    src = dest/"guard_off"
    add("changed_transition",src,"GRAPH.json",lambda g: g["nodes"][0]["edges"][0].__setitem__(1,0),a.spec(6,2,guard=False))
    add("changed_output",src,"GRAPH.json",lambda g: g["nodes"][0]["edges"][0].__setitem__(2,5),a.spec(6,2,guard=False))
    add("false_reachability",src,"GRAPH.json",lambda g: g["parents"][-1].__setitem__(0,len(g["nodes"])-1),a.spec(6,2,guard=False))
    add("omitted_edge",src,"GRAPH.json",lambda g: g["nodes"][0]["edges"].pop(),a.spec(6,2,guard=False))
    add("duplicate_edge",src,"GRAPH.json",lambda g: g["nodes"][0]["edges"].append(g["nodes"][0]["edges"][0]),a.spec(6,2,guard=False))
    add("missing_previous_face",src,"GRAPH.json",lambda g: g["nodes"][0]["state"][0].pop(),a.spec(6,2,guard=False))
    add("missing_root",src,"GRAPH.json",lambda g: g["roots"].pop(),a.spec(6,2,guard=False))
    add("duplicate_node",src,"GRAPH.json",lambda g: g["nodes"].append(g["nodes"][0]),a.spec(6,2,guard=False))
    add("false_C",src,"GRAPH.json",lambda g: g["nodes"][0].__setitem__("C",not g["nodes"][0]["C"]),a.spec(6,2,guard=False))
    src = dest/"noncommuting"
    def reverse_map(c):
        m = next(m for m in c["cyclic_maps"] if m["map"] != list(range(3)))
        f = m["map"]
        m["map"] = [f.index(i) for i in range(3)]
    add("wrong_arrow_orientation",src,"CERTIFICATES.json",reverse_map,nc,rows)
    add("false_SCC",src,"CERTIFICATES.json",lambda c: c["components"].pop(),nc,rows)
    add("false_SCC_map",src,"CERTIFICATES.json",lambda c: c["cyclic_maps"][0].__setitem__("map",[0,0,0]),nc,rows)
    add("false_report_status",src,"SUMMARY.json",lambda s: s.__setitem__("status","CAPPED"),nc,rows)
    add("false_table",src,"SUMMARY.json",lambda s: s.__setitem__("edges",0),nc,rows)
    src = dest/"finite_uniform_bound"
    add("contradictory_rank",src,"CERTIFICATES.json",lambda c: c["uniform"]["rank"].__setitem__(0,99),abstract=True)
    add("false_monitor_reachability",src,"CERTIFICATES.json",lambda c: c["monitors"][0]["distance"].__setitem__(0,99),abstract=True)
    add("false_bad_set",src,"CERTIFICATES.json",lambda c: c["bad_distance"].__setitem__(0,-1),abstract=True)
    src = dest/"non_C_compatible_cycle"
    add("false_loop",src,"CERTIFICATES.json",lambda c: c["C_entrance"]["witness"].__setitem__("cycle",[0]),abstract=True)
    add("false_eventual_status",src,"CERTIFICATES.json",lambda c: c["eventual"].__setitem__("holds",False),abstract=True)
    src = dest/"delayed_exit_conflict"
    add("false_uniform_status",src,"CERTIFICATES.json",lambda c: c["uniform"].__setitem__("holds",True),abstract=True)
    add("false_conflict_suffix",src,"CERTIFICATES.json",lambda c: c["uniform"]["conflict_suffix"].__setitem__("word",[0,0]),abstract=True)
    src = dest/"recurrent_conflict"
    add("false_recurrent_conflict",src,"CERTIFICATES.json",lambda c: c["eventual"]["witness"].__setitem__("cycle",[0]),abstract=True)
    for name,source,filename,mutate,k,roots,abstract in faults:
        reasons = []
        copies = []
        for repetition in range(2):
            target = dest/("fault_"+name+"_"+str(repetition))
            shutil.copytree(source,target)
            payload = gr.load(target/filename)
            mutate(payload)
            gr.dump(target/filename,payload)
            rehash(target)
            try:
                v.bundle(target,k,roots,instrument=abstract)
            except (ValueError,KeyError,IndexError,TypeError) as error:
                reasons.append(str(error))
            else:
                raise ValueError("accepted semantic fault: "+name)
            copies.append(target)
        receipt["faults"].append(dict(name=name,rejections=reasons,identical_files=equal_dirs(*copies)))
    # A literal previous-face-only counterexample: dropping p invents a loop.
    # Retain it as a serialized physical carrier, not an abstract graph anecdote.
    k = a.spec(6,2)
    g = gr.build(k,limit=256)
    false_loop = None
    for node,row in enumerate(g["nodes"]):
        if node >= g["expanded"]:
            continue
        for length in range(1,7):
            for word in itertools.product(range(2),repeat=length):
                pair = a.freeze_pair(row["state"])
                for letter in word:
                    pair = tuple(a.tick(k,s,letter)[0] for s in pair)
                original = a.freeze_pair(row["state"])
                if pair != original and all(x[:2] == y[:2] for x,y in zip(pair,original)):
                    false_loop = dict(start=original,end=pair,word=list(word))
                    break
            if false_loop:
                break
        if false_loop:
            break
    v.require(false_loop is not None,"missing previous-register-only false-loop fixture")
    gr.dump(dest/"PREVIOUS_FACE_FALSE_LOOP.json",false_loop)
    # Independent replay, including a separately reconstructed fixture carrier.
    gr.dump(dest/"PREVIOUS_FACE_FALSE_LOOP_REBUILT.json",false_loop)
    for filename in ("PREVIOUS_FACE_FALSE_LOOP.json","PREVIOUS_FACE_FALSE_LOOP_REBUILT.json"):
        f = gr.load(dest/filename)
        pair = tuple(b.from_deck(s) for s in f["start"])
        for letter in f["word"]:
            pair = tuple(b.tick(b.key(6,2),s,letter)[0] for s in pair)
        end = tuple(b.to_deck(s) for s in pair)
        v.require(end == a.freeze_pair(f["end"]) and end != a.freeze_pair(f["start"]), "previous-face false loop not rejected")
    receipt["previous_face_false_loop"] = false_loop
    # Send this exact omitted-register loop through the production consumer.
    full = gr.build(k)
    baseline = dest/"previous_register_baseline"
    baseline_b = dest/"previous_register_baseline_rebuild"
    gr.write_bundle(baseline,full)
    gr.write_bundle(baseline_b,b.construct(k))
    v.bundle(baseline,k)
    v.bundle(baseline_b,k)
    equal_dirs(baseline,baseline_b)
    entry = next(i for i,r in enumerate(full["nodes"]) if a.freeze_pair(r["state"]) == a.freeze_pair(false_loop["start"]))
    root,stem = gr.root_stem(full,entry)
    _,stem_trace = gr.follow(full,full["roots"][root]["node"],stem)
    _,laps = gr.follow(full,entry,false_loop["word"]*2)
    bogus = dict(root=root,stem=stem,cycle=false_loop["word"],entry=entry,
                 entry_state=full["nodes"][entry]["state"],stem_trace=stem_trace,two_laps=laps)
    rejected,copies = [],[]
    for repetition in range(2):
        target = dest/("fault_previous_face_only_false_loop_"+str(repetition))
        shutil.copytree(baseline,target)
        c = gr.load(target/"CERTIFICATES.json")
        c["C_entrance"]["witness"] = bogus
        gr.dump(target/"CERTIFICATES.json",c)
        rehash(target)
        try:
            v.bundle(target,k)
        except ValueError as error:
            rejected.append(str(error))
        else:
            raise ValueError("accepted loop that drops previous face")
        copies.append(target)
    receipt["faults"].append(dict(name="previous_face_only_false_loop",rejections=rejected,
                                   identical_files=equal_dirs(*copies)))
    for n,alpha in ((6,2),(6,3),(7,2)):
        receipt["oracles"].append(oracle(n,alpha))
    gr.dump(dest/"CONTROLS.json",receipt)
    return receipt
