"""Record and publish the task-owned receipts after the research stage stops."""
import sys

import rs43_1742_runtime as rt


def replay_complete_incumbents():
    from c43_1735_inputs import read_answer
    from nj1606_common import decode, grade
    from rs43_1742_pilot import cases

    seal = rt.read(rt.OUT / "PILOT_SCORES.json")
    checked = {}
    for tag, (paths, selected, spec) in cases().items():
        if spec is None:
            continue
        scores = rt.read(rt.at(seal["scored"][tag]))
        data = rt.read(paths[0])
        hidden = sum(x is None for body in data["crib"] for x in body)
        if scores["baseline_score"] != [1027 - hidden, hidden]:
            continue
        incumbent = rt.read(rt.at(selected["proposal"]))
        witness = dict(q=incumbent["q"], T=incumbent["T"], plaintext=decode(data, incumbent))
        with read_answer(spec) as answer:
            result = grade(data, answer, witness, "L1249")
        checked[tag] = {key: result[key] for key in (
            "correct", "total", "messages", "forward", "reverse", "decoded",
            "ciphertext_equivalent", "residuals", "text_sha256",
        )} | dict(proposal=selected["proposal"])
    rt.checkpoint("PILOT_INCUMBENTS", status="VERIFIED", already_complete=checked)


def record():
    rt.setup()
    replay_complete_incumbents()
    paths = [path for path in rt.WORK.rglob("*") if path.is_file()]
    before = sum(path.stat().st_size for path in paths)
    manifests = {}
    for path in sorted(paths):
        # The task vault stays out of the manifest. Sealed answers use explicit
        # commitment receipts created at generation, if that stage was reached.
        if not path.is_relative_to(rt.WORK / "evaluator"):
            manifests[path] = rt.pin(path)
    removed = []
    left = before
    if before > 1 << 30:
        # Keep proposal JSON, witnesses, packets, and worker receipts. The
        # exhaustive arrays can be regenerated from the pinned inputs.
        score_banks = (p for p in manifests if p.name.endswith(".npz") and ".synth.row-" in p.name)
        for path in sorted(score_banks, key=lambda p: (-manifests[p]["bytes"], p.name)):
            path.unlink()
            removed.append(manifests[path]["path"])
            left -= manifests[path]["bytes"]
            if left <= 1 << 30:
                break
    rt.write(rt.OUT / "SCRATCH_MANIFEST.json", dict(
        inventory=list(manifests.values()), removed=removed, bytes_before=before, bytes_kept=left,
        regeneration="From the original lane, use the pinned packet, root and proposal paths in "
                     "PILOT_RULE.json with the retained guard and synth libraries. Turn off Python "
                     "bytecode writes and set BLAS and OpenMP thread counts to one. The Stage 0 "
                     "and pilot scripts document their system clang and clang++ builds.",
        regenerate_scores="python -B scripts/rs43_1742_exec.py synth PACKET ROOT PROPOSAL "
                          "generated/rowsynth43_1742/runs/TAG.synth.json audit",
        retain="Keep row-score banks, proposed rows, generated libraries and witness for replay "
               "when the total fits the scratch limit."
    ))
    timings = [rt.read(p) for p in sorted(rt.TMP.glob("*.timing.json"))]
    assert all(t["reaped"] for t in timings)
    gate = rt.read(rt.OUT / "STAGE1.json")
    stopped = gate["status"] == "PILOT_GATE_FAILED"
    rt.checkpoint("CLOSEOUT", status="COMPLETE", worker_count=len(timings),
                  skipped_if_gate_failed=(
                      ["development engine", "M43S freeze", "held-out English", "480 s shuffle",
                       "held-out Finnish", "Finnish regression", "sealed 600 commitments",
                       "optional 57-card portability"] if stopped else []),
                  cpu_s=round(sum(t["cpu_seconds"] for t in timings), 3),
                  maximum_sampled_worker_threads=max(t["peak_sampled_threads"] for t in timings),
                  peak_worker_rss_bytes=max(t["peak_rss_bytes"] for t in timings),
                  scratch=rt.pin(rt.OUT / "SCRATCH_MANIFEST.json"),
                  kept_bytes=left, removed_bytes=before-left)


def publish():
    rt.setup()
    assert rt.read(rt.OUT / "CLOSEOUT.json")["status"] == "COMPLETE"
    paths = sorted(rt.OUT.glob("*.json")) + sorted((rt.ROOT / "scripts").glob("rs43_1742_*"))
    paths += [rt.ROOT / "notes/ROWSYNTH43_20261124.md", rt.ROOT / "notes/pending/step1742_IDEAS_ROWS.md"]
    assert all(p.is_file() for p in paths)
    commit = rt.ladder.publish(paths, "Test exhaustive move construction on 43-card practice decks")
    names = rt.ladder.git("diff-tree", "--no-commit-id", "--name-only", "-r", commit)
    assert set(names.stdout.decode().splitlines()) == {str(rt.recorded_path(p)) for p in paths}
    remote = rt.ladder.git("ls-remote", "origin", "refs/heads/main").stdout.decode().split()[0]
    if remote != commit:
        rt.ladder.git("fetch", "origin", "main")
        rt.ladder.git("merge-base", "--is-ancestor", commit, "origin/main")
    print(f"Published {commit}", flush=True)


if __name__ == "__main__":
    {"record": record, "publish": publish}[sys.argv[1]]()
