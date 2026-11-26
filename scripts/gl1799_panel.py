"""Audit publication eligibility for the sealed step 1746 practice panel."""

import json
from pathlib import Path
from shutil import copyfile

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from gl1799_runtime import WORK, check_time, checkpoint, deadline, git

REPORT = Path("results/jointpair_1746_20261124")
JOB = Path("/Users/vycdev/code/NoitaEyePuzzle-longjob-jointpair_1746-20261125T194503")
FROZEN = "2bb1143f9"
COMMITMENTS = "679e799aa"
SEALED_FILES = {
    "SEALED_PROTOCOL.json": FROZEN,
    "SEALED_BUNDLE.json": COMMITMENTS,
    "SEALED_CHECK.json": COMMITMENTS,
    "SEALED_INPUTS.json": COMMITMENTS,
}
BLIND = Path("results/jointpair_1746/generated/blind")
MEMORY_CEILING = 5 * 2**30


def committed_bytes(revision, path):
    return git("show", f"{revision}:{path}")


def audit(limit):
    # The evaluator path is intentionally never opened by this preflight.
    import pysolvers

    for revision in (FROZEN, COMMITMENTS):
        git("merge-base", "--is-ancestor", revision, "origin/main")
    pinned = {}
    for name, revision in SEALED_FILES.items():
        path = REPORT / name
        assert (ROOT / path).read_bytes() == (JOB / path).read_bytes() == committed_bytes(revision, path)
        pinned[name] = pin(ROOT / path)
    protocol, intake, bundle = [read(ROOT / REPORT / name) for name in
                                ("SEALED_PROTOCOL.json", "SEALED_INPUTS.json", "SEALED_BUNDLE.json")]
    assert bundle["protocol_commit"] == git("rev-parse", FROZEN).decode().strip()
    assert bundle["protocol_sha256"] == pinned["SEALED_PROTOCOL.json"]["sha256"]
    assert bundle["intake_sha256"] == pinned["SEALED_INPUTS.json"]["sha256"]
    assert bundle["closed_answers"] == len(intake["commitments"]) == 4
    assert protocol["sources"] == intake["sources"]
    assert protocol["order"] == intake["order"]
    assert protocol["supplied"] == intake["supplied"] == 760
    code = {spec["path"]: spec["sha256"] for spec in protocol["code"]}
    for spec in [*protocol["code"], *protocol["controls"]]:
        for checkout in (ROOT, JOB):
            path = checkout / spec["path"]
            verify(spec, path)
            assert path.read_bytes() == committed_bytes(FROZEN, spec["path"])
    for spec in bundle["local_assets"]:
        for checkout in (ROOT, JOB):
            verify(spec, checkout / spec["path"])
    native_pin = verify(protocol["native_sat"], Path(pysolvers.__file__))

    cases = {}
    issues = []
    for label in protocol["order"]:
        check_time(limit)
        entry = intake["inputs"][label]
        for field in ("packet", "root"):
            for checkout in (ROOT, JOB):
                verify(entry[field], checkout / entry[field]["path"])
        case = JOB / BLIND / label
        state = read(case / "PROGRESS.json")
        fingerprint = state["fingerprint"]
        for field in ("packet", "root"):
            assert fingerprint[field] == entry[field]["sha256"]
        for field in ("solver", "model"):
            assert fingerprint[field] == code[f"scripts/jp1746_{field}.py"]
        proposal = read(JOB / BLIND / "proposal" / f"{label}.json")
        if fingerprint["proposal"]:
            verify(dict(bytes=(JOB / proposal["proposal"]).stat().st_size,
                        sha256=fingerprint["proposal"], path=proposal["proposal"]),
                   JOB / proposal["proposal"])
        file = REPORT / f"BLIND_{label}.json"
        witness = case / "witness_0.json"
        witness_hash = pin(witness)["sha256"] if witness.is_file() else None
        assert (witness_hash is not None) == (state["status"] == "LEGAL_KEY")
        cap_eligible = (state["cpu_seconds"] >= protocol["case_cpu_seconds"] or
                        state["awake_seconds"] >= protocol["case_awake_seconds"])
        eligible = state["status"] in {"LEGAL_KEY", "PROVED_KEYLESS", "EXHAUSTED"} or cap_eligible
        archive = None
        if (JOB / file).is_file():
            dest = WORK / file.name
            copyfile(JOB / file, dest)
            assert dest.read_bytes() == (JOB / file).read_bytes()
            decision = read(dest)
            expected = dict(case=label, status=state["status"], packet=entry["packet"], root=entry["root"],
                            witness_sha256=witness_hash, cpu_seconds=state["cpu_seconds"],
                            awake_seconds=state["awake_seconds"], reason=state.get("reason"),
                            allocation_cpu_seconds=protocol["case_cpu_seconds"],
                            allocation_awake_seconds=protocol["case_awake_seconds"],
                            proposal_cpu_seconds=proposal["cpu_seconds"], solver_sha256=fingerprint["solver"],
                            completed_queries=state["completed_queries"], evaluator_opens=0)
            assert decision == expected | {"utc": decision["utc"]}
            archive = pin(dest)
        else:
            issues.append(f"{label}: decision file absent")
        if not eligible:
            issues.append(f"{label}: frozen seal rule refuses this checkpoint")
        cases[label] = dict(checkpoint=pin(case / "PROGRESS.json"), status=state["status"],
                            cpu_seconds=state["cpu_seconds"], awake_seconds=state["awake_seconds"],
                            peak_rss_bytes=state.get("peak_rss_bytes"), eligible_to_seal=eligible,
                            witness_sha256=witness_hash, copied_decision=archive,
                            correct_characters=None, exact_nine_message_reencryption=None)

    return dict(status="VOID" if issues else "VERIFIED", issues=issues, frozen_order=protocol["order"],
                pushed_metadata_pins=pinned, answer_commitments=intake["commitments"],
                native_solver_pin=native_pin,
                answer_files_opened=0, decisions_published=0, graded_cases=0, cases=cases,
                memory_ceiling_bytes=MEMORY_CEILING, case_cpu_limit_seconds=protocol["case_cpu_seconds"],
                case_awake_limit_seconds=protocol["case_awake_seconds"],
                verdict_3_of_4="NOT_GRADED" if issues else "PENDING")


if __name__ == "__main__":
    environment(WORK / "tmp")
    end = deadline("A")
    try:
        receipt = audit(end)
    except (AssertionError, OSError, ValueError, subprocess.SubprocessError) as error:
        receipt = dict(status="VOID", issues=[repr(error)], answer_files_opened=0,
                       decisions_published=0, graded_cases=0, verdict_3_of_4="NOT_GRADED")
    target = ROOT / REPORT / "GL1799_CLOSEOUT.json"
    write(target, dict(utc=utc(), awake=awake(), **receipt))
    checkpoint("A", status=receipt["status"], issues=receipt["issues"], panel_receipt=pin(target),
               answer_files_opened=0, decisions_published=0, graded_cases=0)
    print(json.dumps({key: receipt[key] for key in ("status", "issues")}, indent=2))
