"""Freeze and measure return-gap agreement on shared Separator16 puzzle sheets."""

from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path
from random import Random
import re
from shutil import disk_usage
from subprocess import check_output
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
import unicodedata

import numpy as np

from fm1577_common import decrypt, encrypt
from mk1961_practice import IDENTITY, Key, build_bank, encrypt as deck_encrypt
from ra1941_model import derangement, key as practice_key
from rg1970_measure import counts, exposures, mask, reference, residuals, score
from rg1970_practice import EYE, INDEPENDENT, N, ROOT, SPACE, Practice, parse, prefix_lengths, sha
from ss1942_inputs import derive, frozen_key

OUT = Path("results/sepcompat_1973_20261128")
OLD = Path("results/returngeom_1970_20261128")
LANE1 = ROOT.with_name("NoitaEyePuzzle")
PRACTICE_PLAN = Path("results/recoverafter_1941_20261127/PRACTICE_FREEZE.json")
ALT_BOOKS = {"en": "EN2", "fi": "FI1"}
LAW = "Separator16"
SEPARATOR_ARMS = ("S-A", "S-B", "S-C", "S-D")
ARMS = (*SEPARATOR_ARMS, "W4", "L1249", "N1", "S-A holdout")
GAP, FORM = 24, "exposure_weighted"
HARD_CAP = 9000


def load(path):
    return json.loads((ROOT / path).read_text())


def receipt(stage):
    return load(OUT / f"{stage}.json")


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def tick():
    elapsed = awake() - receipt("START")["start_awake"]
    if not 0 <= elapsed < HARD_CAP:
        raise TimeoutError(f"Run awake clock outside the 9,000-second budget ({elapsed:.3f})")
    return elapsed


def save(stage, **fields):
    path = ROOT / OUT / f"{stage}.json"
    assert not path.exists(), path
    tmp = ROOT / OUT / "generated" / f"{stage}.tmp"
    tmp.write_text(json.dumps({
        "utc": datetime.now(timezone.utc).isoformat(),
        "awake_seconds": tick(), "process_cpu_seconds": process_time(), **fields,
    }, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)
    print(stage, fields.get("status"), flush=True)


def begin(stage):
    save(f"{stage}_START", status="START", free_bytes=disk_usage(ROOT).free)


def git(*args):
    return check_output(["git", *args], cwd=ROOT, timeout=45, text=True).strip()


def panel_score(panel, index, exposure):
    return score(residuals(counts(panel, index), exposure, GAP, FORM, None))


def counter_check(panel, frame, index, exposure):
    hits, total = reference(panel, frame, GAP)
    np.testing.assert_array_equal(hits, counts(panel, index)[:, :GAP])
    np.testing.assert_array_equal(total, exposure[:, :GAP])
    return hits


def intake():
    begin("STAGE0")
    rule = load(OLD / "RULE.json")
    assert (rule["G"], rule["form"]) == (GAP, FORM)
    for path, digest in rule["dependencies"].items():
        assert sha(path) == digest, path
    practice = Practice()
    assert practice.source_pins == rule["sources"]
    index = mask(practice.frame)
    exposure = exposures(index)

    pin = rule["eye_pin"]
    assert pin["path"] == EYE
    assert git("rev-parse", f"{pin['prior_commit']}:{EYE}") == pin["frozen_blob"]
    assert git("rev-parse", f"HEAD:{EYE}") == pin["frozen_blob"]
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest() == pin["frozen_blob"]
    panel = parse(payload, practice.frame)
    assert prefix_lengths(panel) == practice.forks
    hits = counter_check(panel, practice.frame, index, exposure)
    eye_archive = load(OLD / "STAGE3.json")
    eye = panel_score(panel, index, exposure)
    assert eye == eye_archive["T"]
    assert hits.tolist() == eye_archive["hits"]
    assert exposure[:, :GAP].tolist() == eye_archive["exposures"]

    arm = f"shared/{LAW}"
    case = rule["seeds"]["fresh"][0]
    plain = practice.prose(case["language"], case["source_seed"])
    panel, _ = practice.packet(arm, plain, case["key_seeds"][arm], replay=True)
    counter_check(panel, practice.frame, index, exposure)
    archived_score = panel_score(panel, index, exposure)
    assert archived_score == load(OLD / "STAGE2.json")["scores"][arm][0]
    assert tick() <= 1200
    save("STAGE0", status="PASS", eye_input_reads=1, eye_pin=pin, eye_T=eye,
         fresh_panels_generated=0, independent_counters_exact=2,
         archived_sheet=dict(T=archived_score, language=case["language"],
                             source_seed=case["source_seed"], key_seed=case["key_seeds"][arm]),
         novelty=dict(files=["notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json",
                             "notes/RETURNGEOM_20261128.md"],
                      nearest="Step 1970 compared shared move laws with one conditioned bank "
                              "prior and a different gate. No exact prior comparison found."))


def seed(label):
    return int.from_bytes(sha256(f"SEPCOMPAT1973/v1/{label}".encode()).digest()[:8], "big")


def cases(arm):
    # Match prose seeds across the main arms. The independent holdout has its own set.
    phase = "holdout" if arm == "S-A holdout" else "main"
    for i in range(100 if phase == "holdout" else 200):
        yield dict(i=i, language=("en", "fi")[i % 2],
                   source_seed=seed(f"{phase}/source/{i}"),
                   key_seed=seed(f"key/{arm}/{i}"))


def alternate_sources():
    specs = load(PRACTICE_PLAN)["book_pins"]
    return {lang: dict(book=specs[tag]["id"], title=specs[tag]["title"], clone="lane1",
                       path=f"results/movefree_1956_20261127/generated/pg{specs[tag]['id']}.txt",
                       sha256=specs[tag]["raw"]["sha256"]) for lang, tag in ALT_BOOKS.items()}


def alternate_corpora(sources):
    corpora = {}
    for lang, pin in sources.items():
        path = LANE1 / pin["path"]
        raw = path.read_bytes()
        assert sha256(raw).hexdigest() == pin["sha256"], path
        book = raw.decode("utf-8-sig")
        start = book.index("*** START OF")
        end = book.index("*** END OF", start)
        book = book[book.index("\n", start) + 1:end]
        book = unicodedata.normalize("NFKD", book.lower())
        book = "".join(ch for ch in book if not unicodedata.combining(ch))
        book = re.sub("[^a-z]+", " ", book)
        tokens = [SPACE if ch == " " else ord(ch) - 97 for ch in book]
        corpora[lang] = tokens[len(tokens) // 4:3 * len(tokens) // 4]
    return corpora


def freeze():
    begin("STAGE1")
    rule = load(OLD / "RULE.json")
    assert receipt("STAGE0")["status"] == "PASS"
    sources = alternate_sources()
    corpora = alternate_corpora(sources)
    for lang, pin in sources.items():
        pin["middle_half_tokens"] = len(corpora[lang])
    dependency_paths = [
        *rule["dependencies"], OLD / "RULE.json", OLD / "STAGE2.json", OLD / "STAGE3.json",
        OUT / "STAGE0.json", PRACTICE_PLAN, "scripts/sc1973_run.py",
        "scripts/ss1942_inputs.py", "scripts/ss1942_generator.cpp",
    ]
    save("RULE", status="FROZEN_BEFORE_GENERATION", G=GAP, form=FORM,
         dependencies={str(path): sha(path) for path in dependency_paths},
         scope="Pre-exposed Eye statistic. The return statistic, frame and mask are unchanged.",
         baseline_sources=rule["sources"], alternate_sources=sources, mask=rule["mask"],
         statistic=rule["statistic"], frame=rule["frame"],
         arms={
             "S-A": "Step 1970 shared Separator16 including universal no-double conditioning.",
             "S-B": "Exact ra1941_model.key('Separator16', bank_seed, move_seed), also used "
                    "by the 1965 and 1966 practice draws. Step 1942 ss1942_inputs.frozen_key "
                    "returns identical keys for identical seeds. No rejection for doubles.",
             "S-C": "S-A reader bank and reset; uniformly choose the space move's 16-site "
                    "support from the 27 reader sites and uniformly derange that support. "
                    "This always satisfies the universal no-double constraint.",
             "S-D": "S-A mechanic on alternate prose. Apply step 1970 normalization and "
                    "the identical tree and literal-copy projection.",
             "W4": "Step 1970 shared W4 on S-A sources.",
             "L1249": "Step 1970 shared L1249 on S-A sources.",
             "N1": "Step 1970 independent per-body keys, cycling its three N1 laws in "
                   "archived order (67 Separator16, 67 W4, 66 L1249). Use S-A sources.",
             "S-A holdout": "100 further S-A sheets from disjoint prose and key seeds.",
         },
         counts={arm: 100 if arm == "S-A holdout" else 200 for arm in ARMS},
         language_balance="Alternate English and Finnish within each arm.",
         seeds=dict(derivation="First eight SHA-256 bytes, unsigned big endian, of "
                               "SEPCOMPAT1973/v1/ plus the indicated label.",
                    source="main/source/{i} or holdout/source/{i}", key="key/{arm}/{i}",
                    S_B_subseeds="Derive bank and move from the key seed with the "
                                 "ss1942_inputs.derive labels plant/bank and plant/move."),
         quantiles="Nearest rank (ceil(n*p)), retaining all scores and ties.",
         gate=dict(independent="At least 50% of N1 strictly below the pooled 800 "
                               "Separator16 1st percentile.",
                   held_out="At most 3% of held-out S-A strictly below the S-A 1st percentile.",
                   failure="If either condition fails, report UNDERPOWERED without "
                           "computing fresh Eye placements or a compatibility verdict."),
         verdict=dict(placement="(Number strictly below Eye T + 0.5 * number equal) / n.",
                      disfavoured="All four Separator16 placements are strictly below 1%.",
                      compatible="At least one Separator16 placement is at or above 5%.",
                      tension="Otherwise."),
         practice_envelope="Compare each archived deck with the S-A 5th to 95th percentiles. "
                           "Also report its full empirical S-A percentile and range status.",
         replay="First three sheets in each arm including holdout; two counters, known-key "
                "decrypt and exact re-encrypt, plus a second physical Separator16 encryptor.",
         workers=1, budget_awake_seconds=HARD_CAP, fresh_panels_generated=0)
    save("STAGE1", status="FROZEN", rule_sha256=sha(OUT / "RULE.json"), fresh_panels_generated=0)


def checked_rule():
    path = OUT / "RULE.json"
    commit = git("log", "-1", "--format=%H", "--", str(path))
    assert git("rev-parse", f"{commit}:{path}") == git("hash-object", str(path))
    git("merge-base", "--is-ancestor", commit, "origin/main")
    rule = receipt("RULE")
    for filename, expected in rule["dependencies"].items():
        assert sha(filename) == expected, filename
    return rule, commit


def custom_panel(arm, plain, key_seed):
    if arm == "S-B":
        bank_seed = derive(key_seed, "plant/bank")
        move_seed = derive(key_seed, "plant/move")
        key = practice_key(LAW, bank_seed, move_seed)
    else:
        rng = Random(key_seed)
        readers = build_bank(rng)
        reset = rng.sample(range(N), N)
        move = derangement(rng, rng.sample(readers, 16))
        key = (reset, [IDENTITY] * SPACE + [move], readers)
    return encrypt(plain, *key), [key]


def packet(practice, arm, plain, case):
    if arm in ("S-B", "S-C"):
        return custom_panel(arm, plain, case["key_seed"])
    if arm == "N1":
        label = INDEPENDENT[case["i"] % len(INDEPENDENT)]
    else:
        label = f"shared/{arm if arm in ('W4', 'L1249') else LAW}"
    return practice.packet(label, plain, case["key_seed"])


def replay(arm, panel, plain, keys, case):
    if arm == "S-B":
        other = frozen_key(LAW, derive(case["key_seed"], "plant/bank"),
                           derive(case["key_seed"], "plant/move"))
        assert keys[0] == (other["reset"], other["rows"], tuple(other["sites"]))
    for i, (cipher, text) in enumerate(zip(panel, plain, strict=True)):
        key = keys[0] if len(keys) == 1 else keys[i]
        assert decrypt([cipher], *key) == [text]
        assert encrypt([text], *key) == [cipher]
        if all(row == IDENTITY for row in key[1][:-1]):
            reset, moves, readers = key
            assert deck_encrypt(text, Key(readers, reset, IDENTITY, moves[SPACE],
                                          frozenset())) == cipher


def adjacent_total(panel):
    return sum(a == b for line in panel for a, b in zip(line, line[1:]))


def quantile(values, percent):
    return float(np.quantile(values, percent, method="inverted_cdf"))


def distribution(values):
    return dict(n=len(values), minimum=min(values), q01=quantile(values, .01),
                q05=quantile(values, .05), median=quantile(values, .5),
                q95=quantile(values, .95), maximum=max(values))


def placement(value, values):
    lower = sum(s < value for s in values)
    ties = sum(s == value for s in values)
    return dict(lower=lower, ties=ties, n=len(values), p=(lower + .5 * ties) / len(values))


def simulate():
    begin("STAGE2")
    rule, commit = checked_rule()
    practice = Practice()
    assert practice.source_pins == rule["baseline_sources"]
    alternate = alternate_corpora(rule["alternate_sources"])
    assert all(len(tokens) == rule["alternate_sources"][lang]["middle_half_tokens"]
               for lang, tokens in alternate.items())
    standard = practice.corpora
    index = mask(practice.frame)
    exposure = exposures(index)
    scores, audits = {}, {}
    for arm in ARMS:
        practice.corpora = alternate if arm == "S-D" else standard
        values, checked, double_sheets, double_pairs = [], [], 0, 0
        languages = Counter()
        for case in cases(arm):
            tick()
            languages[case["language"]] += 1
            plain = practice.prose(case["language"], case["source_seed"])
            panel, keys = packet(practice, arm, plain, case)
            if arm != "N1":
                assert prefix_lengths(panel) == practice.forks
            adjacency = adjacent_total(panel)
            assert arm == "S-B" or adjacency == 0
            double_sheets += adjacency > 0
            double_pairs += adjacency
            value = panel_score(panel, index, exposure)
            values.append(value)
            if case["i"] < 3:
                replay(arm, panel, plain, keys, case)
                counter_check(panel, practice.frame, index, exposure)
                checked.append(dict(**case, T=value,
                                    ciphertext_sha256=sha256(json.dumps(panel).encode()).hexdigest(),
                                    known_key_roundtrip=True, independent_counter_exact=True))
        assert len(values) == rule["counts"][arm]
        assert languages == {"en": len(values) // 2, "fi": len(values) // 2}
        scores[arm] = values
        audits[arm] = dict(languages=dict(languages), sheets_with_adjacent_equalities=double_sheets,
                           adjacent_equalities=double_pairs, replays=checked)

    pooled = [value for arm in SEPARATOR_ARMS for value in scores[arm]]
    gate = {}
    for name, reference_scores, test_arm in (
        ("independent", pooled, "N1"), ("held_out", scores["S-A"], "S-A holdout")
    ):
        cutoff = quantile(reference_scores, .01)
        tested = scores[test_arm]
        lower = sum(value < cutoff for value in tested)
        gate[name] = dict(cutoff=cutoff, lower=lower, n=len(tested), fraction=lower / len(tested))
    passed = gate["independent"]["fraction"] >= .50 and gate["held_out"]["fraction"] <= .03
    save("POWER", status="PASS" if passed else "UNDERPOWERED", freeze_commit=commit, gate=gate,
         distributions={arm: distribution(values) for arm, values in scores.items()},
         pools=dict(separator=distribution(pooled)), audits=audits, scores=scores,
         rule_sha256=sha(OUT / "RULE.json"), eye_placements_computed=0)
    if not passed:
        save("STAGE2", status="UNDERPOWERED", power_sha256=sha(OUT / "POWER.json"),
             eye_input_reads=0, eye_placements_computed=0, readable_text=False)
        return

    eye = receipt("STAGE0")["eye_T"]
    ranks = {arm: placement(eye, scores[arm]) for arm in ARMS if arm != "S-A holdout"}
    compatible = [arm for arm in SEPARATOR_ARMS if ranks[arm]["p"] >= .05]
    verdict = ("COMPATIBLE" if compatible else "DISFAVOURED"
               if all(ranks[arm]["p"] < .01 for arm in SEPARATOR_ARMS) else "TENSION")
    save("STAGE2", status=verdict, eye_T=eye, placements=ranks, compatible_arms=compatible,
         power_sha256=sha(OUT / "POWER.json"), eye_input_reads=0,
         eye_placements_computed=len(ranks), readable_text=False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("intake", "freeze", "simulate"))
    args = parser.parse_args()
    {"intake": intake, "freeze": freeze, "simulate": simulate}[args.stage]()
