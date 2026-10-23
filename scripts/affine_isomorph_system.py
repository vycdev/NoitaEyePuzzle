"""Audit a declared nine-map reconstruction of the unpublished F2 packet.

It is the three pairings of community set2 and six pairings of set2m, exactly
the four messages named by F2. The report does not identify its nine spans, so
this reconstruction is explicit and cannot authenticate F2's original input.
Only structural slopes are enumerated; no coordinate solution or key is read.
"""
from collections import Counter
from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import time

from affine_isomorph_slopes import add_row, coordinate_rows, equation_rows
from solitaire83_and_affine_audit import OUT, save, sha, check_time


def search(packet, deadline, node_cap=1_000_000):
    letters=sorted({x for p in packet for pair in p["map"] for x in pair});li={v:i for i,v in enumerate(letters)}
    ncols=len(letters)+len(packet);nodes=0;survivors=0;capped=False
    per_depth=Counter();collisions=Counter()
    def rec(depth,basis):
        nonlocal nodes,survivors,capped
        if capped:return
        if depth==len(packet):survivors+=1;return
        pairs=packet[depth]["map"]
        for slope in range(1,83):
            if nodes>=node_cap or time.monotonic()>=deadline:
                capped=True;return
            nodes+=1;per_depth[depth]+=1
            newer=basis.copy()
            for row in equation_rows(pairs,slope,li,len(letters)+depth):add_row(newer,row)
            rows=coordinate_rows(newer,len(letters),ncols)
            if len(set(rows))!=len(rows):collisions[depth]+=1;continue
            rec(depth+1,newer)
    rec(0,{})
    return dict(nodes=nodes,slopes_tested_by_depth=dict(per_depth),forced_merge_prunes_by_depth=dict(collisions),
                leaves_without_forced_merge=survivors,capped=capped,
                verdict="NO INJECTIVE SOLUTION" if not capped and survivors==0 else "UNKNOWN",
                note="A leaf without a forced merge is not a certified injective assignment. No coordinates were generated.")


def trim(p,n):
    # Original occurrence transcripts have already been independently checked.
    # Reconstruct pairs in chronological position order, not sorted label order.
    a,b=p["a"],p["b"]
    positioned=[]
    f=dict(p["map"])
    for x,positions in p["positions"].items():
        for i,j in positions:
            if a["start"]+n<=i<a["end"]-n:
                positioned.append((i,int(x),f[int(x)]))
    return dict(name=p["name"]+f"_trim{n}",map=sorted(set((x,y) for _,x,y in positioned)))


def main():
    assert not (OUT/"AFFINE_SYSTEM.json").exists()
    src=json.loads((OUT/"AFFINE.json").read_bytes())
    packet=[p for p in src["packets"]["community_tail_phrases"]["maps"] if p["name"].startswith(("isomorph_set_2_","isomorph_set_2m_"))]
    assert len(packet)==9
    save("AFFINE_SYSTEM_DECLARATION.json",dict(utc=datetime.now(timezone.utc).isoformat(),
        source_sha256=sha(Path(__file__).read_bytes()),maps=[p["name"] for p in packet],
        construction="3 pairwise maps in set2, 6 in set2m; exact chronological spans and label pairs in AFFINE.json",
        unauthenticated_F2_packet=True,total_budget_seconds=240,node_cap_each=1_000_000,
        variations="Full and trim5; full packet also drop each singleton and each pair =46 variations including full.",
        verdict="No coordinate/key/letter-action solution sought. All structural slopes must be pruned to prove impossibility; any cap/survivor UNKNOWN."))
    started=time.monotonic();deadline=started+240;result=[]
    variants=[("full",set(),packet),("trim5",set(),[trim(p,5) for p in packet])]
    variants += [("drop_"+"_".join(map(str,drop)),set(drop),packet) for size in (1,2) for drop in itertools.combinations(range(9),size)]
    for name,drop,source in variants:
        check_time()
        if time.monotonic()>=deadline:break
        chosen=[p for i,p in enumerate(source) if i not in drop]
        r=search(chosen,deadline)
        row=dict(name=name,dropped=sorted(drop),maps=[p["name"] for p in chosen],**r)
        result.append(row)
        print(json.dumps(row),flush=True)
    save("AFFINE_SYSTEM.json",dict(results=result,completed=sum(not r["capped"] for r in result),
                                 executed=len(result),planned=len(variants),elapsed_seconds=time.monotonic()-started,
                                 unknown_key_recovery_runs=0,original_key_gate_unchanged=True,
                                 exact_F2_original_packet_authentication=False))


if __name__=="__main__":main()
