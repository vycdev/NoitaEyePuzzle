"""Freeze one language-based tie-break using only supplied puzzle clues."""
from t38_1480_build import compile_copy, replace
from t38_1480_opened import DEV, NULLS, OPENED, publish
from t38_1480_run import CAP, OLD, OUT, ROOT, checkpoint, load, path, pin


def with_hidden_rank(source):
    source = replace(source, " FrontierTrace observer;", """ FrontierTrace observer;
 bool rank_hidden=false;""")
    source = replace(source, " struct BeamState{", """ #include "t38_1480_hidden.h"
 struct BeamState{""")
    source = replace(source, "bool truth=false;int subtree=-1;",
                     "bool truth=false;int16_t blank_rank=0;int subtree=-1;")
    for side in ("x", "y"):
        source = replace(source, f"{side}->priority,{side}->decided,{side}->depth,",
                         f"{side}->priority,{side}->decided,{side}->blank_rank,{side}->depth,")
    source = replace(source, "   event.serial=st->serial;event.decided",
                     """   if(rank_hidden&&!p.decided)st->blank_rank=blank_priority();
   event.serial=st->serial;event.decided""")
    source = replace(source, "  trail.clear();if(use_dfs)", """   if(rank_hidden)prepare_boundary_scores();
   trail.clear();if(use_dfs)""")
    return replace(source, '}else if(arg=="--decision-trace")',
                   '}else if(arg=="--rank-hidden")s.rank_hidden=true;else if(arg=="--decision-trace")')


def build_fix():
    assert load(OUT / "TRACE_DIAGNOSIS.json")["common"]
    source = path(load(OUT / "PINS.json")["frontier_source"])
    expected = with_hidden_rank(source.read_text())
    receipt = OUT / "FIX_BUILD.json"
    message = dict(header=pin(ROOT / "scripts/t38_1480_hidden.h"),
                   driver=pin(ROOT / "scripts/t38_1480_fix.py"))
    if receipt.exists():
        built = load(receipt)
        assert path(built["source"]).read_text() == expected
        assert all(built[key] == value for key, value in message.items())
        path(built["binary"])
        return built
    built = compile_copy("hidden_rank", expected)
    return checkpoint("FIX_BUILD", **built, **message)


def freeze():
    stage = OUT / "STAGE1.json"
    assert load(stage)["status"] == "COMMON"
    diagnostic = load(OUT / "TRACE_DIAGNOSIS.json")
    assert len(diagnostic["shared"]) >= 3
    checkpoint("FIX_FREEZE_START", shared=diagnostic["shared"])
    before = load(OLD / "PINS.json")
    for field in ("root_export", "root_source", "freeze"):
        path(before[field])
    build = build_fix()
    scripts = sorted((ROOT / "scripts").glob("t38_1480_*"))
    checkpoint("FIX_FREEZE", status="FROZEN",
               stage1=pin(stage), diagnostic=pin(OUT / "TRACE_DIAGNOSIS.json"),
               fixed_source=build["source"], binary=build["binary"], build=build["child"],
               implementation=[pin(file) for file in scripts],
               description="Break ties on unscored frontier states by the mean log probability of the first hidden letter across messages. At the last known trajectory state, union the possible positions of the first hidden card through the inverse of the last known move, keep reader sites, and average their frozen five-gram probabilities. Empty support sorts last. The score uses existing propagated domains and is quantized at 512 units per nat.",
               flags=["--rank-hidden"],
               no_answers_in_solver=True, no_archived_seeds=True,
               selector=before["freeze"], selector_root=before["root_export"],
               same_intake=pin(OLD / "OPENED_INTAKE.json"),
               frontier_cap=CAP, root_proof_seconds=90, proof_cap=600, max_proofs=3,
               max_workers=2, watchdog_bytes=4 << 30, launch_disk_floor_bytes=6 << 30,
               config=dict(law="L1249", cards=29, readers="supplied floor", crib="3/8", known=385),
               opened=OPENED, development=DEV, nulls=NULLS, exhaustive_toys=24,
               minimum_correct=1007, exact_messages=9, required_per_set=3,
               required_silent_nulls=2, regression_case="1474 en1 at 7/16, exact",
               queue_rule="The first-hidden rank precedes the depth and serial tiebreaks only within the group of states that have read zero hidden letters.")
    receipts = sorted(OUT.glob("*.json")) + [OUT / "REPRODUCE.md"]
    revision = publish([*scripts, *receipts], "Freeze TRACE38 first-hidden-letter ordering")
    checkpoint("FIX_PUBLISHED", revision=revision, freeze=pin(OUT / "FIX_FREEZE.json"))


if __name__ == "__main__":
    from t38_1480_run import setup
    setup()
    freeze()
