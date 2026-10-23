"""Structural affine-equation audit only; never fit a key or plaintext.

Partial maps are published aligned symbol pairs. Certificates use fixed points,
commutation and cycle lengths, invariant under ANY injective relabelling. No
initial-deck or per-letter-action variables, solver, cribs or key estimates.
"""
import ast
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

from solitaire83_and_affine_audit import OUT, ROOT, GEN, ALPHABETS, messages, save, load, sha, check_time

SOURCES = GEN / "sources"


def compose(f, g):
    return {x:f[y] for x,y in g.items() if y in f}


def inverse(f):
    return {y:x for x,y in f.items()}


def cycles(f):
    out, seen = [], set()
    for x in sorted(f):
        path=[]; cur=x
        while cur in f and cur not in seen and cur not in path:
            path.append(cur);cur=f[cur]
        if cur in path:
            out.append(path[path.index(cur):])
        seen.update(path)
    return out


def map_record(name, a, b, left, right):
    assert len(left)==len(right)
    f={};positions={}
    for i,(x,y) in enumerate(zip(left,right)):
        assert x not in f or f[x]==y
        f[x]=y;positions.setdefault(x,[]).append([a["start"]+i,b["start"]+i])
    assert len(set(f.values()))==len(f)
    return dict(name=name,a=a,b=b,length=len(left),map=sorted(f.items()),positions=positions,
                extra_occurrences=len(left)-len(f),cycles=cycles(f))


def packet_from_diag(msgs,trim=0):
    data=json.loads((SOURCES/"noiteyes_diag.json").read_bytes())
    out=[]
    for i,p in enumerate(data["pairs"]):
        a=dict(p["a"]);b=dict(p["b"])
        for v in (a,b):
            v["msg"]=v["msg"].replace("-","")
            v["start"]+=trim;v["end"]-=trim
        out.append(map_record(f"D{i:02d}"+(f"t{trim}" if trim else ""),a,b,
                              msgs[a["msg"]][a["start"]:a["end"]],msgs[b["msg"]][b["start"]:b["end"]]))
    return out


def packet_from_community(msgs):
    # Parse only named literal dictionaries, never execute downloaded Python
    # and never compile its embedded eye_messages assignment.
    names=("isomorph_set_2","isomorph_set_2m","isomorph_set_3","isomorph_set_S")
    tree=ast.parse((SOURCES/"community_isomorph_data.py").read_text("utf8"))
    sets={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
          and isinstance(n.targets[0],ast.Name) and n.targets[0].id in names}
    order=list(msgs);out=[];checks=[]
    for name in names:
        source=sets[name];occ=[]
        for j,o in enumerate(source["isomorphs"]):
            m,start=o["pos"];text=o["ct"]
            # This source writes numeric0 as '~', since an ASCII32 SPACE
            # would be invisible. Record the explicit alias; never silent repair.
            wire=[0 if ch=="~" else ord(ch)-32 for ch in text]
            assert msgs[order[m]][start:start+len(wire)]==wire
            occ.append((dict(msg=order[m],start=start,end=start+len(wire)),wire))
            checks.append(dict(set=name,occurrence=j,declared_length=source["length"],actual_length=len(wire),exact_canonical_match=True,
                               tilde_zero_alias_positions=[i for i,ch in enumerate(text) if ch=="~"]))
        # Literal actual string length controls the aligned extent, never pad.
        for i,j in itertools.combinations(range(len(occ)),2):
            a,left=occ[i];b,right=occ[j]
            out.append(map_record(name+f"_{i}_{j}",a,b,left,right))
    return out,checks


def direct_certificates(packet):
    result=[]
    for p,q in itertools.combinations(packet,2):
        f,g=dict(p["map"]),dict(q["map"])
        agree=[x for x in f.keys()&g.keys() if f[x]==g[x]]
        differ=[x for x in f.keys()&g.keys() if f[x]!=g[x]]
        if len(agree)>=2 and differ:
            xs=sorted(agree)[:2];z=min(differ)
            result.append(dict(kind="two_point_agreement_then_disagreement",maps=[p["name"],q["name"]],
                               equal=[[x,f[x]] for x in xs],conflict=[z,f[z],g[z]],
                               proof="Two affine maps agreeing at two distinct coordinates have equal slope and intercept; injectivity forbids the two conflict labels becoming equal."))
        fg,gf=compose(f,g),compose(g,f)
        agree=sorted(x for x in fg.keys()&gf.keys() if fg[x]==gf[x])
        differ=sorted(x for x in fg.keys()&gf.keys() if fg[x]!=gf[x])
        if agree and differ:
            x,z=agree[0],differ[0]
            result.append(dict(kind="commutator_translation",maps=[p["name"],q["name"]],
                               equal=[x,g[x],fg[x],f[x],gf[x]],conflict=[z,g[z],fg[z],f[z],gf[z]],
                               proof="f*g and g*f have equal slope over a field. Agreement at one point forces equal intercepts, contradicted at the other point."))
    return result


def word_certificates(packet,max_depth=4):
    gens=[]
    for p in packet:
        f=dict(p["map"])
        gens.extend([(p["name"],f),(p["name"]+"^-1",inverse(f))])
    frontier=[((),{i:i for i in range(83)})]
    found={};examined=Counter()
    for depth in range(1,max_depth+1):
        nxt=[];seen=set()
        for word,f in frontier:
            for name,g in gens:
                if word and (word[-1]+"^-1"==name or name+"^-1"==word[-1]):
                    continue
                h=compose(g,f)
                if len(h)<2:continue
                sig=tuple(sorted(h.items()))
                if sig in seen:continue
                seen.add(sig);examined[str(depth)]+=1
                w=word+(name,)
                fixed=sorted(x for x,y in h.items() if x==y)
                moved=sorted(x for x,y in h.items() if x!=y)
                if len(fixed)>=2 and moved and "AGL" not in found:
                    found["AGL"]=dict(word=list(w),fixed=fixed[:2],moved=[moved[0],h[moved[0]]],partial_map=sorted(h.items()))
                bad=[c for c in cycles(h) if len(c) not in (1,2,41,82,83)]
                if bad and "AGL_cycle" not in found:
                    found["AGL_cycle"]=dict(word=list(w),forbidden_cycle=bad[0],partial_map=sorted(h.items()))
                oddbad=[c for c in cycles(h) if len(c) not in (1,41,83)]
                if oddbad and "QR" not in found:
                    found["QR"]=dict(word=list(w),forbidden_cycle=oddbad[0],partial_map=sorted(h.items()))
                nxt.append((w,h))
        if "AGL" in found and "QR" in found:break
        frontier=nxt
        check_time()
    return dict(certificates=found,word_maps_by_depth=dict(examined),max_depth=max_depth,
                scope="Only invariant contradictions; absence is UNKNOWN, never a satisfiability result. Partial-map duplicates pruned per depth. No coordinates, initial deck, plaintext or action key fitted.")


def synthetic():
    # Positive conjugated affine maps with arbitrary numeric card labels.
    import random
    rng=random.Random(2026102302)
    coords=list(range(83));rng.shuffle(coords);label={x:i for i,x in enumerate(coords)}
    packet=[]
    for i,(a,b) in enumerate(((3,7),(4,11),(1,9))):
        f={x:label[(a*coords[x]+b)%83] for x in range(83)}
        packet.append(dict(name=f"public_affine_{i}",map=sorted(f.items())))
    assert not direct_certificates(packet)
    # Every composition is affine; a full map with two fixed points is identity.
    checked=word_certificates(packet,3)
    assert not checked["certificates"]
    # Explicit contradiction, independent of coordinate names: f fixes0,1,
    # but moves2. No affine map in any characteristic with distinct0/1 labels.
    bad=[dict(name="f",map=[[0,0],[1,1],[2,3]]),dict(name="id",map=[[0,0],[1,1],[2,2]])]
    assert direct_certificates(bad)
    # The odd-order C83:C41 group cannot contain a2-cycle, even partially.
    swap=[dict(name="swap",map=[[0,1],[1,0]])]
    odd=word_certificates(swap,1)
    assert "QR" in odd["certificates"] and "AGL" not in odd["certificates"]
    # AGL(1,83): a=1 nonzero translations have cycles83; otherwise conjugate
    # to multiplication with cycles ord(a)|82, plus one fixed point.
    hist=Counter()
    for a in range(1,83):
        for b in range(83):
            f={x:(a*x+b)%83 for x in range(83)}
            cs=cycles(f);assert all(len(c) in (1,2,41,82,83) for c in cs)
            if a in {x*x%83 for x in range(1,83)}:
                assert all(len(c) in (1,41,83) for c in cs)
            fixed=sum(len(c)==1 for c in cs)
            assert fixed in (0,1,83)
            hist[str(fixed)]+=1
    return dict(status="PASS",positive_conjugated_affine_maps=3,positive_word_check=checked,
                fixed_point_histogram=dict(hist),full_affine_maps_enumerated=6806,
                contradiction_control=True,odd_subgroup_two_cycle_control=True,
                synthetic_seed=2026102302,unknown_key_recovery=False,gate_credit=0)


def repeat_reuse(msgs):
    seq=list(msgs.values()); ds=[];mult=[]
    for t in range(1,max(map(len,seq))):
        diffs={(v[t]-v[t-1])%83 for v in seq if len(v)>t}
        ds.append(len(diffs));mult.append(sum(len(v)>t for v in seq))
    prob=Fraction(1)
    for d in ds:prob*=Fraction(83-d,83)
    tests=0
    for A in ALPHABETS.values():
        m=len(A)
        # K_t=U+m*t mod83: plaintext-independent stream with uniform marginal
        # masks but correlated increments. All plaintext pairs avoid a double.
        for p,q in itertools.product(range(m),repeat=2):
            assert (q-p+m)%83!=0;tests+=1
    return dict(common_iid83_stream_reset_each_message=dict(
                    distinct_difference_constraints=sum(ds),constraints_per_time=ds,
                    distinct_difference_histogram=dict(Counter(ds)),expected_repeats=1027/83,
                    probability_zero=float(prob),exact_fraction=str(prob),
                    assumptions="Fixed plaintext; K0,K1,... iid uniform83, same K_t reused at each message position, canonical numerical labels, no nonce/phase offset. Differences dK_t are jointly iid uniform83. d_t=number of distinct plaintext differences at time t equals observed number of distinct ciphertext differences, invariant under common mask subtraction. P0=product_t(1-d_t/83)."),
                universal_independence_counterexample=dict(rule="For m27 or30, K_t=U+m*t mod83 and c_t=(p_t+K_t) mod83; U uniform83 independent of plaintext. Delta_c=m+Delta_p is between1 and2m-1<83.",
                                                          plaintext_pair_checks=tests,uniform_mask_marginals=True,no_adjacent_repeats_for_every_text=True),
                no_family_exclusion="Plaintext independence alone gives neither uniform innovations nor independent repeat events. A fixed keystream has no probability without a key/stream or plaintext ensemble.")


def main():
    assert load("CONTROLS.json")["status"]=="PASS"
    assert not (OUT/"AFFINE.json").exists(),"Preserve completed receipt"
    control=synthetic();save("AFFINE_CONTROLS.json",control)
    msgs=messages()
    save("REPEAT_REUSE.json",repeat_reuse(msgs))
    community,checks=packet_from_community(msgs)
    diag=packet_from_diag(msgs);trim=packet_from_diag(msgs,5)
    results={}
    for name,packet in (("community_tail_phrases",community),("published_diag",diag),("published_diag_trim5",trim)):
        direct=direct_certificates(packet)
        # Compact searches on the named community phrases. A direct certificate
        # already proves the other packets impossible under their full premises.
        word=word_certificates(packet,4) if name=="community_tail_phrases" else None
        results[name]=dict(maps=packet,direct_certificates=direct,word_search=word)
    save("AFFINE.json",dict(source_sha256=sha(Path(__file__).read_bytes()),community_occurrence_checks=checks,packets=results,
                            exact_F2_nine_patterns_not_identified_in_published_report=True,
                            exact_F2_46_leave_two_and_trimmed_runs_not_reproduced=True,
                            unknown_key_recovery_runs=0,original_key_gate_unchanged=True))
    print(json.dumps({name:dict(maps=len(r["maps"]),direct_certificates=len(r["direct_certificates"]),word_search=r["word_search"]) for name,r in results.items()}))


if __name__=="__main__":
    main()
