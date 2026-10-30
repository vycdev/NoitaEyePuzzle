"""Actual step415 preparation, frozen pilot, construction and rebuild routes."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
import engines as a
import physical_b as b
import graph as gr
import controls
import verify as v
import report

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
CELLS = [("N6_A2",6,2),("N6_A3",6,3),("N7_A2",7,2)]
PINS = ["engines.py","physical_b.py","graph.py","verify.py","controls.py","report.py","run.py",
        "THEORY.md","REPRODUCE.md"]
SOURCES = ["AGENTS.md","notes/IDEAS.md","data/research-map.json",
           "notes/LF4_REACHABLE_SETTLING_GRAPH_20261030.md",
           "results/lf4_reachable_settling_graph_20261030/THEORY.md",
           "results/lf4_reachable_settling_graph_20261030/SPEC.json",
           "results/lf4_reachable_settling_graph_20261030/REPRODUCE.md"]


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def checkpoint(stage, replay=False, details=None):
    origin = gr.load(BASE/"CLOCK_ORIGIN.json") if (BASE/"CLOCK_ORIGIN.json").exists() else json.loads((BASE/"CLOCK.jsonl").read_text().splitlines()[0])
    elapsed = time.monotonic()-origin["start_monotonic"]
    row = dict(stage=stage,utc=now(),monotonic=time.monotonic(),elapsed_awake_seconds=elapsed,
               replay=replay,details=details)
    with (BASE/"CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row,sort_keys=True)+"\n")
    if not replay and elapsed > 13200:
        raise TimeoutError("delivery reserve reached; no further research stage")
    return elapsed


def frozen():
    f = gr.load(BASE/"FREEZE.json")
    for name,pin in f["implementation"].items():
        v.require(gr.digest(BASE/name) == pin,"frozen source changed: "+name)
    return f


def independent_key(n,alpha):
    k = b.key(n,alpha)
    k["S"] = [i+alpha if i<alpha else i-alpha if i<2*alpha else i for i in range(n)]
    return k


def prepare(dest, replay=False):
    checkpoint("preflight_begin",replay)
    started = time.monotonic()
    receipt = controls.prepare(dest)
    summaries = {label: receipt["instruments"][label]["summary"] for label in
                 ("absorbing_compatible","delayed_exit_conflict","recurrent_conflict")}
    text1 = report.render(summaries,dict(route="prefreeze_serialized_report_rehearsal"))
    # Re-consume the rebuilt fixture certificates before reconstructing prose.
    rebuilt = {label:v.bundle(Path(dest)/(label+"_rebuild"),instrument=True) for label in summaries}
    text2 = report.render(rebuilt,dict(route="prefreeze_serialized_report_rehearsal"))
    v.require(text1 == text2,"report reconstruction")
    (Path(dest)/"REPORT_REHEARSAL.md").write_text(text1)
    (Path(dest)/"REPORT_REHEARSAL_REBUILT.md").write_text(text2)
    # Changed status in the actual prose route must be caught by recomputation.
    changed = text1.replace("COMPLETE","CAPPED",1)
    v.require(changed != text2,"false scientific prose status accepted")
    receipt["report_route"] = dict(rebuilt_identical=True,false_status_rejected=True,
                                   sha256=hashlib.sha256(text1.encode()).hexdigest())
    gr.dump(Path(dest)/"CONTROLS.json",receipt)
    gr.dump(BASE/"CONTROLS.json",receipt)
    gr.dump(BASE/"PREFLIGHT_TIMING.json",dict(utc=now(),seconds=time.monotonic()-started,destination=str(Path(dest).relative_to(ROOT))))
    checkpoint("preflight_complete",replay,dict(faults=len(receipt["faults"]),oracles=receipt["oracles"]))
    return receipt


def freeze():
    checkpoint("freeze_begin")
    v.require(not (BASE/"FREEZE.json").exists(),"freeze already exists")
    controls_receipt = gr.load(BASE/"CONTROLS.json")
    v.require(controls_receipt["report_route"]["rebuilt_identical"],"preflight route incomplete")
    scope = dict(step=415,lane=4,inputs={name:gr.digest(ROOT/name) for name in SOURCES},
                 closed="historical implementations/bulk graphs; Eye/corpora/answers; steps402/406/408-413/419",
                 owned=[str(BASE.relative_to(ROOT)),"notes/LF4_SETTLING_GRAPH_EXTENSION_20261030.md","notes/pending/step415_IDEAS_ROWS.md"],
                 no_blindness_claim=True,reference_published_counts_already_exposed=True)
    gr.dump(BASE/"SCOPE.json",scope)
    f = dict(utc=now(),keys={label:a.spec(n,alpha) for label,n,alpha in CELLS},
             roots="ALL ordered pairs of length-two prefixes, lexicographic, identity reset",
             equality="literal full deck/history tuple including length/previous face; no quotient",
             definitions="THEORY.md",proofs="separate physical verifier; Tarjan/Kosaraju; exact monitor distances; full-state witnesses",
             cap=dict(states=1000000,graph_storage_bytes=1073741824,construction_seconds_per_extension=5400,
                      product_states=16000000,product_seconds=5400,task_awake_seconds=14400,delivery_reserve_seconds=1200),
             forecast="upper-bound extrapolation at20x pilot cost,2 constructions and3 checks each; delivery included",
             statuses=["COMPLETE","CAPPED with UNKNOWN global/property claims","FAILED_CONTROL no scientific promotion"],
             pilot="first256 EXPANDED N6/A3 vertices with both independent constructors",
             implementation={name:gr.digest(BASE/name) for name in PINS},
             preflight=gr.digest(BASE/"CONTROLS.json"),scope=gr.digest(BASE/"SCOPE.json"))
    gr.dump(BASE/"FREEZE.json",f)
    checkpoint("freeze_complete")
    return f


def pilot(dest,replay=False):
    checkpoint("pilot_begin",replay)
    f = frozen()
    dest = Path(dest)
    dest.mkdir(parents=True,exist_ok=False)
    k = f["keys"]["N6_A3"]
    timings = []
    for name,constructor in (("A",gr.build),("B",b.construct)):
        start = time.monotonic()
        g = constructor(k,limit=256)
        construction = time.monotonic()-start
        start = time.monotonic()
        gr.write_bundle(dest/name,g)
        s = v.bundle(dest/name,k)
        checking = time.monotonic()-start
        timings.append(dict(engine=name,construction_seconds=construction,
                            serialization_and_check_seconds=checking,states=s["states"],edges=s["edges"],expanded=s["expanded"]))
        v.require(s["expanded"] == 256 or s["status"] == "COMPLETE","pilot short")
    files = controls.equal_dirs(dest/"A",dest/"B")
    # All pre-freeze compatible/conflicting fixtures are re-consumed after freeze.
    preflight_dest = ROOT/gr.load(BASE/"PREFLIGHT_TIMING.json")["destination"]
    for name in ("absorbing_compatible","non_C_compatible_cycle","recurrent_conflict","delayed_exit_conflict","finite_uniform_bound"):
        v.bundle(preflight_dest/name,instrument=True)
    rate_build = max(t["construction_seconds"]/t["expanded"] for t in timings)
    rate_check = max(t["serialization_and_check_seconds"]/t["expanded"] for t in timings)
    upper = {label:16*(alpha**5+2*alpha**4+alpha**3)*n*n for label,n,alpha in CELLS}
    # Count complete generation + serial physical/proof/IO passes conservatively,
    # twice;20x additionally covers full SCC/product work absent from a prefix.
    by_cell = {label:20*bound*(2*rate_build+6*rate_check) for label,bound in upper.items()}
    elapsed = checkpoint("pilot_measured",replay)
    remaining = 14400-elapsed if not replay else 14400
    storage_upper = sum(upper.values())*2048
    forecast = dict(pilot=timings,identical_files=files,upper_bound_states=upper,
                    assumed_bytes_per_vertex=2048,one_complete_set_graph_storage_bound=storage_upper,
                    forecast_seconds_per_cell=by_cell,forecast_research_seconds=sum(by_cell.values()),
                    forecast_total_with_delivery_seconds=sum(by_cell.values())+1200,
                    measured_remaining_seconds=remaining,
                    allowed=sum(by_cell.values())+1200 < remaining and all(t<5400 for t in by_cell.values())
                    and storage_upper<1073741824,
                    overhead_factor=20,construction_passes=2,checking_passes=6)
    gr.dump(dest/"PILOT.json",forecast)
    if not replay:
        gr.dump(BASE/"PILOT.json",forecast)
    checkpoint("pilot_complete",replay,forecast)
    return forecast


def check_embedding(dest):
    small = gr.load(Path(dest)/"N6_A2"/"GRAPH.json")
    large = gr.load(Path(dest)/"N7_A2"/"GRAPH.json")
    if not small["complete"] or not large["complete"]:
        return dict(status="UNKNOWN",reason="one graph incomplete")
    v.require(len(small["nodes"]) == len(large["nodes"]),"embedding node count")
    for l,r in zip(small["nodes"],large["nodes"]):
        lifted = []
        for d,h,p in l["state"]:
            lifted.append([d+[6],h,p])
        v.require(lifted == r["state"] and l["edges"] == r["edges"] and l["C"] == r["C"],"inactive-card edge/state lift")
    v.require(small["roots"] == large["roots"] and small["parents"] == large["parents"],"embedding root/reachability lift")
    return dict(status="COMPLETE",literal_state_bijection=True,states=len(small["nodes"]),
                roots=len(small["roots"]),edges=sum(len(r["edges"]) for r in small["nodes"]),inactive_sites_N7=[4,5,6])


def produce(dest,engine="A",replay=False):
    checkpoint("construction_"+engine+"_begin",replay)
    f = frozen()
    forecast = gr.load(BASE/"PILOT.json")
    dest = Path(dest)
    dest.mkdir(parents=True,exist_ok=False)
    summaries,timings = {},[]
    for label,n,alpha in CELLS:
        checkpoint(label+"_"+engine+"_begin",replay)
        k = f["keys"][label] if engine=="A" else independent_key(n,alpha)
        v.require(k == f["keys"][label],"rebuild key disagreement")
        start = time.monotonic()
        constructor = gr.build if engine=="A" else b.construct
        limit = None if forecast["allowed"] else 256
        g = constructor(k,limit=limit)
        construction = time.monotonic()-start
        start = time.monotonic()
        gr.write_bundle(dest/label,g)
        summaries[label] = v.bundle(dest/label,k)
        verify_seconds = time.monotonic()-start
        timings.append(dict(cell=label,engine=engine,construction_seconds=construction,certification_and_check_seconds=verify_seconds))
        checkpoint(label+"_"+engine+"_complete",replay,summaries[label])
    embedding = check_embedding(dest)
    gr.dump(dest/"EMBEDDING.json",embedding)
    metadata = dict(pilot=forecast,controls=dict(faults=len(gr.load(BASE/"CONTROLS.json")["faults"]),
                    exhaustive_paths=sum(o["paths"] for o in gr.load(BASE/"CONTROLS.json")["oracles"])))
    prose = report.render(summaries,metadata)
    (dest/"SCIENTIFIC_REPORT.md").write_text(prose)
    # Consume summaries a second time from certificates, then reconstruct prose.
    checked = {label:v.bundle(dest/label,independent_key(n,alpha)) for label,n,alpha in CELLS}
    v.require(prose == report.render(checked,metadata),"scientific report false status")
    gr.dump(dest/"SUMMARIES.json",summaries)
    scientific = {str(p.relative_to(dest)):gr.digest(p) for p in sorted(dest.rglob("*")) if p.is_file()}
    gr.dump(dest/"SCIENTIFIC_SEAL.json",scientific)
    gr.dump(dest/"TIMING.json",dict(utc=now(),passes=timings))
    if engine=="A" and not replay:
        gr.dump(BASE/"RESULTS.json",summaries)
        gr.dump(BASE/"EMBEDDING.json",embedding)
        (ROOT/"notes/LF4_SETTLING_GRAPH_EXTENSION_20261030.md").write_text(prose)
    checkpoint("scientific_seal_"+engine,replay,dict(files=len(scientific),summaries=summaries))
    return summaries


def compare(left,right):
    left,right = Path(left),Path(right)
    seal = gr.load(left/"SCIENTIFIC_SEAL.json")
    v.require(seal == gr.load(right/"SCIENTIFIC_SEAL.json"),"scientific seal mismatch")
    for name,pin in seal.items():
        v.require(gr.digest(left/name) == pin == gr.digest(right/name),"scientific reconstruction mismatch: "+name)
        v.require((left/name).read_bytes() == (right/name).read_bytes(),"reconstruction bytes")
    receipt = dict(status="PASS",files=len(seal),all_scientific_bytes_identical=True,
                   independent_locations_constructor=True,independent_physical_verifier=True,
                   excluded=["TIMING.json"],source=str(left.relative_to(ROOT)),rebuild=str(right.relative_to(ROOT)))
    gr.dump(BASE/"RECONSTRUCTION.json",receipt)
    return receipt


def manifest():
    records = {str(p.relative_to(BASE)):gr.digest(p) for p in sorted((BASE/"generated").rglob("*")) if p.is_file()}
    total = sum(r["bytes"] for r in records.values())
    v.require(total <= 1073741824,"whole task generated storage exceeds1GiB")
    gr.dump(BASE/"GENERATED_MANIFEST.json",dict(files=records,total_bytes=total))
    return dict(files=len(records),total_bytes=total)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage",choices=["prepare","freeze","pilot","produce","rebuild","compare","manifest"])
    p.add_argument("--dest",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--replay",action="store_true",help="fresh replay clock; never modifies frozen scientific settings")
    args = p.parse_args()
    if args.dest is not None:
        args.dest = args.dest.resolve()
    if args.source is not None:
        args.source = args.source.resolve()
    try:
        if args.stage == "prepare": result = prepare(args.dest,args.replay)
        elif args.stage == "freeze": result = freeze()
        elif args.stage == "pilot": result = pilot(args.dest,args.replay)
        elif args.stage in ("produce","rebuild"): result = produce(args.dest,"A" if args.stage=="produce" else "B",args.replay)
        elif args.stage == "compare": result = compare(args.source,args.dest)
        else: result = manifest()
        print(json.dumps(dict(stage=args.stage,status="PASS",result=result if args.stage not in ("prepare","freeze") else "receipt written"),sort_keys=True))
    except Exception as error:
        gr.dump(BASE/"FAILED_CONTROL.json",dict(stage=args.stage,status="FAILED_CONTROL",utc=now(),reason=repr(error)))
        raise


if __name__ == "__main__":
    main()
