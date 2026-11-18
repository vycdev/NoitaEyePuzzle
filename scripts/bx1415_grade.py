"""Grade every bounded practice certificate with the frozen Noita puzzle rules."""

from functools import lru_cache
import hashlib
import itertools
from itertools import islice, zip_longest
import json

import numpy as np

from bx1415_run import FLOOR, MARGIN, WORK, certificate, extract, legal, out, pin, require, write
from bx1415_checks import GUARD_PINS
from lb1394_common import load

ALPHABET = 27
CANDIDATES = ("worst_message",)
extract("mc1383_run.py", {"applyrule"}, globals())
extract("bp1400_run.py", {"flat", "matrix", "scores", "verify_batch"}, globals())
extract("gd1404_guard.py", {"gram_indices", "features", "allows"}, globals())


@lru_cache(maxsize=4)
def table(language, order):
    stem = {4: "lm", 5: "S"}[order]
    return np.memmap(WORK / f"assets/{stem}_{language}.bin", dtype="<f8", mode="r")


class Unrestricted:
    def __contains__(self, row):
        # verify_batch checks the complete L1249 legality rule separately.
        return True


def records(path):
    if path.exists():
        with path.open() as stream:
            for row in stream:
                yield json.loads(row)


def digest(text):
    return hashlib.sha256(text).hexdigest()


def grade(label, packet, answer, domains, cap, native):
    language = packet["language"]
    n, a = packet["n"], packet["a"]
    count = sum(map(len, packet["ciphertext"]))
    p = dict(packet, q=[-1] * n, T=[[-1] * n] * a,
             lm_path=WORK / f"assets/lm_{language}.bin", S_path=WORK / f"assets/S_{language}.bin")
    if answer is not None:
        require(certificate(packet, answer["key"], answer["plaintext"]), "plant replay failed")
    wanted = None if answer is None else np.frombuffer(flat(answer), dtype=np.uint8)
    allowed = [Unrestricted() if domain is None else set(domain) for domain in domains]
    metadata_path = out(label, ".certificates.jsonl")
    witnesses_path = out(label, ".alltexts.jsonl")
    grade_path = out(label, ".certificate_grades.jsonl")
    pairs = zip_longest(records(metadata_path), records(witnesses_path))
    eligible_text, eligible_meta, eligible_correct = [], [], []
    seen_count = 0
    after_cap = 0
    with grade_path.open("w") as stream:
        while batch := list(islice(pairs, 256)):
            require(all(row and wrapped for row, wrapped in batch), "certificate streams disagree")
            witnesses = [wrapped["witness"] for _, wrapped in batch]
            verify_batch(witnesses, p, allowed)
            texts = matrix(witnesses, p)
            score4 = scores(texts, p, 4)
            correctness = None if wanted is None else np.count_nonzero(texts == wanted, axis=1)
            for i, (row, witness) in enumerate(zip((row for row, _ in batch), witnesses, strict=True)):
                seen_count += 1
                text = texts[i].tobytes()
                require(row["rank"] == seen_count and row["text_sha256"] == digest(text),
                        "certificate rank or plaintext hash disagrees")
                require(abs(row["old4"] - score4[i]) < 1e-9 and
                        abs(row["S"] - witness["S_unknown_mean"]) < 1e-9,
                        "certificate scores disagree")
                correct = None if correctness is None else int(correctness[i])
                within = row["seconds"] <= cap
                stream.write(json.dumps(dict(rank=row["rank"], seconds=row["seconds"],
                                             text_sha256=row["text_sha256"], correct=correct,
                                             exact_reencryption=True,
                                             all_differences_equivalent=answer is not None,
                                             within_cutoff=within)) + "\n")
                if within:
                    eligible_text.append(text)
                    eligible_meta.append(row)
                    if correct is not None:
                        eligible_correct.append(correct)
                else:
                    after_cap += 1
    require(native["distinct_texts"] == native["certified_completions"] == seen_count,
            f"{label}: native counts disagree with all certificate records")
    texts = np.frombuffer(b"".join(eligible_text), dtype=np.uint8).reshape(-1, count)
    old4 = np.array([row["old4"] for row in eligible_meta])
    score5 = np.array([row["S"] for row in eligible_meta])
    r2 = applyrule("R2", texts, score5, old4)
    r0 = applyrule("R0", texts, score5, old4)
    known = [[x is not None for x in crib] for crib in packet["crib"]]
    guard = load(GUARD_PINS)["cutoffs"]["worst_message"]

    def selected(index):
        if index is None:
            return None
        row = eligible_meta[index]
        return dict(rank=row["rank"], text_sha256=row["text_sha256"], seconds=row["seconds"],
                    correct=eligible_correct[index] if answer is not None else None,
                    all_differences_equivalent=answer is not None, exact_reencryption=True,
                    old4=row["old4"], S=row["S"])

    r0_result = selected(r0)
    guarded_result = None
    if r0 is not None:
        quality = features(texts[r0], known, language, CANDIDATES)
        r0_result.update(worst_message=quality["worst_message"], threshold=guard[language])
        if allows("worst_message", guard, quality, language, known):
            guarded_result = r0_result
    selected_ranks = {row["rank"] for row in (selected(r2), r0_result) if row is not None}
    if selected_ranks:
        picks = {str(rank): row["witness"] for rank, row in enumerate(records(witnesses_path), 1)
                 if rank in selected_ranks}
        for witness in picks.values():
            require(certificate(packet, witness, witness["plaintext"]), "selected pull/push replay failed")
        write(out(label, ".selected.json"), picks)
    return dict(certificates=len(eligible_meta), certificates_after_cutoff=after_cap,
                total_verified=seen_count, best_correct=max(eligible_correct, default=None),
                r2=selected(r2), r0_unguarded=r0_result, r0_guarded=guarded_result,
                readable_certificates=int(np.count_nonzero(old4 >= FLOOR)),
                distinct_text_stream=pin(witnesses_path) if witnesses_path.exists() else None,
                score_stream=pin(metadata_path) if metadata_path.exists() else None,
                character_grades=pin(grade_path))
