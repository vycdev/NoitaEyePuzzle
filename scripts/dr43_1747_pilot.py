"""Freeze the development rule, seal worker outputs, then grade the practice deck runs."""
from itertools import chain
import sys

import dr43_1747_runtime as rt
from dr43_1747_filter import AWAKE_PER_RUNG, CPU_PER_RUNG, LADDER, member, signature
from fm1577_common import encrypt
from nj1606_common import replay

FINAL = "m43-opened-en0-600"
INITIAL = FINAL + "-initial"
BRACKET_EN = "opened-en0-600"
GRADED_EN = "sealed-en0-720"
BRACKET_FI = "opened-fi0-600"
SHUFFLE = FINAL + "-shuffle"
READ_CASES = (FINAL, INITIAL, BRACKET_EN)
ORDER = (*READ_CASES, GRADED_EN, BRACKET_FI, SHUFFLE)
RULE = rt.OUT / "PILOT_RULE.json"
START = rt.OUT / "STAGE2_START.json"


def dependencies():
    return [rt.ROOT / "scripts" / f"dr43_1747_{suffix}" for suffix in (
        "runtime.py", "exec.py", "precheck.py", "exactness.py", "rows.cpp", "filter.py", "pilot.py")]


def register():
    rt.m43.begin(2)
    pre = rt.read(rt.OUT / "STAGE0.json")
    ex = rt.read(rt.OUT / "STAGE1.json")
    assert pre["status"] == ex["status"] == "PASS"
    data = dict(status="FROZEN_BEFORE_DEFERROW_PILOT_OUTPUTS",
        references=dict(m43=pre["m43"], joint_revision=pre["joint_revision"],
                        exactness=ex["exactness"], native=ex["native"]),
        code=list(map(rt.pin, dependencies())), framing="L1249", cards=43,
        case_order=ORDER, eligible_read_cases=READ_CASES,
        cases={tag: {name: pre["inputs"][tag][name] for name in ("packet", "proposal")}
               for tag in ORDER},
        target_denominator="The 11 prior JOINTROW43 target flags graded only after seal. Include "
                           "the named 1726 Finnish archive only for its two rows in that denominator. "
                           "Only the three originally unread English runs count as the read arm.",
        selector="Two emissions of the same glyph assigned different incumbent reset origins, "
                 "or two different glyphs assigned the same origin, define a conflict scope "
                 "over all variable actions on their backward paths. Prefer a minimum scope "
                 "cover of size at most six, breaking ties by the following preference. The "
                 "preference picks rare, uncovered-conflict, rare, blocked-path, uncovered-conflict, "
                 "rare, then remaining rare. Rare means fewest supplied transitions; break ties by "
                 "presence during incumbent hidden replay, greatest blocked-path weight, greatest "
                 "hidden count, then index. A conflict's residual weight is multiplicity times "
                 "floor(128/scope-size). Backtrace each first blocked glyph at most 16 positions, "
                 "weighted by recency and doubled if the incumbent changes the cyclic pull. "
                 "With no cover through six use the preference directly. Use every prefix of the "
                 "chosen list at the frozen k values. The incumbent q is only a branch hint.",
        filtering="Full legal action catalogue for each selected letter. Fix other moves to the "
                  "archived incumbent. Keep one shared unknown reset bijection and independent "
                  "per-time card-position sets. Alternate forward/backward read, card-support, "
                  "bijection and row-arc constraints. At forced events remove all rows without "
                  "an admissible before-after edge for every glyph. No scores or language model. "
                  "Exact completion branches on reset positions or row images; small row sets "
                  "can branch directly. Take the first legal unconditional physical replay.",
        schedule=dict(k=LADDER, cpu_seconds_per_rung=CPU_PER_RUNG,
            awake_seconds_per_guarded_rung=AWAKE_PER_RUNG, shuffle_prefix_control_cpu_s=20,
            max_native_cpu_s_per_plant=CPU_PER_RUNG*len(LADDER),
            max_native_cpu_s_matched_shuffle=(CPU_PER_RUNG+20)*len(LADDER),
            child_footprint_bytes=5 << 30, workers=1),
        shuffle="Prove no legal key within each fixed-row rung. Compare full and prefix-only "
                "sets for the same selected letters, fixed moves and unspecified resets. "
                "Reproduce each prefix set independently from truncated ciphertext. A nonempty "
                "strict reduction is beyond-prefix separation. An empty set from contradiction "
                "contains no separated winner. Treat a search cap as unknown, and disclose whether "
                "the prefix-only baseline was already empty.",
        gate="At least six of 11 target instances must be selected and survive in a completed "
             "filtered set of at most 64 on at least one rung without a proof of global "
             "infeasibility. At least one eligible English case must have a legal exact all-nine "
             "re-encryption with at least 1007/1027 planted letters and every residual certified. "
             "The shuffle must be keyless and show no beyond-prefix separation at each rung.")
    p, s = (rt.read(rt.at(data["cases"][x]["packet"])) for x in (FINAL, SHUFFLE))
    assert p["crib"] == s["crib"] and p["sites"] == s["sites"]
    assert all(z is None or c == d for z, c, d in zip(chain.from_iterable(p["crib"]),
                     chain.from_iterable(p["ciphertext"]), chain.from_iterable(s["ciphertext"]), strict=True))
    assert data["cases"][FINAL]["proposal"] == data["cases"][SHUFFLE]["proposal"]
    rt.write(RULE, data)
    rt.ladder.publish([RULE, *dependencies(), *(rt.OUT / name for name in (
        "START.json", "STAGE0_START.json", "STAGE0.json", "STAGE1_START.json", "STAGE1.json",
        "EXACTNESS.json", "STAGE2_START.json"))], "Freeze the DEFERROW43 practice pilot before grading")


def published(path):
    remote = rt.ladder.git("ls-remote", "origin", "refs/heads/main").stdout.decode().split()[0]
    if rt.ladder.git("cat-file", "-e", remote, check=False).returncode:
        rt.ladder.git("fetch", "--no-tags", "origin", "main")
    rt.ladder.match_commit(remote, path)
    revision = rt.ladder.git("log", "-1", "--format=%H", remote, "--",
                             path.relative_to(rt.ROOT)).stdout.decode().strip()
    assert revision
    return revision


def run_rungs(tag, packet, proposal, end, control="plant"):
    output = {}
    for k in LADDER:
        path = rt.RUNS / f"{tag}.k{k}.json"
        timing = rt.launch("filter", (packet, proposal, path, k, control), f"{tag}-k{k}",
                           AWAKE_PER_RUNG, end)
        output[k] = dict(timing=timing, output=rt.pin(path) if rt.ladder.good(timing) else None)
    return output


def score():
    rule = rt.read(RULE)
    end = rt.read(START)["deadline_awake"]
    revision = published(RULE)
    for spec in rule["code"]:
        rt.verify(spec)
    recorded = {}
    for tag in rule["case_order"]:
        paths = [rt.at(rule["cases"][tag][name]) for name in ("packet", "proposal")]
        recorded[tag] = run_rungs(tag, *paths, end, control="shuffle" if tag == SHUFFLE else "plant")
        rt.write(rt.WORK / "pilot-progress.json", dict(revision=revision, cases=recorded))
    return rt.m43.checkpoint("PILOT_SEAL", status="LOCAL_OUTPUTS_SEALED_BEFORE_ANSWER_GRADING",
                             revision=revision, cases=recorded)


def answer_spec(tag):
    from c43_1735_inputs import old

    if tag in (FINAL, INITIAL):
        return rt.read(rt.M43.with_name("OPENED_INPUTS.json"))["answer_commitments"][FINAL]
    return old(tag)[2]


def classify(raw):
    if raw is None:
        return dict(status="WORKER_STOPPED", open=[], initial={}, prefix={}, full={})
    prefix, full = raw.get("prefix", {}), raw.get("full", {})
    counts = lambda phase: {x: row["count"] for x, row in phase.get("domains", {}).items()}
    return dict(status=raw["status"], open=raw["opened"], initial=raw.get("initial", {}),
                prefix=counts(prefix), full=counts(full), prefix_status=prefix.get("status"),
                full_status=full.get("status"), prefix_location=prefix.get("location"),
                full_location=full.get("location"), native_cpu_s=raw["native_cpu_s"],
                nodes=raw.get("nodes"), sweeps=raw.get("sweeps"), selector=raw.get("choice_evidence"))


def grade_key(packet, planted, spec):
    recovered = rt.read(rt.at(spec))
    actual = replay(packet, recovered, "L1249")
    truth_replay = replay(packet, planted, "L1249")
    same = (encrypt(recovered["plaintext"], recovered["q"], recovered["T"], packet["sites"])
            == encrypt(planted["plaintext"], planted["q"], planted["T"], packet["sites"])
            == packet["ciphertext"])
    assert actual == truth_replay == dict(decoded=True, forward=True, reverse=True,
                                         letters=1027, messages=9) and same
    residuals = [[j+1, i] for j, (body, ref) in enumerate(zip(recovered["plaintext"],
                 planted["plaintext"], strict=True)) for i, (a, b) in enumerate(zip(body, ref, strict=True))
                 if a != b]
    return dict(correct=1027-len(residuals), certifies_all=same, residual_positions=residuals,
                key=spec, qualifying=len(residuals) <= 20)


def grade_plant(tag, packet, incumbent, targets, rung_specs):
    from c43_1735_inputs import read_answer

    cases, candidates = {}, {str(x): [] for x in targets}
    with read_answer(answer_spec(tag)) as truth:
        fixed_used = {x for text in truth["plaintext"] for x in text[:-1]}
        wrong = {x for x in fixed_used if incumbent["T"][x] != truth["T"][x]}
        for k, run in rung_specs.items():
            raw = rt.read(rt.at(run["output"])) if run["output"] else None
            summary = classify(raw) | dict(cpu_s=run["timing"]["cpu_seconds"],
                        awake_s=run["timing"]["awake_seconds"],
                        wrong_used_rows_fixed=sorted(wrong - set(raw["opened"] if raw else [])))
            for letter, appearances in candidates.items():
                prefix = raw.get("prefix", {}).get("domains", {}).get(letter) if raw else None
                full = raw.get("full", {}).get("domains", {}).get(letter) if raw else None
                if full is not None:
                    code = signature(truth["T"][int(letter)])
                    keep = member(full, code)
                    infeasible = raw["status"] in ("EMPTY", "COMPLETE", "PREFIX_EMPTY")
                    appearances.append(dict(k=int(k), prefix_size=prefix["count"],
                        in_prefix=member(prefix, code), filtered_size=full["count"],
                        in_filtered=keep, qualifying=(keep and not infeasible and full["count"] <= 64
                                                     and raw["full"]["status"] == "OPEN")))
            if raw and raw.get("key"):
                summary["read"] = grade_key(packet, truth, raw["key"])
            cases[k] = summary
        assert set(targets).issubset(wrong), (tag, targets, wrong)
    return dict(supplied=sum(x is not None for x in chain.from_iterable(packet["crib"])),
                total_cpu_s=sum(r["cpu_s"] for r in cases.values()), rungs=cases,
                targets=candidates, qualified_rows=sum(any(x["qualifying"] for x in values)
                                                       for values in candidates.values()),
                qualifying_read=any(row.get("read", {}).get("qualifying") for row in cases.values()))


def grade_shuffle(rung_specs):
    rungs = {}
    for k, run in rung_specs.items():
        raw = rt.read(rt.at(run["output"])) if run["output"] else None
        summary = classify(raw) | dict(cpu_s=run["timing"]["cpu_seconds"],
                                       awake_s=run["timing"]["awake_seconds"])
        changes = []
        for x, size in summary["full"].items():
            assert size <= summary["prefix"][x]
            if size and size < summary["prefix"][x]:
                changes.append(x)
        independent = raw.get("prefix_only_replay", {}) if raw else {}
        rungs[k] = summary | dict(nonempty_reductions=changes,
             keyless=summary["status"] in ("EMPTY", "COMPLETE", "PREFIX_EMPTY"),
             separate_prefix_baseline=independent.get("status") == summary.get("prefix_status")
                                      and independent.get("status") in ("OPEN", "EMPTY"))
    return dict(rungs=rungs, total_cpu_s=sum(r["cpu_s"] for r in rungs.values()),
                pass_control=all(row["keyless"] and row["separate_prefix_baseline"]
                                 and not row["nonempty_reductions"] for row in rungs.values()))


def grade():
    seal = rt.read(rt.OUT / "PILOT_SEAL.json")
    rule = rt.read(RULE)
    assert seal["status"] == "LOCAL_OUTPUTS_SEALED_BEFORE_ANSWER_GRADING"
    assert set(seal["cases"]) == set(rule["cases"])
    assert seal["revision"] == published(RULE)
    previous = rt.read(rt.JOINT / "STAGE1.json")["cases"]
    cases = {}
    for tag in rule["case_order"]:
        if tag == SHUFFLE:
            continue
        packet, incumbent = [rt.read(rt.at(rule["cases"][tag][kind])) for kind in ("packet", "proposal")]
        targets = [row["letter"] for row in previous[tag]["ranks"] if row["target"]]
        cases[tag] = grade_plant(tag, packet, incumbent, targets, seal["cases"][tag])
    missing = sum(len(row["targets"]) for row in cases.values())
    assert missing == 11
    kept = sum(row["qualified_rows"] for row in cases.values())
    reads = [tag for tag in READ_CASES if cases[tag]["qualifying_read"]]
    shuffle = grade_shuffle(seal["cases"][SHUFFLE])
    passed = kept >= 6 and bool(reads) and shuffle["pass_control"]
    return rt.m43.checkpoint("STAGE2", status="PASS" if passed else "PILOT_GATE_FAILED",
                             missing_rows=missing, qualified_rows=kept, eligible_reads=reads,
                             cases=cases, shuffle=shuffle, rule_revision=seal["revision"])


if __name__ == "__main__":
    rt.setup()
    actions = dict(register=register, score=score, grade=grade)
    for command in sys.argv[1:]:
        actions[command]()
