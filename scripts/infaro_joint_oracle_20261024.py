"""Exhaustive public tiny branch/suffix oracle for the new CP encoding."""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import sys
import time

import infaro_sat_staged_20261024 as cp
import infaro_joint_test_20261024 as old


def run(tag):
    actions=[old.action(old.faro(5),q) for q in range(5)]
    possible=set()
    physical=0
    for cuts in itertools.product(range(5),repeat=4):
        bank=set(cuts)
        if len(bank)>2 or len({actions[q][0] for q in bank})!=len(bank):
            continue
        a,b,c,d=cuts
        for deck in itertools.permutations(range(5)):
            first=old.comp(deck,actions[a])
            left=old.comp(first,actions[b])
            right=old.comp(first,actions[c])
            possible.add(((first[0],left[0],old.comp(left,actions[d])[0]),
                          (first[0],right[0],old.comp(right,actions[d])[0])))
            physical+=1
    spans=[("toy_joint","left",2,"right",2,2)]
    rows=[]
    path=cp.OUT/(tag+"_ROWS.jsonl")
    assert not path.exists()
    with path.open("w",encoding="utf-8",newline="\n") as f:
        for tail in itertools.product(range(5),repeat=4):
            packet=((0,tail[0],tail[1]),(0,tail[2],tail[3]))
            vals={"left":list(packet[0]),"right":list(packet[1])}
            built=cp.build(vals,spans,n=5,capacity=2)
            row,solver=cp.solve(built,2,tag+"_toy",workers=1)
            assert row["verdict"] in ("SAT","UNSAT")
            assert (row["verdict"]=="SAT")== (packet in possible),packet
            if row["verdict"]=="SAT":
                cp.replay_public(vals,built,solver,n=5)
            item={"tail":tail,"verdict":row["verdict"],"solve_wall_seconds":row["solve_wall_seconds"]}
            rows.append(item)
            f.write(json.dumps(item,separators=(',',':'))+"\n")
            f.flush()
    count=sum(r["verdict"]=="SAT" for r in rows)
    assert len(rows)==625 and count==172 and physical==12360
    cp.put(tag+".json",{"status":"PASS","packets":625,"possible":count,
        "impossible":625-count,"physical_cases":physical,
        "geometry":"three events per branch, common first event/reset, free entries, common final action",
        "initial_first_action_gauge_and_sorted_bank":True,
        "every_positive_literal_replayed":True,"per_call_solver_seconds":2,
        "rows":{"path":path.relative_to(cp.ROOT).as_posix(),**cp.digest(path)},
        "no_original_key_gate_credit":True})


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag",default="JOINT_TINY_ORACLE")
    ap.add_argument("--child",action="store_true")
    args=ap.parse_args()
    cp.guard(5)
    if not args.child:
        started,t=cp.utc(),time.monotonic()
        command=[sys.executable,str(Path(__file__).resolve()),*sys.argv[1:],"--child"]
        cp.put(args.tag+"_START.json",{"utc":started,"source":cp.digest(__file__),
            "cp_source":cp.digest(cp.__file__),"outer_seconds":180,"command":command})
        try:
            code=subprocess.run(command,cwd=cp.ROOT,timeout=180,check=False).returncode
        except subprocess.TimeoutExpired:
            code=124
        cp.put(args.tag+"_END.json",{"start":started,"end":cp.utc(),"exit_code":code,
            "wall_seconds":time.monotonic()-t})
        raise SystemExit(code)
    run(args.tag)


if __name__=="__main__":
    main()
