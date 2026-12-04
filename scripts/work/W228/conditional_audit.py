"""Independent median/rank replay and first/last phase-shuffle regeneration."""

from collections import Counter
from fractions import Fraction
from pathlib import Path
from random import Random
import hashlib
import json
import time

from dose_audit import fit_counts, occupied
from replay import BULK, RESULTS, ROOT, audit_anchors, audit_encryption, corpus, read, replay_accuracy, sha, utc
from spectral_roles import infer
from spectrum_audit import verify_spectral


def independently_shuffle(packet, language, key, iteration):
    seed = f"W228|20261204023900|conditional-blind|{language}|{key}|reference|{iteration}"
    rng = Random(seed)
    cipher = []
    for body in packet["bodies"]:
        indices = [[i for i in range(1, len(body) - 1) if i % 8 == residue] for residue in range(8)]
        labels = [[body[i] for i in slots] for slots in indices]
        for _ in range(4096):
            trial = body[:]
            for slots, items in zip(indices, labels):
                for i, glyph in zip(slots, rng.sample(items, k=len(items))):
                    trial[i] = glyph
            if all(a != b for a, b in zip(trial[:-1], trial[1:])):
                break
        else:
            raise AssertionError("Independent conditional shuffle capped")
        assert trial[0] == body[0] and trial[-1] == body[-1]
        cipher.append(trial)
    assert occupied(packet["bodies"]) == occupied(cipher)
    return {**packet, "bodies": cipher}


def replay_rank(variants):
    assert len(variants) == 40
    columns = variants[0].keys()
    assert all(row.keys() == columns for row in variants)
    if not columns:
        return {}, [], None, None
    centers = {}
    for period in columns:
        sorted_values = sorted(Fraction(row[period]) for row in variants)
        centers[period] = (sorted_values[19] + sorted_values[20]) / 2
    raw = [(Fraction(value) - centers[period], int(period)) for period, value in variants[0].items()]
    peak = max(value for value, _ in raw)
    winners = sorted(period for value, period in raw if value == peak)
    tail = sum(any(Fraction(value) >= peak + centers[period] for period, value in row.items())
               for row in variants)
    return {period: str(value) for period, value in centers.items()}, winners, str(peak), tail


def run():
    began, clock = utc(), time.perf_counter()
    summary = read(RESULTS / "CONDITIONAL.json")
    counts = Counter()
    names = read(BULK / "development_generation.json")["runes"] + read(BULK / "blind_generation.json")["runes"]
    for lang, name, number in (("EN", "english", 5186), ("FI", "finnish", 7000)):
        seal = read(RESULTS / f"CONDITIONAL_{lang}_SEAL.json")
        for filename, digest in seal["predictors"].items():
            assert sha(Path(__file__).parent / filename) == digest
        expectations = {**seal["generation"], "predictions": seal["predictions"]}
        data = {}
        for part in ("inputs", "answers", "predictions"):
            path = BULK / f"conditional_{lang}_{part}.json"
            assert sha(path) == expectations[part]
            data[part] = read(path)
        text = corpus(ROOT / f"data/reference_texts/kalevala_{name}_pg{number}.txt", lang, names)
        for key, packet in data["inputs"].items():
            truth, verdict = (data[item][key] for item in ("answers", "predictions"))
            saved = summary["cases"][lang][key]
            period = truth["period"]
            if packet is not None:
                counts["stream_characters"] += audit_encryption(
                    packet, {**truth, "source": truth["retained_source"], "bodies": truth["bodies"][:99]}, text,
                )
                audit_anchors(packet, {**truth, "source": truth["retained_source"]})
            observed = verdict.get("observed")
            at_true = observed.get(str(period)) if observed else None
            acc = (replay_accuracy(packet, {**truth, "source": truth["retained_source"]}, at_true)
                   if at_true and "phases" in at_true else None)
            assert saved["ba"] == (acc["mean"] if acc else None)
            assert saved["ba70"] == (acc is not None and Fraction(acc["mean"]) >= Fraction(7, 10))
            if "issue" in verdict:
                assert saved["issue"] == verdict["issue"]
                counts["incomplete"] += 1
                continue
            medians, winners, peak, tail = replay_rank(verdict["variants"])
            assert (medians, winners, peak, tail) == tuple(
                verdict[name] for name in ("medians", "winners", "centered_maximum", "tail_count")
            )
            assert len(verdict["reference_hashes"]) == 39
            assert saved["winners"] == winners and saved["tail_count"] == tail
            assert saved["flags"] == (len(winners) == 1 and tail is not None and tail <= 2)
            assert saved["credit"] == (truth["arm"] == "phase" and winners == [period] and
                                       tail is not None and tail <= 2 and saved["ba70"])
            counts["rank_replays"] += 1
            counts["reference_hashes"] += len(verdict["reference_hashes"])
            for p, fit in observed.items():
                fit_counts(packet, int(p), fit)
            if key not in ("N001", "N002"):
                continue
            for index in (1, 39):
                surrogate = independently_shuffle(packet, lang, key, index)
                digest = hashlib.sha256(b"".join(map(bytes, surrogate["bodies"]))).hexdigest()
                assert digest == verdict["reference_hashes"][index - 1]
                prediction = infer(surrogate)
                values = {}
                for p, fit in prediction.items():
                    fit_counts(surrogate, int(p), fit)
                    svds, _ = verify_spectral(surrogate, int(p), fit, True)
                    counts["direct_svd"] += svds
                    if fit["eligible"] >= 12:
                        values[p] = fit["score"]
                assert values == verdict["variants"][index]
                counts["reference_regenerations"] += 1
    receipt = {"start_utc": began, "end_utc": utc(), "seconds": time.perf_counter() - clock,
               "independent_script_sha256": sha(Path(__file__)), "counts": dict(counts)}
    with (RESULTS / "CONDITIONAL_REPLAY.json").open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    print(receipt, flush=True)


if __name__ == "__main__":
    run()
