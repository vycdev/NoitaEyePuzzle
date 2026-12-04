"""Read back complete W313 seals and grade matched pairs after withholding."""

import argparse
import subprocess
import sys
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

from fixtures313 import ALPHABET, BOOK, BULK, RESULT, SEEDS, WIDTH, encode, menu, model, neighbours
from proofs import Proof, census, cpu, dense, expire_at, replay, take
from run import file_pin, load, save

PRIMARY = BULK / "primary"


def train_check(crib):
    # Independent first-difference loop, including a mismatch exactly at a fork.
    for i, body in enumerate(crib):
        for j in range(i):
            span = min(len(body), model.expected_prefix(j, i))
            first = next((k for k, (p, q) in enumerate(zip(body, crib[j])) if p != q), len(body))
            if first != span:
                return False
    return True


def audit_proof(crib, wire, setting, record, counts):
    proof = Proof(crib, wire, setting, float("inf"))
    good, complete = dense(record.get("forced", [])), []
    evidence = set(good.items())
    exclusion = False
    if "projection" in record:
        state = proof.project()
        assert state == record["projection"] and proof.forced == good
        counts["verified_dual_projections"] += 1
        exclusion = state in {"rank", "hall"}
    for query in record["queries"]:
        depth, targets = query["depth"], query["targets"]
        specified = None if targets is None else dense(targets)
        statuses = [status for status, _ in query["routes"]]
        if statuses == [0, 0]:
            state, key = proof.query(depth, specified, query["hint"], query["cap"])
            assert state == "infeasible" and key is None
            counts["dual_exclusion_replays"] += 1
            if specified is None:
                exclusion = True
                counts["membership_exclusions_replayed"] += 1
            else:
                evidence.update(specified.items())
                counts["disagreement_exclusions_replayed"] += 1
        if 1 in statuses:
            decoded = replay(crib, take(wire, depth), query["key"], setting)
            counts["witness_cells_replayed"] += sum(map(len, decoded))
            counts["native_witnesses_replayed"] += 1
            if specified is not None:
                assert any(decoded[i][j] != p for (i, j), p in specified.items())
            if depth is None:
                complete.append(decoded)
        else:
            assert "key" not in query
    for lifted in record["lifted"]:
        decoded = replay(crib, wire, lifted["key"], setting)
        assert any(decoded[i][j] != p for i, j, p in lifted["targets"])
        complete.append(decoded)
        counts["witness_cells_replayed"] += sum(map(len, decoded))
    if "key" in record:
        decoded = replay(crib, wire, record["key"], setting)
        counts["witness_cells_replayed"] += sum(map(len, decoded))
        complete.append(decoded)
    assert exclusion == (record["membership"] == "infeasible")
    assert ("key" in record) == (record["membership"] == "feasible")
    assert not exclusion or not complete
    for i, j, p in record.get("agree", []):
        assert ((i, j), p) in evidence
        assert all(decoded[i][j] == p for decoded in complete)
        counts["agreement_claims_checked"] += 1
    for i, j, p in record.get("conflicts", []):
        assert any(decoded[i][j] != p for decoded in complete)
        counts["conflict_claims_checked"] += 1
    counts["full_witnesses_replayed"] += len(complete)


def audit_veto(crib, wire, result, targets, counts, positions):
    width = len(crib[0])
    model.check_tree(wire)
    raw = list(neighbours(crib, positions))
    eligible = [(edit, opener) for edit, opener in raw if train_check(opener)]
    assert len(eligible) == result["eligible"] and len(raw) - len(eligible) == result["frame_exclusions"]
    completed = eligible[:result["prefix_checked"]]
    prefix = take(wire, width)
    known = census([opener for _, opener in completed], prefix) if completed else []
    assert [[list(edit), fit] for (edit, _), fit in zip(completed, known)] == result["census"]
    counts["neighbor_prefix_settings_replayed"] += len(completed) * len(menu())
    assert [(list(edit), rank) for (edit, _), fit in zip(completed, known) for rank in fit] == [
        (member["edit"], member["schedule"]) for member in result["records"]]
    named = dict(completed)
    conflicts = set()
    unresolved = set(targets) if len(completed) < len(eligible) else set()
    for member in result["records"]:
        record = member["proof"]
        audit_proof(named[tuple(member["edit"])], wire, menu()[member["schedule"]], record, counts)
        if record["membership"] == "infeasible":
            continue
        agreement, diff, unknown = (dense(record[k]) for k in ("agree", "conflicts", "unresolved"))
        assert set(agreement) | set(diff) | set(unknown) == set(targets) - conflicts
        assert all(targets[cell] == p for options in (agreement, diff, unknown) for cell, p in options.items())
        conflicts.update(diff)
        unresolved.update(unknown)
    assert set(dense(result["witness"])) == conflicts
    assert set(dense(result["unclosed"])) == unresolved - conflicts
    assert dense(result["forecast"]) == {cell: p for cell, p in targets.items() if cell not in unresolved | conflicts}


def audit_ticket(directory, stem):
    packet_path = directory / f"{stem}.input.json.gz"
    bank_path = directory / f"{stem}.bank.sealed.json.gz"
    veto_path = directory / f"{stem}.veto.sealed.json.gz"
    packet, sealed, after = load(packet_path), load(bank_path), load(veto_path)
    assert sealed["input"] == file_pin(packet_path) and after["bank"] == file_pin(bank_path)
    wire = packet["wire"]
    model.check_tree(wire)
    bank = [tuple(tuple(row) for row in opener) for opener in packet["bank"]]
    base, result = sealed["outcome"], after["outcome"]
    counts = Counter()
    prefix = take(wire, len(bank[0][0]))
    began = cpu()
    matches = census(bank, prefix)
    assert base["fits"] == matches
    counts["bank_prefix_settings_replayed"] = len(matches) * len(menu())
    fits = [idx for idx, options in enumerate(matches) if options]
    if base["selected"] is None:
        assert (base["state"] == "multiple" and len(fits) > 1) or (base["state"] == "empty-prefix" and not fits)
        assert result is None
    else:
        index = base["selected"]
        assert fits == [index]
        crib = bank[index]
        assert [r["schedule"] for r in base["records"]] == matches[index]
        current = dense(base.get("reference", []))
        for member in base["records"]:
            record = member["proof"]
            settings = menu()[member["schedule"]]
            audit_proof(crib, wire, settings, record, counts)
            if "key" in record:
                decoded = replay(crib, wire, record["key"], settings)
                assert all(decoded[i][j] == p for i, j, p in base["reference"])
            if record["membership"] == "infeasible" or "reference" not in base:
                continue
            agreement, diff, unknown = (dense(record[k]) for k in ("agree", "conflicts", "unresolved"))
            assert set(agreement) | set(diff) | set(unknown) == set(current)
            assert all(current[cell] == p for options in (agreement, diff, unknown) for cell, p in options.items())
            current = agreement
        assert current == dense(base["forecast"])
        assert any("key" in r["proof"] for r in base["records"]) == (base["state"] == "legal")
        audit_veto(crib, wire, result, current, counts, tuple(range(13, 18)))
    save(directory / f"{stem}.audit.json", {"counts": counts, "cpu_seconds": cpu() - began,
                                           "veto_seal": file_pin(veto_path)})


def metrics(forecast, body):
    wrong = [[i, j + 1, ALPHABET[p], ALPHABET[body[i][j]]] for i, j, p in forecast if p != body[i][j]]
    correct = len(forecast) - len(wrong)
    return {"correct": correct, "wrong": len(wrong), "wrong_cells": wrong,
            "correct_after_40": sum(j >= 40 and body[i][j] == p for i, j, p in forecast)}


def spans(forecast):
    if not forecast:
        return []
    out = []
    for i, j, p in forecast:
        if out and out[-1][0] == model.NAMES[i] and out[-1][1] + len(out[-1][2]) == j + 1:
            out[-1][2] += ALPHABET[p]
        else:
            out.append([model.NAMES[i], j + 1, ALPHABET[p]])
    return out


@lru_cache(maxsize=1)
def reference_runes():
    text = BOOK.read_text(encoding="utf-8-sig")
    verse = text[text.index("  Ensimmäinen runo"):text.index("*** END OF THE PROJECT GUTENBERG")]
    chunks = []
    for line in verse.splitlines():
        parts = line.split()
        if line.startswith((" ", "\t")) and len(parts) == 2 and parts[0].isalpha() and parts[1] == "runo":
            chunks.append([])
        else:
            assert chunks
            chunks[-1].append(line)
    assert len(chunks) == 50
    return tuple(" ".join("".join(c if c in ALPHABET else " " for c in unicodedata.normalize(
        "NFC", "\n".join(lines)).upper()).split()) for lines in chunks)


def verify_windows(bodies, origins, bounds):
    runes = reference_runes()
    for panels, begin, end, (rune, start, context) in origins:
        assert bounds[0] <= rune <= bounds[1] and 0 <= context <= min(2, begin)
        assert start >= context and start + end - begin <= len(runes[rune - 1])
        expected = runes[rune - 1][start - context:start + end - begin]
        assert all(bodies[i][begin - context:end] == expected for i in panels)


def grade(directory, seeds):
    rows, counts, audit_counts, displayed = [], Counter(), Counter(), {}
    bank = load(PRIMARY / "bank.json.gz")
    assert bank["book"] == file_pin(BOOK)
    for entry in bank["entries"]:
        verify_windows(entry["opening"], entry["origins"], (1, 25))
        audit_counts["early_windows_rebuilt"] += len(entry["origins"])
    source_windows = set()
    for seed in seeds:
        if (directory / f"{seed}.unavailable.json").exists():
            rows.append({"seed": seed, "unavailable": True})
            continue
        # All pair seals were checked before the first answer file was loaded.
        answer = load(directory / "evaluator" / f"{seed}.json.gz")
        body = encode(answer["bodies"])
        verify_windows(answer["bodies"], answer["source_windows"], (26, 50))
        audit_counts["late_windows_rebuilt"] += len(answer["source_windows"])
        source_windows.update((rune, start, end - begin) for _, begin, end, (rune, start, _) in answer["source_windows"])
        row = {"seed": seed, "index": answer["index"], "edit": answer["edit"], "tickets": {}}
        wires = []
        for arm, label in answer["arms"].items():
            stem = f"{seed}-{arm}"
            packet = load(directory / f"{stem}.input.json.gz")
            wires.append(packet["wire"])
            audit = load(directory / f"{stem}.audit.json")
            audit_counts.update(audit["counts"])
            seal_path = directory / f"{stem}.veto.sealed.json.gz"
            assert audit["veto_seal"] == file_pin(seal_path)
            ledger = load(seal_path)
            base = load(directory / f"{stem}.bank.sealed.json.gz")["outcome"]
            vetoed = ledger["outcome"]
            target = base["forecast"]
            surviving = [] if vetoed is None else vetoed["forecast"]
            grade_base, grade_veto = metrics(target, body), metrics(surviving, body)
            witness = [] if vetoed is None else vetoed["witness"]
            unclosed = [] if vetoed is None else vetoed["unclosed"]
            rejected = base["state"] in {"empty-prefix", "empty-full"}
            qualified = (grade_veto["correct"] >= 6 and grade_veto["correct_after_40"] > 0) if label == "correct" else (
                rejected or bool(target and (witness or unclosed)))
            qualified &= grade_veto["wrong"] == 0
            assert grade_veto["wrong"] == 0
            if label == "correct":
                assert grade_base["wrong"] == 0
            counts[f"{label}_qualified"] += qualified
            status_counts = Counter(m["proof"]["membership"] for m in (vetoed or {}).get("records", []))
            row["tickets"][label] = {"stem": stem, "qualified": qualified, "rejected": rejected,
                "bank_state": base["state"], "selected": base["selected"],
                "bank": grade_base, "veto": grade_veto,
                "witnessed_vetoes": metrics(witness, body), "unclosed_vetoes": metrics(unclosed, body),
                "neighbors_checked": (vetoed or {}).get("prefix_checked", 0), "neighbor_status": status_counts,
                "bank_cpu_seconds": ledger["bank_cpu_seconds"], "total_cpu_seconds": ledger["total_cpu_before_seal"],
                "cpu_cutoff": ledger["cpu_cutoff"], "audit_cpu_seconds": audit["cpu_seconds"], "seal": file_pin(seal_path)}
            displayed[stem] = {"arm": label, "bank": spans(target), "veto": spans(surviving)}
            crib = tuple(row[:WIDTH] for row in body)
            if label == "wrong" and base["selected"] == answer["index"] and vetoed is not None:
                arm_bank = packet["bank"]
                wrong = tuple(tuple(row) for row in arm_bank[answer["index"]])
                truth_edits = [edit for edit, candidate in neighbours(wrong, tuple(range(13, 18))) if candidate == crib]
                assert len(truth_edits) == 1
                record = next((item for item in vetoed["records"] if item["schedule"] == answer["schedule"]
                               and item["edit"] == list(truth_edits[0])), None)
                row["tickets"][label]["true_neighbor"] = record["proof"]["membership"] if record else "not reached"
        assert wires[0] == wires[1]
        assert replay(tuple(row[:WIDTH] for row in body), wires[0], answer["deck"], menu()[answer["schedule"]]) == list(map(list, body))
        audit_counts["planted_cells_replayed"] += sum(map(len, body))
        rows.append(row)
    save(directory / "selected_outputs.json", displayed)
    audit_counts["distinct_late_windows"] = len(source_windows)
    return {"rows": rows, "qualified": counts, "audit": audit_counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "audit", "archive"))
    parser.add_argument("--directory", type=Path, default=PRIMARY)
    parser.add_argument("--stem")
    parser.add_argument("--output", type=Path, default=RESULT / "primary.json")
    args = parser.parse_args()
    expire_at(0)
    if args.stage == "audit":
        audit_ticket(args.directory, args.stem)
        return
    if args.stage == "archive":
        path = BULK / "archive"
        truth = load(path / "answers.private.json.gz")
        opening = load(path / "regenerated-bank.json.gz")["entries"][truth["chosen"]["bank_index"]]["opening"]
        summary, seal = load(RESULT / "archive.json"), path / "veto.sealed.json.gz"
        assert summary["seal"] == file_pin(seal)
        counts, began = Counter(), cpu()
        audit_veto(encode(opening), truth["wire"], load(seal), dense(summary["target"]), counts, (24,))
        save(RESULT / "archive_replay.json", {"counts": counts, "cpu_seconds": cpu() - began})
        return
    audit_cohort(args.directory, SEEDS, args.output)


def audit_cohort(directory, seeds, output):
    stems = [f"{seed}-{arm}" for seed in seeds for arm in "ab"
             if not (directory / f"{seed}.unavailable.json").exists()]
    for stem in stems:
        assert (directory / f"{stem}.veto.sealed.json.gz").exists()

    def call(stem):
        if not (directory / f"{stem}.audit.json").exists():
            command = [sys.executable, "-B", __file__, "audit", "--directory", str(directory), "--stem", stem]
            subprocess.run(command, check=True)
        print(f"{stem} replayed", flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(call, stems))
    save(output, grade(directory, seeds))


if __name__ == "__main__":
    main()
