"""Execute the staged Noita offset-shift practice, freeze and pilot."""

from collections import Counter
from fractions import Fraction
import json
from math import isclose
from random import Random
import sys

from fm1577_common import encrypt
from ft1578_runtime import ROOT, pin, read, verify, write
from pg1955_intake import check_frozen
from pg1955_links import G, VERSION, detect
from pg1955_practice import (ATTEMPT_CAP, Advance, LAWS, Match, Sources, audit, old,
                             regular, replacements, seed, target, with_local_sources)
from pg1955_runtime import LINK_FREEZE, OUT, checkpoint, start, tick
from pg1955_test import (COUNTS, MIN_ACCEPTED, RESAMPLES, build_table, gate,
                         sanity, score_links, summaries)
from pw1953_test import band

COHORTS = {"validation": 12, "calibration": 48, "pilot": 20}
PANEL_COUNTS = {"validation": (4, 1), "calibration": (16, 8), "pilot": (0, 1)}


def compact(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n")
    tmp.replace(path)


def table_path(law):
    return OUT / f"TABLE_{law}.json"


def make_seeds():
    result = {}
    allocated = []

    def recorded(label):
        value = seed(label)
        allocated.append(value)
        return value

    for cohort, size in COHORTS.items():
        result[cohort] = {}
        for law in LAWS:
            items = []
            for k in range(size):
                scope = f"{cohort}/{law}/{k}"
                generic, exact = PANEL_COUNTS[cohort]
                items.append(dict(bank=recorded(f"{scope}/bank"), moves=recorded(f"{scope}/moves"),
                                  regular=[recorded(f"{scope}/regular/{j}") for j in range(generic)],
                                  primary=[recorded(f"{scope}/primary/{j}") for j in range(exact)],
                                  subsets=[recorded(f"{scope}/subsets/{mode}")
                                           for mode in ("regular", "primary")],
                                  replacement=recorded(f"{scope}/replacement")))
            result[cohort][law] = items
    result["eye"] = recorded("eye/kept-window-shuffle")
    def integers(values):
        if isinstance(values, dict):
            for item in values.values():
                yield from integers(item)
        elif isinstance(values, list):
            for item in values:
                yield from integers(item)
        elif isinstance(values, int):
            yield values
    historic = set(integers(read(old.OUT / "SEEDS.json")))
    historic.update(x for values in old.legacy_seed_sets().values() for x in values)
    assert len(set(allocated)) == len(allocated) and not set(allocated) & historic
    result["audit"] = dict(seeds=len(allocated), historical_integers_compared=len(historic))
    return result


def freeze():
    start("PRACTICE_FREEZE")
    assert not (OUT / "PROTOCOL.json").is_file()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    compact(OUT / "SEEDS.json", make_seeds())
    book_specs = old.prior.old_books()[old.prior.RECIPE]
    previous = read(old.OUT / "PROTOCOL.json")
    common = {row["path"]: row for row in previous["pinned_code"]}
    own = [ROOT / f"scripts/pg1955_{part}.py" for part in
           ("links", "runtime", "intake", "practice", "test", "run", "eye", "dev")]
    extra = [ROOT / f"scripts/{name}.py" for name in
             ("se1944_run", "se1944_runtime", "rx1946_panels", "pe1952_practice", "pw1953_eye")]
    pinned = {row["path"]: row for row in [*common.values(), *map(pin, own + extra)]}
    for row in pinned.values():
        verify(row)
    write(OUT / "PROTOCOL.json", dict(
        version=VERSION, pins=list(pinned.values()),
        inputs=[pin(path) for path in (LINK_FREEZE, OUT / "STAGE0.json", OUT / "SEEDS.json")],
        books=[{k: item[k] for k in ("id", "raw", "normalized_sha256", "fetch_url")}
               for item in book_specs],
        laws=LAWS, law_definition="Unmodified prior 1953 key generator, including common advance.",
        cohorts=COHORTS, panels_per_key=PANEL_COUNTS, attempts_per_exact_panel=ATTEMPT_CAP,
        source="Nine synthetic corpus slices, 112 symbols each, 18-letter common opening and "
               "distinct fork letters. Four disjoint paired copy resumes with varying gaps in the "
               "generic cohort. Use the four pinned historical English/Finnish editions.",
        matched="Use three overlapping views of a single planted shifted copy, as in the coordinate "
                "supply. Plant a single inserted letter. Pick legal visible boundary conflicts so "
                "the raw detector finds all three overlapping views. The constructor uses the "
                "known deck in choosing the boundary letters. It never selects on the survivor "
                "score. Accept exactly the Stage 0 geometry from a full detector run. Each step "
                "uses distinct bank/key and source seeds. A cap produces a missing observation.",
        practice_gate="At least 95% of detected links agree with the independent relative fixed "
                      "set on shared glyphs, including nonempty shared support and every law "
                      "round-tripping. At most one link per 100 same-opening replacements.",
        oracle="Push forward independently, comparing full maps at trimmed boundary clocks "
               "against equality of net slot trajectories. Also report chart and exact copy agreement.",
        statistic="Total surviving links' glyph images divided by total shared glyphs. "
                  "Count a glyph each time its link supplies it, preserving the three-link dependence "
                  "in the matched prediction and one matched panel per pilot key.",
        predictive=dict(n=COUNTS, max_trimmed_arm_gap=tuple(range(G + 1)),
                        denominator_bands="1953 ten-step bands, with 20..30 inclusive",
                        min_accepted=MIN_ACCEPTED, attempts_per_deck=RESAMPLES,
                        regular="Per key, sample n distinct regular links from its panel pool. "
                                "Condition on the longest trimmed arm observed among the n "
                                "links and the denominator band.",
                        primary="Sample one complete matched panel per calibration draw, holding "
                                "all arm gaps and overlap geometry fixed. Condition on the "
                                "same shared-glyph band used for the generic tables.",
                        common="Within each key and cell, equally weight its accepted draws. "
                               "Give each contributing key equal weight. Zero denominator is invalid. "
                               "Sparse cells below the minimum are missing. Unlisted cells are missing. "
                               "Repeated subsets or complete matched panels are possible. "
                               "Use central 95% empirical inverse-CDF inclusive endpoints."),
        pilot="One exact-profile panel per fresh key, with no denominator-band selection. "
              "Require 20 scorable and <=2 excluded on every diagonal. A directed powered pair "
              "requires 20 scorable and >=10 excluded. At least one qualifying powered pair must "
              "connect L1249/W4/Separator16 with W8/W16/Free, or L1249/W4 with Separator16.",
        eye="One deterministic read after both practice gates and the pushed freeze. "
            "Use only the exact profile and its observed denominator band. A powered exclusion must "
            "be outside its interval and have a powered incoming pilot comparison. Report "
            "empirical conditional point-mass ratios, with undefined ratios for missing or two "
            "zero masses. Wrong-shift nulls compare the old map with right after-flank maps at "
            "alternative offsets in range, recording failed bijections. Keep up to 100 "
            "post-fork shuffles with exactly the original detected windows in up to 10000 attempts.",
        raw_eye_allowlist=["data/derived/trigrams.csv"], raw_eye_prior_reads=0))
    sanity()
    checkpoint("PRACTICE_FREEZE", status="PASS", protocol=pin(OUT / "PROTOCOL.json"))


def verify_protocol():
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol["version"] == VERSION
    for spec in protocol["pins"] + protocol["inputs"]:
        verify(spec)
    return read(OUT / "SEEDS.json")


def build_key(item, law):
    return old.key(law, item["bank"], item["moves"])


def validate(sources, match, candidates):
    results = {}
    for law, items in candidates.items():
        overall, primary, control = Counter(), Counter(), Counter()
        rounds, matches, capped = 0, 0, 0
        for k, item in enumerate(items):
            tick()
            key = build_key(item, law)
            for j, seed_value in enumerate(item["regular"]):
                book = (k + j) % len(sources.books)
                text = regular(sources, Random(seed_value), book)
                cipher = old.prior.old.roundtrip(text, key)
                rounds += len(text)
                _, rows = detect(cipher)
                overall.update(audit(text, cipher, key, rows))
                if j == 0:
                    control.update(replacements(sources, text, cipher, key,
                                                Random(item["replacement"]), book))
            sample = match.draw(sources, Random(item["primary"][0]), k % len(sources.books),
                                key, Advance(key))
            if sample is None:
                capped += 1
                continue
            matches += 1
            text, cipher, _, rows, _ = sample
            assert old.prior.old.roundtrip(text, key) == cipher
            rounds += len(text)
            primary.update(audit(text, cipher, key, rows))
            control.update(replacements(sources, text, cipher, key,
                                        Random(seed(f"validated/{item['replacement']}/matched")),
                                        k % len(sources.books)))
        results[law] = dict(regular=dict(overall), primary=dict(primary), replacement=dict(control),
                            messages_roundtripped=rounds, matched_panels=matches, capped=capped)
    counts, nulls = Counter(), Counter()
    for row in results.values():
        counts.update(row["regular"])
        counts.update(row["primary"])
        nulls.update(row["replacement"])
    passes = (counts["links"] > 0 and counts["shared_links"] > 0
              and all(row["messages_roundtripped"] > 0 and row["matched_panels"] > 0
                      for row in results.values())
              and counts["survivor_sets"] * 100 >= 95 * counts["links"]
              and nulls["links"] * 100 <= nulls["panels"])
    checkpoint("VALIDATION", status="PASS" if passes else "FAIL", oracle=dict(counts),
               replacement=dict(nulls), by_law=results, raw_eye_reads=0)
    return passes


def calibrate(sources, match, candidates):
    for law, items in candidates.items():
        pools, subsets = [], []
        for k, item in enumerate(items):
            tick()
            key = build_key(item, law)
            regular_pool, matched_pool, attempts = [], [], []
            for j, seed_value in enumerate(item["regular"]):
                book = (k + j) % len(sources.books)
                text = regular(sources, Random(seed_value), book)
                cipher = encrypt(text, *key)
                _, rows = detect(cipher)
                regular_pool.extend([len(survivors), len(shared), link.gap]
                                    for link, shared, survivors in rows)
            mover = Advance(key)
            for j, seed_value in enumerate(item["primary"]):
                book = (k + j) % len(sources.books)
                sample = match.draw(sources, Random(seed_value), book, key, mover)
                attempts.append(sample[-1] if sample else None)
                if sample:
                    matched_pool.append(score_links(sample[3]))
            pools.append(dict(regular=regular_pool, primary=matched_pool,
                              primary_attempts=attempts))
            subsets.append(item["subsets"])
            if (k + 1) % 12 == 0:
                print(law, k + 1, len(items), "calibration keys", flush=True)
        compact(OUT / f"POOL_{law}.json", pools)
        compact(table_path(law), build_table(pools, subsets))


def table_audit(tables):
    result = {}
    for law, table in tables.items():
        assert tuple(table["counts"]) == COUNTS
        assert tuple(table["gaps"]) == tuple(range(G + 1))
        for cell in [*table["primary"].values(), *table["regular"].values()]:
            if cell["interval"] is None:
                assert cell["accepted"] < MIN_ACCEPTED
                continue
            assert cell["accepted"] >= MIN_ACCEPTED
            mass = {Fraction(k): v for k, v in cell["mass"].items()}
            assert isclose(sum(mass.values()), 1, abs_tol=1e-8)
            for endpoint, p in zip(map(Fraction, cell["interval"]), (.025, .975), strict=True):
                below = sum(value for q, value in mass.items() if q < endpoint)
                assert below - 1e-8 <= p <= below + mass[endpoint] + 1e-8
        result[law] = summaries(table)
    return result


def stage1():
    start("STAGE1")
    seeds = verify_protocol()
    with with_local_sources():
        sources = Sources()
    matched = Match(target())
    repair = read(OUT / "CALIBRATION_REPAIR.json")
    if repair is not None:
        verify(repair["validation"])
        verify(repair["revised_protocol"])
        verified = read(OUT / "VALIDATION.json")["status"] == "PASS"
    else:
        verified = validate(sources, matched, seeds["validation"])
    if not verified:
        checkpoint("STAGE1", status="FAIL_VALIDATION", raw_eye_reads=0)
        return
    calibrate(sources, matched, seeds["calibration"])
    tables = {law: read(table_path(law)) for law in LAWS}
    files = [OUT / name for name in ("PROTOCOL.json", "SEEDS.json", "VALIDATION.json")]
    if repair is not None:
        files.append(OUT / "CALIBRATION_REPAIR.json")
    files.extend(path for law in LAWS for path in (table_path(law), OUT / f"POOL_{law}.json"))
    checkpoint("STAGE1", status="FROZEN", frozen_files=[pin(path) for path in files],
               table_cells=table_audit(tables), raw_eye_reads=0)


def checked_tables():
    receipt = read(OUT / "STAGE1.json")
    assert receipt["status"] == "FROZEN"
    files = [verify(spec) for spec in receipt["frozen_files"]]
    protocol = read(OUT / "PROTOCOL.json")
    paths = [ROOT / spec["path"] for spec in files + protocol["pins"] + protocol["inputs"]]
    remote = check_frozen({*paths, OUT / "STAGE1.json", OUT / "PROTOCOL.json"})
    return {law: read(table_path(law)) for law in LAWS}, remote


def stage2():
    start("STAGE2")
    assert not (OUT / "STAGE2.json").exists()
    seeds = verify_protocol()
    tables, remote = checked_tables()
    with with_local_sources():
        sources = Sources()
    match = Match(target())
    power = {}
    for law, items in seeds["pilot"].items():
        result = []
        for k, item in enumerate(items):
            tick()
            book = k % len(sources.books)
            key = build_key(item, law)
            sample = match.draw(sources, Random(item["primary"][0]), book, key, Advance(key))
            if sample is None:
                result.append(dict(counts=None, attempts=ATTEMPT_CAP))
                continue
            text, cipher, _, links, attempts = sample
            assert old.prior.old.roundtrip(text, key) == cipher
            counts = score_links(links)
            result.append(dict(counts=counts, attempts=attempts, band=band(counts[1]),
                               links=[(len(survivors), len(shared))
                                      for _, shared, survivors in links]))
        power[law] = result
        print(law, len(result), "pilot keys", flush=True)
    compact(OUT / "PILOT_DECKS.json", power)
    checkpoint("STAGE2", **gate(tables, power), freeze_on_origin=remote,
               profile=[link.gaps for link in target()], n=len(target()), raw_eye_reads=0,
               pilot_pin=pin(OUT / "PILOT_DECKS.json"))


def stage3():
    from pg1955_eye import read_once

    start("STAGE3")
    seeds = verify_protocol()
    tables, remote = checked_tables()
    pilot = read(OUT / "STAGE2.json")
    assert pilot["status"] == "PASS"
    verify(pilot["pilot_pin"])
    check_frozen([OUT / "STAGE2.json", OUT / "PILOT_DECKS.json"])
    checkpoint("STAGE3", **read_once(tables, pilot, seeds["eye"]), freeze_on_origin=remote)


if __name__ == "__main__":
    {"freeze": freeze, "stage1": stage1, "stage2": stage2, "stage3": stage3}[sys.argv[1]]()
