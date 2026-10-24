"""Full83 positive/negative arithmetic controls; artificial known words only."""
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

import infaro_sat_staged_20261024 as cp
import infaro_joint_test_20261024 as old


def run(tag, seconds):
    public, words, _, _ = cp.public_data(2026102451)
    spans = cp.spans_for("all")
    vals = cp.truncate(public, spans)
    built = cp.build(vals, spans, words=words)
    good, solver = cp.solve(built, seconds, tag+"_POSITIVE")
    assert good["verdict"] == "SAT"
    good.update(cp.replay_public(vals, built, solver))
    good.update(public_words_supplied=True, public_deck_or_hints_supplied=False)
    cp.put(tag+"_POSITIVE.json",good)
    # c25 is after the 24-output common prefix and before D's c29 anchor.
    # Avoid every passage map and an accidental first-fork merger/double.
    damaged = {k:list(v) for k,v in vals.items()}
    name, index = "west1", 24
    original = damaged[name][index]
    banned = {original, damaged[name][index-1], damaged[name][index+1], damaged["east2"][index]}
    changed = next(x for x in damaged[name][:index-1] if x not in banned)
    damaged[name][index] = changed
    assert not old.structural_conflicts(damaged, spans)
    # Independent root coordinates from literal permutation products, after
    # absorbing the common first action. No unknown deck is fitted.
    h = old.faro(83)
    seen = {}
    conflict = None
    for message, seq in damaged.items():
        perm = tuple(range(83))
        for t,label in enumerate(seq):
            if t:
                perm = old.comp(perm,old.action(h,words[message][t]))
            position = perm[0]
            record = {"message":message,"c_index":t+1,"label":label,
                      "normalized_root_position":position}
            if label in seen and seen[label]["normalized_root_position"] != position:
                conflict = [seen[label],record]
                break
            seen[label] = record
        if conflict:
            break
    assert conflict and conflict[0]["label"] == conflict[1]["label"]
    negatives=[]
    for table in [False,True]:
        suffix = "TABLE" if table else "PIECEWISE"
        built = cp.build(damaged,spans,words=words,explicit_table=table,
                         ordered_bank=not table)
        bad,_ = cp.solve(built,seconds,tag+"_NEGATIVE_"+suffix,workers=1)
        assert bad["verdict"] == "UNSAT"
        bad.update(structural_precheck_conflicts=0, public_words_supplied=True,
                   arithmetic_encoding=suffix)
        cp.put(tag+"_NEGATIVE_"+suffix+".json",bad)
        negatives.append({"encoding":suffix,"verdict":bad["verdict"]})
    cp.put(tag+".json",{"status":"PASS","public_seed":2026102451,
        "geometry_events":420,"positive":good["verdict"],"negatives":negatives,
        "change":{"message":name,"c_index":index+1,"from":original,"to":changed},
        "independent_public_coordinate_certificate":conflict,
        "certificate_explanation":"One label requires two different positions in the same normalized initial deck. Literal public action words determine both products independently of CP.",
        "structural_precheck_conflicts":0,"no_original_key_gate_credit":True})


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag",default="ARITHMETIC_CONTROLS")
    ap.add_argument("--seconds",type=float,default=30)
    ap.add_argument("--outer",type=float,default=180)
    ap.add_argument("--child",action="store_true")
    args=ap.parse_args()
    cp.guard(5)
    if not args.child:
        t,started=time.monotonic(),cp.utc()
        command=[sys.executable,str(Path(__file__).resolve()),*sys.argv[1:],"--child"]
        cp.put(args.tag+"_START.json",{"utc":started,"source":cp.digest(__file__),
            "cp_source":cp.digest(cp.__file__),"command":command,
            "solver_seconds_each":args.seconds,"outer_seconds":args.outer})
        try:
            code=subprocess.run(command,cwd=cp.ROOT,timeout=args.outer,check=False).returncode
        except subprocess.TimeoutExpired:
            code=124
        cp.put(args.tag+"_END.json",{"start":started,"end":cp.utc(),
            "exit_code":code,"wall_seconds":time.monotonic()-t})
        raise SystemExit(code)
    run(args.tag,args.seconds)


if __name__=="__main__":
    main()
