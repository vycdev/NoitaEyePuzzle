"""Grade the frozen R2 and C1 choices by independent synthetic puzzle replay."""
import ast
import hashlib
import math
from pathlib import Path

from lb1394_common import select_r2
from se1468_runtime import lines, native_path
from se1468_packets import ASSETS, replay
from se1468_runtime import load, pin, verify

FLOOR = -2.46
MARGIN = .00533242767891994
MINIMUM = 1007
GUARD = Path("results/guard38_1404_20261118/SELECTION.json")
BASELINE = Path("results/lazy43_1435_20261118/FREEZE.json")


def definitions(path, names, scope):
    tree = ast.parse(Path(path).read_bytes(), path)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in selected} == names
    exec(compile(ast.Module(body=selected, type_ignores=[]), path, "exec"), scope)
    return scope


def rules_pin():
    old = load(BASELINE)
    code = [verify(spec) for spec in old["selector_code"]
            if Path(spec["path"]).name in ("bp1400_run.py", "mc1383_run.py", "gd1404_guard.py")]
    threshold = verify(load(GUARD)["thresholds"])
    return dict(code=code, thresholds=threshold, floor=FLOOR, r0_margin=MARGIN,
                worst_message=load(threshold["path"])["cutoffs"]["worst_message"],
                R2="Frozen top 20 by S, medoid within 2% of each, order-4 floor -2.46.",
                C1="R2 first, then R0 with the packet-language worst-message guard.",
                source=pin(BASELINE))


def grade(tag, packet, truth, budget, native, rule):
    eligible = [row for row in lines(native_path(tag, ".certificates.jsonl"))
                if row["seconds"] <= budget]
    d = dict(R2=None, C1=None, C1_source=None, readable=0, eligible_distinct=len(eligible),
             best_retained_correct=None, retained_at_98=0)
    if not eligible:
        return d
    import numpy as np

    ranked = sorted(eligible, key=lambda row: (-row["S"], row["rank"]))
    all_witnesses = lines(native_path(tag, ".texts.jsonl"))
    witnesses = {row["rank"]: row for row in all_witnesses}
    checked = [row for row in ranked[:1000] if row["rank"] in witnesses]
    assert [row["rank"] for row in checked[:20]] == [row["rank"] for row in ranked[:20]]
    q = replay(packet, truth) if truth is not None else None
    buffers, summaries = [], {}
    for meta in checked:
        row = witnesses[meta["rank"]]
        assert meta["seconds"] == row["seconds"]
        decoded = replay(packet, row["witness"])
        assert hashlib.sha256(decoded).hexdigest() == meta["text_sha256"]
        residuals = None if q is None else [
            i for i, (left, right) in enumerate(zip(decoded, q, strict=True)) if left != right]
        summaries[meta["rank"]] = dict(
            rank=meta["rank"], text_sha256=meta["text_sha256"],
            old4=meta["old4"], S=meta["S"], seconds=meta["seconds"],
            correct=None if residuals is None else len(q)-len(residuals),
            equivalent_differences=residuals, reencrypted_messages=len(packet["ciphertext"]))
        buffers.append(decoded)
    texts = np.frombuffer(b"".join(buffers), dtype=np.uint8).reshape(len(buffers), 1027)
    lms = dict(packet, S_path=ASSETS / f"S_{packet['language']}.bin",
               lm_path=ASSETS / f"lm_{packet['language']}.bin")
    scores = definitions("scripts/bp1400_run.py", {"scores"}, dict(np=np))["scores"]
    for order, key in ((4, "old4"), (5, "S")):
        assert all(math.isclose(float(value), row[key], rel_tol=0, abs_tol=1e-10)
                   for value, row in zip(scores(texts, lms, order), checked, strict=True))
    r2 = select_r2(list(zip(checked[:20], buffers[:20], strict=True)))
    top = ranked[0]
    r0 = None
    if top["old4"] >= FLOOR and (len(ranked) == 1 or top["S"]-ranked[1]["S"] > MARGIN):
        table = lambda lang, order: np.memmap(lms["lm_path"], dtype="<f8", mode="r")
        guard = definitions("scripts/gd1404_guard.py", {"features", "gram_indices", "allows"},
                            dict(np=np, ALPHABET=27, table=table, CANDIDATES=("worst_message",)))
        known = [[x is not None for x in row] for row in packet["crib"]]
        language = packet["language"]
        quality = guard["features"](texts[0], known, language, ("worst_message",))
        assert math.isclose(quality["four_gram"], top["old4"], rel_tol=0, abs_tol=1e-10)
        if guard["allows"]("worst_message", rule["worst_message"], quality, language, known):
            r0 = top
    r2_pick = None if r2 is None else summaries[r2["rank"]]
    c1 = r2 or r0
    if q is not None:
        exactness = [row["correct"] for row in summaries.values()]
        d.update(best_retained_correct=max(exactness), retained_at_98=sum(x >= MINIMUM for x in exactness))
    return dict(d, R2=r2_pick, C1=None if c1 is None else summaries[c1["rank"]],
                C1_source="R2" if r2 else "guarded R0" if r0 else None,
                readable=sum(row["old4"] >= FLOOR for row in eligible))


def planted_scores(packet, truth):
    """Measure the fixed order-four model and the fixed S ranking objective."""
    import numpy as np

    decoded = replay(packet, truth)
    sample = np.frombuffer(decoded, dtype=np.uint8).reshape(1, -1)
    language = packet["language"]
    lm_path, S_path = (ASSETS / f"{stem}_{language}.bin" for stem in ("lm", "S"))
    lms = dict(packet, lm_path=lm_path, S_path=S_path)
    evaluate = definitions("scripts/bp1400_run.py", {"scores"}, dict(np=np))["scores"]
    entire = dict(lms, crib=[[None] * len(body) for body in packet["crib"]])
    table = lambda lang, order: np.memmap(lm_path, dtype="<f8", mode="r")
    guard = definitions("scripts/gd1404_guard.py", {"features", "gram_indices"},
                        dict(np=np, ALPHABET=27, table=table, CANDIDATES=("worst_message",)))
    known = [[x is not None for x in row] for row in packet["crib"]]
    quality = guard["features"](sample[0], known, language)
    old4 = float(evaluate(sample, lms, 4)[0])
    assert math.isclose(quality["four_gram"], old4, abs_tol=1e-10, rel_tol=0)
    return dict(S=float(evaluate(sample, lms, 5)[0]), old4=old4,
                old4_whole=float(evaluate(sample, entire, 4)[0]),
                worst_message=quality["worst_message"], text_sha256=hashlib.sha256(decoded).hexdigest())


def incumbent(tag, seconds, truth_score):
    eligible = [row for row in lines(native_path(tag, ".certificates.jsonl")) if row["seconds"] <= seconds]
    top = max(eligible, key=lambda row: (row["S"], -row["rank"]), default=None)
    if truth_score is None:
        return dict(top=top)
    delta = None if top is None else truth_score["S"] - top["S"]
    if delta is None or delta > 1e-10:
        ordering = "planted higher" if top is not None else "no legal incumbent"
    elif delta < -1e-10:
        ordering = "incumbent higher"
    else:
        ordering = "tie"
    return dict(top=top, planted_minus_top_S=delta, ordering=ordering,
                exact_planted_certificate=any(row["text_sha256"] == truth_score["text_sha256"] for row in eligible))


def failure(selected, comparison, truth_score):
    """Apply the frozen REPAIRGUIDE distinction and identify C1's separate vetoes."""
    if truth_score["old4"] < FLOOR:
        return "score-limited: planted text below the C1 order-four floor"
    if comparison["ordering"] == "incumbent higher":
        return "score-limited: a legal incumbent ranks above the planted text"
    if comparison["exact_planted_certificate"] or selected["retained_at_98"]:
        return "score-limited: C1 rejected or passed over a qualifying certificate"
    if comparison["ordering"] == "tie":
        return "unresolved score tie; search found no qualifying retained certificate"
    return "search-limited: known feasible planted filling beats the best legal incumbent or no incumbent was found"
