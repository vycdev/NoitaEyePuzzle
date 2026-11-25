"""Recount site grades and summarize short-gap profiles from saved practice inputs."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from math import prod

from ft1578_runtime import ROOT, pin, read, verify, write
from jr1787_stage0 import prefix
import sp1788_replay as run


def counts(row):
    n = row["count"]
    for lo, hi in ((0, 0), (1, 1), (2, 4), (5, 8), (9, 16), (17, 32), (33, 840)):
        if lo <= n <= hi:
            return str(lo) if lo == hi else f"{lo}-{hi}"
    raise ValueError(n)


def verify_case(case, packet, cuts):
    meta = case["meta"]
    supplied = read(ROOT / verify(meta["scorer_input"])["path"])
    assert set(supplied) == {"supplied", "fitted"}
    assert supplied["supplied"] == prefix(packet, cuts)
    assert sum(map(len, supplied["supplied"]["crib"])) == 840
    assert set(supplied["supplied"]) == {"a", "crib", "ciphertext"}
    for role in ("layout", "paths"):
        worker = meta[role]
        assert worker["footprint_confirmed"] and worker["footprint_limit_bytes"] == 5 << 30
        assert worker["free_bytes_before"] >= 6 << 30
        assert worker["reaped"] and worker["peak_sampled_threads"] <= 1
    for metric, row_field in (("frozen", "frozen_menu"), ("combined", "combined_menu")):
        grade = case[metric]
        missing = []
        widths = []
        for letter, row in case["rows"].items():
            menu = row[row_field]
            if row["true_site"] not in menu:
                missing.append(int(letter))
            if menu:
                widths.append(len(menu))
        assert sorted(missing) == sorted(grade["missing"]), (metric, missing, grade)
        assert prod(widths) == grade["banks"] and grade["covered"] == (not missing)


def gaps(packet, cuts, wanted):
    profile = defaultdict(list)
    for message, (letters, glyphs, cut) in enumerate(zip(packet["crib"], packet["ciphertext"], cuts, strict=True)):
        positions = defaultdict(list)
        for clock, glyph in enumerate(glyphs[:cut]):
            positions[glyph].append(clock)
        for clock, (letter, glyph) in enumerate(zip(letters[:cut], glyphs[:cut], strict=True)):
            if str(letter) not in wanted:
                continue
            hits = positions[glyph]
            left, right = bisect_left(hits, clock), bisect_right(hits, clock)
            prev = clock - hits[left - 1] if left else None
            after = hits[right] - clock if right < len(hits) else None
            profile[str(letter)].append(f"{message+1}@{clock}:{prev or '-'} / {after or '-'}")
    return profile


def export():
    out = run.OUT
    seeds = read(out / "SEEDS.json")
    develop, holdout = (read(out / label) for label in ("DEVELOPMENT.json", "STAGE1.json"))
    collections = {
        "archived": {tag: case for tag, case in develop["cases"].items() if tag not in seeds["groups"]["dev"]},
        "development": {tag: develop["cases"][tag] for tag in seeds["groups"]["dev"]},
        "holdout": holdout.get("cases", {}),
        "shuffle": read(out / "SHUFFLES.json")["cases"],
    }
    full, bulk, blockers, decks = [], [], [], []
    for cohort, cases in collections.items():
        bars = defaultdict(Counter)
        for tag, case in cases.items():
            missing = {str(x) for x in case["combined"]["missing"]}
            packet = read(run.WORK / "inputs" / f"{tag}.packet.json")
            verify_case(case, packet, seeds["cuts"])
            profiles = gaps(packet, seeds["cuts"], missing)
            used = case["rows"]
            deltas = Counter((row["true_site"] - row["fitted_site"]) % packet["n"]
                             for row in used.values() if row["fitted_site"] is not None)
            decks.append((cohort, tag, len(used), sum(not row["count"] for row in used.values()),
                          sum(row["count"] > 0 and row["combined_rank"] is None for row in used.values()),
                          case["frozen"]["covered"], case["frozen_matched_shape"]["covered"],
                          case["combined"]["covered"], not any(used[x]["count"] for x in missing),
                          case["combined"]["banks"], " ".join(f"{d}:{n}" for d, n in deltas.most_common())))
            for letter, row in case["rows"].items():
                base, combined = row["frozen_rank"], row["combined_rank"]
                bucket = bars[counts(row)]
                bucket["sites"] += 1
                for method, rank in (("frozen", base), ("combined", combined)):
                    bucket[f"{method}_top1"] += rank == 1
                    bucket[f"{method}_top4"] += rank is not None and rank <= 4
                    bucket[f"{method}_unranked"] += rank is None
                first_gaps, other_gaps = row["cross_letter_gaps"], row["same_letter_gaps"]
                full.append((cohort, tag, letter, row["count"], row["true_site"], row["fitted_site"],
                             base, combined, len(row["frozen_menu"]), len(row["combined_menu"]),
                             row["true_site"] in row["frozen_menu"], row["true_site"] in row["combined_menu"],
                             " ".join(map(str, first_gaps)), " ".join(map(str, other_gaps))))
                if letter in missing and cohort != "shuffle":
                    blockers.append((cohort, tag, letter, row["count"], base, combined, len(row["combined_menu"]),
                                     " ".join(map(str, first_gaps)), " ".join(map(str, other_gaps)),
                                     " | ".join(profiles.get(letter, []))))
        for count, data in sorted(bars.items(), key=lambda pair: int(pair[0].split("-")[0])):
            bulk.append((cohort, count, *(data[field] for field in ("sites", "frozen_top1", "combined_top1",
                         "frozen_top4", "combined_top4", "frozen_unranked", "combined_unranked"))))

    outputs = (
        ("SITE_RANKS.csv",
         ("cohort", "case", "letter_id", "count", "true_site", "fitted_site", "frozen_rank", "combined_rank",
          "frozen_width", "combined_width", "frozen_in_menu", "combined_in_menu",
          "cross_letter_shared_path_gaps", "same_letter_shared_path_gaps"), full),
        ("BY_COUNT.csv", ("cohort", "count", "sites", "frozen_top1", "combined_top1", "frozen_top4",
                          "combined_top4", "frozen_unranked", "combined_unranked"), bulk),
        ("BLOCKERS.csv",
         ("cohort", "case", "letter_id", "count", "frozen_rank", "combined_rank", "combined_width",
          "cross_letter_shared_path_gaps", "same_letter_shared_path_gaps",
          "same_message_nearest_gaps_message_clock_previous_next"), blockers),
        ("DECKS.csv",
         ("cohort", "case", "used_letters", "absent_from_prefix", "observed_local_rank_exclusions",
          "frozen_8x4", "frozen_matched_shape", "combined", "combined_observed_only", "combined_banks",
          "fitted_site_error_offsets_and_counts"), decks),
    )
    for name, labels, rows in outputs:
        with (out / name).open("w", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(labels)
            writer.writerows(rows)
        print(pin(out / name))
    write(out / "AUDIT.json", dict(
        sites=len(full), decks=sum(map(len, collections.values())), combined_blockers=len(blockers),
        counts={key: len(cases) for key, cases in collections.items()},
        menus="Independently recounted both menu products and all planted-site membership decisions.",
        prefix="Checked each hashed scorer input against its 840-letter prefix. Layout and path workers used one sampled thread and verified the pre-exec 5 GiB limit.",
        csv_line_endings="LF",
        files=[pin(out / name) for name, _, _ in outputs],
    ))


if __name__ == "__main__":
    export()
