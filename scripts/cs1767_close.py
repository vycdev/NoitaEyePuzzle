"""Verify decision receipts, write the tracked rows, and trim task-local work."""
from cs1767_packets import OUT, WORK, archive_path, archived_cases, checkpoint, deadline, prefix_lengths
from ft1578_runtime import ROOT, awake, environment, pin, read
from nj1606_common import replay
from sc1409_replay_io import text_hash

TAGS = (
    "C840-1739-en0", "C840-1739-fi0", "C840-1739-en0-shuffle", "C840-1739-fi0-shuffle",
    "C720-1753-en1", "C720-1753-fi1", "C960-1739-en0",
)


def retain(path, files):
    assert path.is_relative_to(WORK)
    files.add(path)


def audit(tag, row, cases, keep):
    specs = row["inputs"]
    packet = read(archive_path(specs["packet"]))
    supplied = row["supplied_letters"]
    inferred = row["inferred_letters"]
    assert sum(prefix_lengths(packet)) == supplied + inferred
    shuffle = bool(row["matched_shuffle"])
    exact_menu_omissions = reranked_omissions = None
    entry = None if shuffle else cases[tag.split("-", 1)[1]]
    if entry is not None and entry["exact_planted_key"]:
        selected = read(OUT / f"PROPOSALS_{tag}.json")["selection"]
        used = {letter for body in entry["text"] for letter in body[:-1] if letter}

        def omitted(spec):
            menus = read(archive_path(spec))["rankings"]
            return sorted(letter for letter in used if entry["key"]["T"][letter] not in menus[letter])

        exact_menu_omissions = omitted(selected["proposal"])
        reranked = row["trials"].get("v2", {}).get("reranked")
        if reranked:
            reranked_omissions = omitted(reranked)
    if shuffle:
        source = read(OUT / f"DECISION_{row['proposal_reused_from']}.json")
        assert source["inputs"]["proposal_signature"] == specs["proposal_signature"]
        assert source["inputs"]["packet"]["sha256"] != specs["packet"]["sha256"]
        assert row["proposal_cpu_seconds"] == 0
    if row["witness"]:
        witness = archive_path(row["witness"])
        key = read(witness)
        physical = replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}
        assert physical == row["replay"]
        if not shuffle:
            reference = entry["text"]
            differences = [[m, i, expected, observed] for m, (before, after) in enumerate(
                zip(reference, key["plaintext"], strict=True)) for i, (expected, observed) in enumerate(
                zip(before, after, strict=True)) if expected != observed]
            assert differences == row["residuals"] and row["correct"] == 1027 - len(differences)
            assert row["qualifies"] == (row["correct"] >= 1007)
        retain(witness, keep)
    else:
        assert row["correct"] is None and not row["qualifies"]
    for field in ("packet", "root", "proposal_packet"):
        retain(archive_path(specs[field]), keep)
    return dict(case=tag, solver="v4w (0bcc8255c)", cards=83, model="L1249",
                allocation="C + glyph-proved shared openings", supplied_letters=supplied, inferred_letters=inferred,
                opened_result=row["status"], letters_correct=row["correct"], letters_total=1027,
                qualifying=row["qualifies"], read_cpu_seconds=row["cpu_seconds"],
                proposal_cpu_seconds=row["proposal_cpu_seconds"],
                proposer_budget="Frozen 19-start work counts" if not shuffle else "Exact-input proposal reuse",
                reader_budget_cpu_seconds=1500, shuffle=shuffle,
                selected_menu_omitted_planted_rows=exact_menu_omissions,
                reranked_menu_omitted_planted_rows=reranked_omissions,
                shuffle_keyless_full_allowance=row["shuffle_keyless_full_allowance"],
                receipt=pin(OUT / f"DECISION_{tag}.json"))


def close():
    assert awake() < deadline()
    cases, _ = archived_cases()
    rows, decisions = [], {}
    keep = {WORK / "run.log", WORK / "run-compat.log"}
    for tag in TAGS:
        row = read(OUT / f"DECISION_{tag}.json")
        if row:
            rows.append(audit(tag, row, cases, keep))
            decisions[tag] = row
    qualifying = [row for row in rows if row["qualifying"]]
    lowest = min((row["supplied_letters"] for row in qualifying), default=None)
    retained_proposals = []
    for row in qualifying:
        if row["supplied_letters"] != lowest:
            continue
        tag = row["case"]
        choice = read(OUT / f"PROPOSALS_{tag}.json")["selection"]
        for name in ("proposal", "soft"):
            retain(archive_path(choice[name]), keep)
        retained_proposals.append(dict(case=tag, start=choice["index"],
                                       proposal=choice["proposal"], weights=choice["soft"]))
    checkpoint("TRACKED_ROW", status="OPENED_COMPARISON", rows=rows, sealed_benchmark_supplied_letters=840,
               shape_experiment_gate_credit=0, actual_eye_input=False)
    assert (OUT / "STAGE1.json").is_file()
    total_before = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    manifest = [pin(path) for path in sorted(keep)]
    total_after = sum(row["bytes"] for row in manifest)
    checkpoint("RETENTION", status="PINNED_BEFORE_TRIM", bytes_before=total_before,
               bytes_kept=total_after, selected_proposals=retained_proposals, kept=manifest,
               reason="Keep the selected proposal and weights only for successful cases at the shortest "
                      "opened rung, plus input packets and exact-key witnesses for checks and follow-up calibration.",
               regeneration=f"From {ROOT}: ~/eyeloop/venv/bin/python -B scripts/cs1767_run.py run. "
                            "Requires the pinned sibling archives, Apple Silicon and the pinned native assets; "
                            "re-run in fresh task scratch. CPU timing fields vary.")
    for path in sorted(WORK.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if path.is_file() and path not in keep:
            path.unlink()
        elif path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    assert sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file()) == total_after
    checkpoint("CLOSEOUT", status="COMPLETED" if (OUT / "STAGE3.json").is_file() else "PARTIAL",
               decisions=len(rows), qualifying=len(qualifying), free_local_scratch_bytes=total_before - total_after,
               actual_eye_input=False, reserved_packets_accessed=False,
               retained=pin(OUT / "RETENTION.json"))


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
