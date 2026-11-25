"""Publish the 1773 protocol and seal one v4w puzzle decision at a time."""
import subprocess
import sys

import cs1767_run as wrapper
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, verify
from s83_1739_panel import MATCH, ORDER, PLANTS
from s83_1739_work import proposal_signature
from sc1773_gate import CLOSEOUT, OUT, V4W, WORK, check_clock, checkpoint, deadline, route
from sc1773_packets import CUTS, INTAKE, PROTOCOL, QUALIFICATION, SUPPLIED
from sd1716_packets import READERS, source_info
from se1731_panel import checked, confirm_pushed, git, publish
import sh1723_run as frozen

BOOKS = {
    "en0": (4969, "The Belton Estate", "The-Belton-Estate_4969", ".txt"),
    "en1": (4276, "North and South", "North-and-South_4276", ".txt"),
    "fi0": (15514, "Maaemon lapsia", "Maaemon-lapsiaKertomus_15514", "-8.txt"),
    "fi1": (44207, "Juho Vesainen", "Juho-VesainenHistoriallinen-romaani_44207", "-8.txt"),
}
FRESHNESS = OUT / "SOURCE_EXCLUSION.json"
RECEIPT_SCOPES = tuple(f":(glob,icase)results/*/*{term}*.{suffix}"
                       for term in ("freeze", "sealed", "inputs", "protocol", "intake", "source", "book")
                       for suffix in ("json", "md"))
CODE = ("gate", "worker", "packets", "run", "grade")


def books():
    result = {}
    for tag, (ebook, title, mirror, ending) in BOOKS.items():
        path = WORK / "sources" / f"pg{ebook}.txt"
        body, info = source_info(path)
        assert len(body) > 100_000 and set(body) <= set(" abcdefghijklmnopqrstuvwxyz"), ebook
        result[tag] = info | dict(ebook=ebook, title=title,
            catalog=f"https://www.gutenberg.org/ebooks/{ebook}",
            url=f"https://raw.githubusercontent.com/GITenberg/{mirror}/master/{ebook}{ending}")
    assert len({info["normalized_sha256"] for info in result.values()}) == len(result)
    return result


def source_audit(sources, revision):
    needles = []
    for row in sources.values():
        ebook = row["ebook"]
        title = row["title"]
        needles.extend((f"pg{ebook}.", f"pg{ebook}-", f"ebooks/{ebook}", f"epub/{ebook}/",
                        f"_{ebook}/", f"/{ebook}-8.txt", f"/{ebook}-0.txt", f"/{ebook}.txt",
                        f'"ebook": {ebook}', f'"book_id": {ebook}', f'"gutenberg_id": {ebook}',
                        title, title.replace(" ", "-"), row["source"]["sha256"], row["normalized_sha256"]))
    grep = subprocess.run(["git", "grep", "--threads=1", "-I", "-l", "-i", "-F", "-f", "-",
                           revision, "--", *RECEIPT_SCOPES, ":(glob)scripts/hw1772_*.py"],
                          input="\n".join(needles).encode(), capture_output=True, cwd=ROOT, timeout=100)
    assert grep.returncode in (0, 1), grep.stderr.decode()
    own_prefix = str(OUT.relative_to(ROOT)) + "/"
    matches = [line for raw in grep.stdout.decode().splitlines()
               if not (line := raw.split(":", 1)[1]).startswith(own_prefix)]
    assert not matches, f"Review prior source receipts for candidate overlap: {matches}"
    prior = git("cat-file", "-e", f"{revision}:scripts/hw1772_packets.py", check=False)
    return dict(revision=revision, matched_prior_receipts=matches, hw1772_packets_pushed=prior.returncode == 0,
                fields=["book title", "Project Gutenberg ID in source references", "raw SHA-256",
                        "normalized SHA-256"], tracked_receipt_pathspecs=RECEIPT_SCOPES)


def push_sources(title, paths, sources, label):
    """Re-check against the pushed head and repeat on every concurrent push race."""
    for attempt in range(8):
        check_clock()
        git("fetch", "origin", "main")
        git("rebase", "origin/main")
        revision = git("rev-parse", "origin/main").stdout.decode().strip()
        report = source_audit(sources, revision)
        witness = OUT / f"{label}.json"
        checkpoint(label, status="DISJOINT_AT_PUSH", **report)
        staged = [*paths, witness] if not attempt else [witness]
        git("add", "--", *staged)
        subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True)
        git("commit", "-m", title if not attempt else "Recheck sealed 720-letter book separation")
        result = git("push", "origin", "main", check=False)
        print(result.stderr.decode().strip(), flush=True)
        if result.returncode == 0:
            return {path.name: confirm_pushed(path) for path in staged}
    raise RuntimeError("Could not push the sealed source commitments after eight attempts")


def prepare():
    check_clock()
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and not PROTOCOL.exists()
    checkpoint("STAGE1_START", status="RUNNING", free_bytes=free_disk())
    base, sources = read(V4W), books()
    assert base["mode"] == "native-work" and len(base["start_order"]) == 19
    assert frozen.READ_CPU == base["reader"]["cpu_seconds"] == 1500
    assert list(map(tuple, base["reader"]["phases"])) == list(frozen.PHASE_CAPS)
    code = [ROOT / f"scripts/sc1773_{name}.py" for name in CODE]
    checkpoint(PROTOCOL.stem, status="FROZEN_BEFORE_PRIVATE_DRAW", model="L1249", cards=83,
               readers=READERS, floor_formula="floor(83*x/27), x=0..26; the pinned v4w floor deck ends at 79",
               supplied=SUPPLIED, cuts=CUTS, message_order=wrapper.ORDER, lengths=wrapper.LENGTHS,
               inference="Transfer a letter only across identical reset-anchored glyph prefixes.",
               workers=1, order=ORDER, plants=PLANTS, null_pairs=MATCH, books=sources,
               generator=base["generator"], geometry=base["geometry"], v4w=pin(V4W),
               v4w_revision=wrapper.REVISION, allocator=pin(wrapper.ARCHIVES[1753].parent /
                       "cribshape83_1767_20261125" / "WRAPPER_COMPATIBILITY.json"),
               proposer=base["work_counts"], start_order=base["start_order"], reader=base["reader"],
               shuffle="Use 1739 matched per-message shuffles, preserving all 185 background cells and every "
                       "effective known prefix. Reuse all 19 proposals only if both projected inputs match.",
               qualification=QUALIFICATION, residual_rule="Both legal keys must replay the same nine ciphertexts",
               control_rule="Each control receives the full frozen allowance. A CPU or footprint cap is an "
                            "unresolved no-key decision; a legal key fails the control.",
               report_only="After grading, compare structural absent rows at C720 and spread 720 for every plant. "
                           "For each miss, compare the selected menu and run one 600 CPU-second true-row engine replay.",
               clock_rule="Checkpoint and stop for handoff at the awake cutoff. Grade after all six pushed decisions.",
               code=list(map(pin, code)), synthetic_only=True)
    push_sources("Freeze the sealed 83-card 720-letter concentrated crib protocol",
                 [OUT / "START.json", OUT / "STAGE0_START.json", OUT / "STAGE0.json",
                  OUT / "STAGE1_START.json", OUT / "ASSET_BUILD_RETRY.json", PROTOCOL, *code], sources, "SOURCE_EXCLUSION_AT_FREEZE")
    subprocess.run([sys.executable, "-uB", str(ROOT / "scripts/sc1773_packets.py")],
                   check=True, timeout=min(300, deadline() - awake()))
    intake = read(INTAKE)
    checkpoint("STAGE1", status="SEALED", protocol_commit=confirm_pushed(PROTOCOL), intake=pin(INTAKE),
               solver_runs=0, evaluator_answer_reopens=0)
    push_sources("Seal the concentrated 720-letter practice inputs and answers",
                 [INTAKE, OUT / "STAGE1.json"], sources, FRESHNESS.stem)


def verify_intake():
    check_clock()
    rule, intake = read(PROTOCOL), read(INTAKE)
    assert confirm_pushed(PROTOCOL) == intake["freeze_commit"]
    intake_commit = confirm_pushed(INTAKE)
    confirm_pushed(FRESHNESS)
    confirm_pushed(OUT / "STAGE0.json")
    for build in read(OUT / "STAGE0.json")["assets"].values():
        assert build["byte_identical"]
        verify(build["actual"])
    assert intake["evaluator_answer_reopens"] == intake["solver_runs"] == 0
    assert set(intake["answer_commitments"]) == set(PLANTS)
    assert set(intake["inputs"]) == set(ORDER)
    for spec in rule["code"]:
        confirm_pushed(checked(spec), intake["freeze_commit"])
    for specs in intake["inputs"].values():
        prefix = tuple(checked(specs[field]) for field in ("proposal_packet", "root"))
        assert proposal_signature(prefix) == specs["proposal_signature"]
        checked(specs["packet"])
    locked = intake["answer_commitments"] | {"seeds": intake["private_seed_commitment"]}
    frozen.lock_check(locked)
    return intake, intake_commit, locked


def decision_path(tag):
    return OUT / f"DECISION_{tag}.json"


def blind():
    check_clock()
    route()
    intake, intake_commit, locked = verify_intake()
    assert not (OUT / "GRADE.json").exists()
    wrapper.install_runner()
    starts = OUT / "STAGE2_START.json"
    if not starts.exists():
        checkpoint(starts.stem, status="RUNNING", intake_commit=intake_commit, free_bytes=free_disk())
    commits = {}
    for tag in ORDER:
        decision = decision_path(tag)
        if decision.exists():
            commits[tag] = confirm_pushed(decision)
            continue
        if awake() >= deadline() - CLOSEOUT:
            break
        specs = intake["inputs"][tag]
        pair = tuple(checked(specs[field]) for field in ("packet", "root"))
        prefix = (checked(specs["proposal_packet"]), pair[1])
        source = MATCH.get(tag)
        proposed = OUT / f"PROPOSALS_{tag}.json"
        proposal = read(proposed)
        try:
            if proposal is None:
                if source is None:
                    proposal = wrapper.propose(tag, prefix)
                else:
                    original_path = OUT / f"PROPOSALS_{source}.json"
                    original = read(original_path)
                    assert original["input_signature"] == specs["proposal_signature"]
                    proposal = checkpoint(proposed.stem, status="REUSED", selection=original["selection"],
                                input_signature=original["input_signature"], cpu_seconds=0,
                                source=source, source_proposals_commit=confirm_pushed(original_path))
        except TimeoutError:
            if awake() < deadline() - CLOSEOUT - 2:
                raise
            break
        assert proposal["input_signature"] == specs["proposal_signature"]
        frozen.lock_check(locked)
        selection = proposal["selection"]
        result = frozen.read_case(tag, 1, pair, selection)
        if result is None:
            break
        frozen.lock_check(locked)
        assert result["status"] in ("CERTIFIED", "PROVED_KEYLESS", "TIME_CAP", "MEMORY_CAP")
        checkpoint(decision.stem, **result, case=tag, intake_commit=intake_commit,
                   inputs=specs, selected_start=selection["index"], supplied_replay=selection["hits"],
                   proposal_cpu_seconds=proposal["cpu_seconds"], proposal_summary=pin(proposed),
                   proposal_reused_from=source, prior_case_commits=commits.copy(), evaluator_answer_reopens=0)
        paths = [decision, proposed]
        if not commits:
            paths.append(starts)
        commits[tag] = publish(f"Seal concentrated 720-letter practice decision for {tag}", paths)[decision.name]

    pending = [tag for tag in ORDER if tag not in commits]
    progress = {}
    for tag in pending:
        paths = [WORK / "workers" / f"{tag}.{suffix}.json" for suffix in ("starts", "phases")]
        paths.append(OUT / f"PROPOSALS_{tag}.json")
        progress[tag] = [pin(path) for path in paths if path.exists()]
    checkpoint("STAGE2", status="HANDOFF" if pending else "ALL_SIX_PUSHED", decision_commits=commits,
               pending=pending, pending_progress=progress, evaluator_answer_reopens=0)
    publish("Checkpoint the sealed concentrated 720-letter practice panel",
            [OUT / "STAGE2.json", *(OUT / f"PROPOSALS_{tag}.json" for tag in pending
                                   if (OUT / f"PROPOSALS_{tag}.json").exists())])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    {"prepare": prepare, "blind": blind}[sys.argv[1]]()
