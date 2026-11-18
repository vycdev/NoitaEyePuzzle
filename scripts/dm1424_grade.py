"""Apply the unchanged 1419 selectors to independently replayed certificates."""
import math
import os

from dm1424_packets import sha_payload, verify
from dm1424_runtime import WORK, load


def native_path(tag, suffix=""):
    return WORK / "runs" / f"{tag}.json{suffix}"


def json_lines(path):
    import json
    if path.exists():
        with path.open() as stream:
            for line in stream:
                yield json.loads(line)


def use_rules():
    # The historical rules are reused verbatim. Redirect their read-only model
    # lookup to the verified copies, and cancel their task-local temp defaults.
    env = {key: os.environ.get(key) for key in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME")}
    import sf1419_common as rules
    for key, value in env.items():
        os.environ[key] = value
    rules.ASSETS = WORK / "assets"
    return rules


def grade(tag, p, truth):
    n = load(native_path(tag))
    metadata = list(json_lines(native_path(tag, ".certificates.jsonl")))
    retained = list(json_lines(native_path(tag, ".texts.jsonl")))
    count = n["distinct_texts"]
    assert len(retained) == min(1000, count) and len(metadata) == count
    assert [r["rank"] for r in metadata] == list(range(1, count+1))
    assert len({r["text_sha256"] for r in metadata}) == count
    ranked = sorted(metadata, key=lambda r: -r["S"])
    assert [r["rank"] for r in retained] == [r["rank"] for r in ranked[:1000]]
    original = verify(truth, p) if truth is not None else None

    def summary(witness, entry):
        verified = verify(witness, p)
        assert sha_payload(verified) == entry["text_sha256"]
        differences = (None if original is None else
                       [i for i, (a, b) in enumerate(zip(verified, original, strict=True)) if a != b])
        correct = None if differences is None else len(original)-len(differences)
        return dict(status="return", discovery_rank=entry["rank"], text_sha256=entry["text_sha256"],
                    score4=entry["old4"], score5=entry["S"], correct=correct,
                    equivalent_differences=differences, legal_reencrypted_messages=9,
                    passes=correct is not None and correct >= 1007)

    decision = dict.fromkeys(("R2", "C1"))
    first = None
    diagnose = None
    retained_correct = []
    if metadata:
        rules = use_rules()
        candidates = list(rules.with_meta(metadata, {r["rank"]: r for r in retained}))
        for record in retained:
            verified = verify(record["witness"], p)
            assert sha_payload(verified) == metadata[record["rank"]-1]["text_sha256"]
            if original is not None:
                retained_correct.append(sum(a == b for a, b in zip(verified, original, strict=True)))
        texts = rules.np.array([list(rules.flat(r["witness"])) for r in retained], dtype=rules.np.uint8)
        scoring = dict(p, S_path=WORK / "assets" / f"S_{p['language']}.bin",
                       lm_path=WORK / "assets" / f"lm_{p['language']}.bin")
        for order, key in ((4, "old4"), (5, "S")):
            recomputed = rules.bp_score(texts, scoring, order)
            assert all(math.isclose(float(value), row[key], rel_tol=0, abs_tol=1e-10)
                       for value, row in zip(recomputed, ranked[:1000], strict=True))
        choices, diagnose = rules.decide(candidates, p, first=False)
        for rule in decision:
            c = choices[rule]
            if c is not None:
                assert c != rules.UNAVAILABLE
                decision[rule] = summary(c.witness, metadata[c.rank-1])
        first = summary(load(native_path(tag, ".first.json")), metadata[0])
    else:
        assert not native_path(tag, ".first.json").exists()
    for rule, value in decision.items():
        if value is None:
            decision[rule] = dict(status="abstain", correct=None, passes=False)
    return dict(first=first, selected=decision, consensus=diagnose,
                best_retained_correct=max(retained_correct, default=None),
                retained_at_98=sum(correct >= 1007 for correct in retained_correct),
                readable_floor_certificates=sum(row["old4"] >= -2.46 for row in metadata))
