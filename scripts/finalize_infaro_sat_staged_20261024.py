"""Documentation closeout for the authorized run; no solver or key extraction.

Refuses incomplete or non-timeout target results rather than inventing a summary.
For any SAT/UNSAT, the author must revise the narrative to the actual evidence.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/infaro_sat_staged_20261024"
GEN = OUT / "generated"
TAGS = ["EYE_A_CP", "EYE_B_CP", "EYE_C_CP", "EYE_D_CP", "EYE_E_CP",
        "EYE_TRIANGLE_CP", "EYE_ALL_CP", "EYE_GENERAL_TRIANGLE_CP"]
LABELS = ["a: E4/W4 (A)", "b: early W4/E5 (B)", "b: late W4/E5 (C)",
          "b: W1/E2 (D)", "b: E4/E5 (E)", "c: late A/C/E triangle",
          "d: all five passages", "optional: general-H triangle"]


def get(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def digest(p):
    b = p.read_bytes()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def put(name, data):
    p = OUT/name
    text = json.dumps(data, indent=2, sort_keys=True)+"\n"
    if p.exists() and p.read_text(encoding="utf-8") != text:
        raise ValueError("refuse differing closeout receipt: "+name)
    p.write_text(text, encoding="utf-8", newline="\n")


def write(p, text):
    p.write_text(text, encoding="utf-8", newline="\n")


def main():
    now = datetime.now(timezone.utc)
    assert now < datetime(2026,10,24,17,1,50,tzinfo=timezone.utc)
    rows = {tag: get(OUT/(tag+".json")) for tag in TAGS}
    assert all(row["verdict"] == "TIMEOUT" for row in rows.values()), "Revise narrative for decisive results"
    assert all(get(OUT/(tag+"_END.json"))["exit_code"] == 0 for tag in TAGS)
    summary = {"start_utc": "2026-10-24T13:01:50+00:00", "research_complete_utc": now.isoformat(),
        "hard_deadline_utc": "2026-10-24T17:01:50+00:00",
        "conclusion": "All staged in-faro tests and optional general-H triangle TIMEOUT; existence and normalized survivor counts UNKNOWN. No target assignment established or excluded.",
        "target_stages": {tag: {"verdict": row["verdict"], "maps": row["maps"],
            "events": row["encoding"]["events"], "solver_seconds": row["solver_limit_seconds"],
            "solve_wall_seconds": row["solve_wall_seconds"]} for tag,row in rows.items()},
        "Eye_necessary_condition_calls": len(rows), "Eye_plaintext_recovery_calls": 0,
        "full_semantic_target_keys_or_decks_extracted": 0, "original_key_gate": "unchanged",
        "solution_counts": "UNKNOWN, not zero; no exhaustive normalized enumeration",
        "next": "Certified sparse letter-code bound with tiny-field/certificate preflight, only after new owner/orchestrator direction."}
    put("SUMMARY.json", summary)
    packet = get(ROOT/"results/fresh_eyes_20261024/VALUES.json")["messages"]
    comparisons = sum(len(v)-2 for v in packet.values())
    doubles = sum(a == b for v in packet.values() for a,b in zip(v[1:],v[2:]))
    assert (comparisons,doubles) == (1018,0)
    put("PREDICTIONS.json", {"known_no_double_comparisons": comparisons,
        "observed_doubles": doubles, "prediction": "Every in-faro cut conjugate is fixed-point-free, so adjacent post-marker emissions differ.",
        "prior_selection": "Already known all-nine evidence, not fresh or held-out.",
        "new_forced_cuts_or_letter_relations": "None established: no target SAT witness or complement proof.",
        "new_elsewhere_prediction_from_fit": "Unavailable; no completed target fit.",
        "parity": "Prior verified simultaneous extensions still leave parity untestable.",
        "input": digest(ROOT/"results/fresh_eyes_20261024/VALUES.json")})
    put("IMPLEMENTATION_LIMITS.json", {"failures": [
        {"receipt_prefix": "SORTED_CONTROLS_V3", "scope": "Public only, before any Eye call",
         "reason": "Sorted-bank branch did not initialize hh before returning; corrected and exhaustive/full controls repeated.",
         "preserved_source": "generated/encoding_cp_v3_failed.py"},
        {"receipt_prefix": "FIXED_PUBLIC_PREFLIGHT", "scope": "Public only",
         "reason": "Invocation omitted --fixed, accidentally duplicating automatic search. One automatic pair cap completed; the identified child was stopped during the next public scope. The parent's failed END and partial logs are preserved; no fixed-search capability claimed.",
         "preserved_source": "generated/encoding_cp_v5.py"},
        {"receipt_prefix": "PUBLIC_CDCL_A_V1", "scope": "Public only",
         "reason": "9.70m-clause CNF compilation and native solver did not finish within the 180s outer limit. Timer interrupt alone was insufficient; hard parent process cap terminated it. No Eye CDCL run released."}],
        "free_full83_limit": "Automatic 60/120s and cut-first 60s pair/triangle/all controls TIMEOUT; D-specific cut-first 60s also TIMEOUT. Hinted full83 plants and free full-geometry five-slot plants succeed. Semantic validation is stronger than zero, but practical free full83 feasibility capability is not demonstrated.",
        "no_target_fixed_search_release": True, "no_gate_credit": True})
    generated = [{"path": p.relative_to(ROOT).as_posix(), **digest(p)}
                 for p in sorted(GEN.iterdir()) if p.is_file()]
    sources = [{"path": f"scripts/{name}", **digest(ROOT/"scripts"/name)} for name in
        ["infaro_sat_staged_20261024.py", "infaro_cadical_staged_20261024.py",
         "infaro_general_controls_20261024.py", "infaro_arithmetic_controls_20261024.py", "infaro_joint_oracle_20261024.py", "verify_infaro_sat_staged_20261024.py",
         "finalize_infaro_sat_staged_20261024.py"]]
    put("GENERATED_MANIFEST.json", {"files": generated,
        "bytes": sum(x["bytes"] for x in generated), "final_sources": sources,
        "dependencies": "DEPENDENCIES.json hashes the complete ignored installed-file inventory.",
        "regeneration": "Exact commands/seeds/source hashes/limits are in *_START.json and control receipts. Reproducing a historical search requires new owner authorization, a new output directory and a new deadline; absolute guards deliberately refuse later continuation. No capped target restart is authorized here.",
        "read_only_verification": "python scripts/verify_infaro_sat_staged_20261024.py",
        "archival_source_note": "encoding_cp_v4_controls.py is the exact pre-target control source reconstructed from the preserved failed V3 source plus the one initialization fix; its SHA-256 matches SORTED_CONTROLS_V4_START.json."})
    lines = ["| Stage | Result | Solver cap | Actual solver wall time | Normalized assignment count |",
             "| --- | --- | ---: | ---: | --- |"]
    for label,tag in zip(LABELS,TAGS):
        row = rows[tag]
        lines.append(f'| {label} | **[TIMEOUT](../results/infaro_sat_staged_20261024/{tag}.json)** | {row["solver_limit_seconds"]:g}s | {row["solve_wall_seconds"]:.3f}s | Unknown |')
    table = "\n".join(lines)
    report = ROOT/"notes/INFARO_SAT_STAGED_20261024.md"
    text = report.read_text(encoding="utf-8")
    text = text.replace("**Run in progress. No Eye satisfying assignment or contradiction has yet been established.** Each completed stage is saved independently in [the receipts directory](../results/infaro_sat_staged_20261024/SCOPE.json). The original-key gate remains unchanged.",
        "**Every staged in-faro call and the optional general-shuffle triangle timed out. The model remains undecided: existence and normalized survivor counts are UNKNOWN.** No Eye satisfying assignment, contradiction, forced cut or new letter relation was established. [Summary](../results/infaro_sat_staged_20261024/SUMMARY.json). The original-key gate remains unchanged.")
    text = text.replace("**Stage results pending.** No timeout excludes a family or establishes a surviving assignment. A primary UNSAT requires a separate table-based re-solve before being called a confirmed exclusion. A SAT would be only a necessary-condition witness, with bounded complement queries for forced cuts; no complete Eye deck, action history, named plaintext key or decoder is extracted.",
        table+"\n\nAll eight calls return CP-SAT UNKNOWN at their declared limits. Every call has a distinct outer process cap, an absolute UTC guard and immutable start/end/formula/log receipts; all target child processes finish normally. Solver interruption and cleanup overhead is included in the actual times above, reaching about 15.5 seconds for the general model. No limit was extended or target restarted. No primary target UNSAT occurred, so no independent target exclusion proof is available; no target SAT occurred, so no forced-cut complement query or solution enumeration was released. These caps do not exclude or authenticate in-faro, and the stronger encoding does not decide the research question.")
    text = text.replace("while all target stages are pending", "because every target stage timed out")
    text = text.replace("The final free controls are recorded separately.",
        "The final automatic free controls also time out at 120 seconds on all three scopes, and chronological cut-first search times out at 60 seconds on all three and on the smaller D geometry. No cut-first Eye call is released. [Automatic controls](../results/infaro_sat_staged_20261024/FINAL_FREE_CONTROLS.json), [cut-first controls](../results/infaro_sat_staged_20261024/FIXED_PUBLIC_PREFLIGHT_V2.json), [D preflight](../results/infaro_sat_staged_20261024/FIXED_PUBLIC_D.json).")
    text = text.replace("Earlier successful, failed and capped results are not overwritten.",
        "A public invocation accidentally omitted the cut-first option and was stopped after identifying only its own child process; its failed end receipt and partial logs are preserved. [Implementation limits](../results/infaro_sat_staged_20261024/IMPLEMENTATION_LIMITS.json). Earlier successful, failed and capped results are not overwritten.")
    text = text.replace("Final ledger, five-sentence daily summary, map/documentation checks, artifact budget and Git closeout will be recorded after the stages finish.",
        "The Tier 1 ledger and five-sentence daily summary are updated in [IDEAS](IDEAS.md); no Tier 2 node or promotion is warranted. Final preservation, documentation/map and staged artifact-budget checks are recorded in [CHECKS](../results/infaro_sat_staged_20261024/CHECKS.json). Research finished at "+now.strftime("%H:%M:%S UTC")+", before the unchanged hard deadline. The single best next agent-only task is the certified sparse letter-code bound with a tiny-field/certificate preflight, requiring new owner/orchestrator direction. This task supplies no original-key gate credit.")
    text = text.replace("Native arithmetic, smaller banks, genuine gauge elimination", "Native arithmetic, smaller banks, valid gauge elimination")
    text = text.replace("[CP-SAT runner](../scripts/infaro_sat_staged_20261024.py),", "[CP-SAT runner](../scripts/infaro_sat_staged_20261024.py), using [official OR-Tools integer/status conventions](https://developers.google.com/optimization/cp/cp_solver),")
    text = text.replace("through python-sat 1.9.dev17.", "through [python-sat 1.9.dev17](https://pysathq.github.io/docs/html/api/solvers.html).")
    assert "pending" not in text.lower() and "in progress" not in text.lower()
    write(report,text)
    daily = "\n".join([
        "On October 24, 2026, we rebuilt the shared-cut shuffle test with an industrial solver and checked the strong repeated passages separately and together.",
        "Every individual pair, the late triangle, all five passages and the more general shuffle triangle reached their time limits, so these models remain undecided.",
        "Exhaustive small examples and public planted messages checked the equations, but free full-size planted searches also timed out.",
        "No text was decrypted or full key extracted, and the already known absence of equal neighbouring symbols matched all 1,018 comparisons.",
        "The next proposed task tests whether a small set of letter codes can fit the pattern, starting with small examples and checkable proofs after new direction."])
    ledger = [daily, "", "## Staged industrial in-faro test - October 24", "",
        "Owner/orchestrator-authorized Tier 1; [report](INFARO_SAT_STAGED_20261024.md), [scope](../results/infaro_sat_staged_20261024/SCOPE.json), [summary](../results/infaro_sat_staged_20261024/SUMMARY.json). Start **13:01:50 UTC**, hard deadline **17:01:50 UTC**. Eight necessary-condition calls, no Eye plaintext recovery, no target key/deck/action-history extraction or original-key gate change/credit. No private fixture, historical answer, game, login, contact or external post. All nine already exposed; exact framing and shared-suffix plaintext premises remain conditional.", "",
        "| Hypothesis | Expected observation and bounded test | Result and numerical line |",
        "| --- | --- | --- |"]
    for label,tag in zip(LABELS,TAGS):
        row=rows[tag]
        ledger.append(f'| The cut-conjugated shuffle can fit {label}. | One common reset, injective <=30-cut bank and complete c1-to-endpoint histories; CP-SAT with first-action gauge and anonymous letter symmetry. | **UNCLEAR / TIMEOUT**: {row["encoding"]["events"]} events; {row["solver_limit_seconds"]:g}s cap, {row["solve_wall_seconds"]:.3f}s actual solver wall time; existence/count unknown, no target witness or exclusion. [Receipt](../results/infaro_sat_staged_20261024/{tag}.json). |')
    ledger += ["| The stronger encoding has demonstrated practical free 83-slot capability. | Independent physical tiny oracle, full geometry plants, free automatic and chronological-cut benchmarks. | **UNCLEAR / capability limit**: both encodings agree on 125 toy packets (80 possible); new CP also matches all 625 joint packets (172 possible). The hinted 83-slot plant and two free five-slot plants replay 420 outputs each; a supplied-word 83-slot plant succeeds in 9.094 seconds and two arithmetic encodings refute a corruption outside the precheck. Free 83-slot pair/triangle/all controls cap at 60/120 seconds; D chronological-cut search also caps. General oracle: 81/81, 27 possible; supplied-H/words triangle replays 303 outputs. No original-key gate credit. |",
        "| A completed fit forces cuts or predicts another message. | Extract only bounded structural projections after SAT; check universal no-repeats on all nine without decryption. | **UNCLEAR**: no SAT, forced cut/letter relation or new prediction; known no-repeat prediction matches 1,018 comparisons with 0 doubles, retrospectively selected. |", "",
        "All target caps finish normally and are saved separately. No survivor count, unconditional family exclusion, readable text, Tier 2 promotion or new map node. One initialization error and one accidental duplicate public invocation are retained in the implementation limits. Historical bytes remain unchanged; new formulas/logs/packages/source versions stay ignored with hashes. Stop after checks, staged artifact budget, commit and push. The single next agent-only proposal is the certified sparse letter-code bound with tiny-field/certificate preflight; new direction is required.", "", "Previous October 24 joint-test summary:"]
    ideas=ROOT/"notes/IDEAS.md"
    original=ideas.read_text(encoding="utf-8")
    assert not original.startswith(daily)
    write(ideas,"\n".join(ledger)+"\n"+original)
    agents=ROOT/"AGENTS.md"
    header=("# Completed: staged industrial in-faro test, October 24, 2026.\n\n"
        "The owner/orchestrator authorized staged necessary-condition tests within four\n"
        "wall-clock hours. Start 13:01:50 UTC; hard deadline 17:01:50 UTC. Industrial\n"
        "CP-SAT uses compact piecewise integer actions, a valid common-first-action\n"
        "reset gauge and sorted anonymous cut banks. All five individual pairs,\n"
        "the late A/C/E triangle and all five passages jointly TIMEOUT at their\n"
        "declared caps; the optional general fixed-shuffle triangle also TIMEOUT.\n"
        "Existence and normalized counts remain UNKNOWN, not zero. Tiny exhaustive\n"
        "dual-solver controls and hinted full-size plants pass; free full-size\n"
        "controls still time out, so no runtime/capability breakthrough is claimed.\n"
        "No target witness, forced cut, full key, deck, plaintext or new prediction\n"
        "was extracted. Known no-doubles match 1,018 comparisons; the original-key\n"
        "gate remains unchanged. Exact scopes, limitations and preserved pre-target\n"
        "failures are in notes/INFARO_SAT_STAGED_20261024.md and compact receipts.\n"
        "No private fixture, historical answer, game process, Steam login,\n"
        "login-dependent download, contact or external post occurred. Historical\n"
        "sources/receipts remain unchanged; new packages, formulas, bulk logs and\n"
        "source versions stay ignored with hashes. Stop after documentation/map\n"
        "checks, staged artifact budget, commit and push. The single proposed next\n"
        "agent-only task is the certified sparse letter-code bound with tiny-field/\n"
        "certificate preflight. It requires new owner/orchestrator direction; no\n"
        "continuation or capped-solver restart is authorized. Contact remains ruled out.\n\n")
    write(agents,header+agents.read_text(encoding="utf-8"))
    readme=ROOT/"README.md"
    brief=readme.read_text(encoding="utf-8")
    assert brief.startswith("# Noita Eye Messages\n\n")
    intro=("**Unsolved; the October 24 staged industrial in-faro task is complete.** The [report](notes/INFARO_SAT_STAGED_20261024.md) records TIMEOUT for all five individual passage pairs, the late triangle, all five passages jointly and the optional general-shuffle triangle. Compact integer actions and valid symmetries reduce encoding overhead, but neither existence nor normalized survivor counts are decided. Tiny exhaustive checks and hinted public plants pass; free full-size controls still time out. No target key, deck, plaintext, forced cut or new prediction was extracted; known no-repeats match 1,018 comparisons and the original-key gate is unchanged. The single next proposed agent-only task is the certified sparse letter-code bound with small-field certificate preflight, requiring new direction. Stop after checks, artifact budget, commit and push.\n\n## Earlier October 24 joint in-faro test\n\n")
    write(readme,"# Noita Eye Messages\n\n"+intro+brief[len("# Noita Eye Messages\n\n"):])
    map_path=ROOT/"data/research-map.json"
    data=get(map_path)
    data["history"].insert(0,{"date":"2026-10-24","summary":"Owner-directed staged industrial CP-SAT task complete: five independent strong pairs, late A/C/E triangle, all-five joint model and optional arbitrary-H triangle all TIMEOUT. Piecewise integer actions, common-first reset gauge and sorted cut banks reduce encoding overhead; full83 free public controls still cap, so no demonstrated runtime breakthrough. Tiny dual-oracle125/125 and general oracle81/81 pass; hinted/full supplied plants replay. No target assignment, count, forced cut, plaintext, original-key gate credit/change or Tier2 node. Known no-doubles match1,018. Stop after checks/commit/push; certified sparse letter-code bound requires new direction."})
    write(map_path,json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"documentation":"UPDATED","target_stages":len(rows),"research_complete_utc":now.isoformat()}))


if __name__ == "__main__":
    main()
