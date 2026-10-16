"""Apply116 only to the eight retained small-alphabet rank-four systems."""
import ast
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results/small_affine_rank4_completion_20261016"
HIST=ROOT/"results/tier1_small_letter_affine_deck_cribs_20261012"
ALPHABETS={"EN27":"ABCDEFGHIJKLMNOPQRSTUVWXYZ ","FI30":"ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ",
           "EN31":"ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?","FI34":"ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?"}
NAMES=("east1","west1","east2","west2","east3","west3","east4","west4","east5")


def digest(data): return hashlib.sha256(data).hexdigest()


def pin(path):
    b=path.read_bytes()
    return {"path":path.relative_to(ROOT).as_posix(),"bytes":len(b),"sha256":digest(b)}


def write(path,value):
    if path.exists(): raise FileExistsError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def main():
    assert datetime.now(timezone.utc)<datetime(2026,10,16,20,20,tzinfo=timezone.utc)
    control=json.loads((OUT/"CONTROL.json").read_text(encoding="utf-8"))
    assert control["status"]=="PASS"
    library=ROOT/"scripts/complete_small_affine_rank4.py"
    source=library.read_bytes()
    assert len(source)==9678 and digest(source)=="17fbdac9942095467f5a817cbea93153dd0f35a758572d2a75734ab9bf15a525"
    assert pin(library)==control["source"]
    allowed={"inv","roots","linear_system","lift_roots","crib_rows","complete","encode","decode"}
    tree=ast.parse(source)
    definitions=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in allowed]
    assert {node.name for node in definitions}==allowed
    env={"P":83}
    exec(compile(ast.Module(body=definitions,type_ignores=[]),str(library),"exec"),env)
    snapshot=OUT/"generated/EXECUTED_SOURCE_actual.py"
    if snapshot.exists(): raise FileExistsError(snapshot)
    snapshot.write_bytes(Path(__file__).read_bytes())
    raw=(HIST/"generated/KEY_TRIAL_ROWS.json.gz").read_bytes()
    assert len(raw)==35772 and digest(raw)=="37d95e2807c3f6dcf6f721f38b6112ed5bbed18a855a8777eb63ca0f895fa5a8"
    decoded=gzip.decompress(raw)
    assert len(decoded)==429915 and digest(decoded)=="c08dc3402a689975d162486d5e017092921e4cea57e39d36a874ddc721789d03"
    rows=json.loads(decoded)
    selected=[row for row in rows if row.get("hypothesis_id") in ("SPC055","SPC056")]
    assert len(selected)==8
    assert {row["id"] for row in selected}=={f"{s}/{a}" for s in ("SPC055","SPC056") for a in ALPHABETS}
    assert all(row["status"]=="UNKNOWN_RANK_DEFICIENT" and row["rank"]==4 and
               row["text"]=="TONTTU" and row["length"]==6 for row in selected)
    write(OUT/"ACTUAL_STARTED.json",{"utc":datetime.now(timezone.utc).isoformat(),
          "controls_passed":True,"source":pin(Path(__file__)),"exact_selected_ids":[r["id"] for r in selected],
          "historical_artifact":pin(HIST/"generated/KEY_TRIAL_ROWS.json.gz")})
    unique={}
    for row in selected:
        key=tuple(map(tuple,row["linear_rows"]))
        if key not in unique:
            linear=env["linear_system"](row["linear_rows"])
            assert linear["rank"]==4 and not linear["inconsistent"]
            assert linear["rref"]==row["reduced_system"]
            result=env["lift_roots"](linear["base"],linear["direction"])
            result["f_roots"]=sorted(env["roots"](result["f"]))
            result["g_roots"]=sorted(env["roots"](result["g"]))
            brute=[]
            for t in range(83):
                r,v,q,w,z=[(a+t*b)%83 for a,b in zip(linear["base"],linear["direction"])]
                if w==r*q%83 and z==v*q%83: brute.append(t)
            assert brute==result["t"]
            unique[key]={"system_id":f"U{len(unique)+1:02d}","group":row["group"],
                         "linear_rows":row["linear_rows"],"linear":linear,"completion":result}
    assert len(unique)==2
    # No canonical access unless one algebraic root survives.
    messages=None
    if any(value["completion"]["t"] for value in unique.values()):
        b=(ROOT/"data/derived/messages.json").read_bytes()
        assert len(b)==834847 and digest(b)=="b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
        messages=json.loads(b)["messages"]
    summaries,readings=[],[]
    for row in selected:
        system=unique[tuple(map(tuple,row["linear_rows"]))]
        entry={"old_id":row["id"],"group":row["group"],"inventory":row["inventory_id"],
               "physical_system":system["system_id"],"common_root_count":len(system["completion"]["t"]),
               "admissible_keys":[],"rejections":[]}
        if not system["completion"]["t"]:
            entry["status"]="NO_NONLINEAR_LIFT"
        else:
            alphabet=ALPHABETS[row["inventory_id"]]
            members=("east1","west1","east2") if row["group"]=="G24" else ("east4","west4","east5")
            original=messages[members[0]]["values"][1:]
            ids=[alphabet.index(ch) for ch in row["text"]]
            assert env["crib_rows"](ids,original[:6])==row["linear_rows"]
            for lifted in system["completion"]["lifted_candidates"]:
                key,reason=env["complete"](lifted,original[:2],ids[:2],len(alphabet))
                if key is None:
                    entry["rejections"].append({"lifted":lifted,"reason":reason})
                    continue
                assert all(env["encode"](ids,key,physical=True)==messages[name]["values"][1:7] for name in members)
                entry["admissible_keys"].append(key)
                for name in NAMES:
                    ct=messages[name]["values"][1:]
                    text,invalid=env["decode"](ct,key,alphabet)
                    replay=env["encode"]([alphabet.index(ch) for ch in text],key,physical=True)
                    assert replay==ct[:len(text)]
                    readings.append({"id":row["id"],"key":key,"message":name,"text":text,
                                     "invalid_c_index":None if invalid is None else invalid+1,
                                     "ordinary_prefix_reencryption":True})
            entry["status"]="KEY_CANDIDATES" if entry["admissible_keys"] else "NO_ADMISSIBLE_KEY"
        summaries.append(entry)
    write(OUT/"generated/SYSTEMS.json",list(unique.values()))
    write(OUT/"generated/READINGS.json",readings)
    write(OUT/"RESULT.json",{"status":"NOTHING for all8 old rank4 cases" if not readings else "READING_REQUIRED",
          "old_unknown_semantic_cases":8,"physical_systems":2,
          "nonlinear_common_roots":sum(len(x["completion"]["t"]) for x in unique.values()),
          "summaries":summaries,"canonical_message_access":messages is not None,
          "new_full_crib_packet_access":False,"new_actual_batches":1,
          "reading_items":len(readings),"no_fitted_or_blind_gate_credit":True,
          "scope":"Only old SPC055/056 small-alphabet cases; historical rank5 protocol/result unchanged"})
    write(OUT/"MANIFEST.json",{"sources":[pin(library),pin(Path(__file__))],
          "generated":[pin(OUT/p) for p in ("generated/EXECUTED_SOURCE_controls.py","generated/PUBLIC_CONTROLS.json",
                         "generated/EXECUTED_SOURCE_actual.py","generated/SYSTEMS.json","generated/READINGS.json")],
          "commands":["python -X utf8 scripts/complete_small_affine_rank4.py controls",
                      "python -X utf8 scripts/apply_small_affine_rank4.py"],
          "dependencies":"Python standard library only; fresh output location to preserve original artifacts",
          "seed":116061,"executed_only_old_unknowns":True})
    print((OUT/"RESULT.json").read_text(encoding="utf-8"))


if __name__=="__main__": main()
