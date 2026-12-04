"""Fresh donor-conditioned tracts under the original W266 scoring rule."""

import argparse
import random
import time
from collections import Counter, defaultdict

from generate_packets import Draws, books, build_set, crib_for, edits_for, swap_menu
from grade import check_case, independent_book, packet_replay, signature
from recheck import relation
from score_packets import assess
from setup_w266 import (BOUNDARY, CORPORA, EXCESSES, RESULTS, SITES, SOURCE_WIDTH, TYPES,
                        WARM, WORK, load, no_doubles, partition, record, save, tagged, utc)

SEEDS = dict(zip(("source", "design", "ids", "donor"), range(2661221, 2661225)))


def reserve():
    intervals = defaultdict(lambda: defaultdict(set))
    sources = defaultdict(set)
    for row in load(WORK / "answers.json").values():
        lang = row["language"]
        for tract in (row["source"], row["donor"]):
            if tract is not None:
                at = tract["start"]
                intervals[lang][tract["rune"]].add((at, at + SOURCE_WIDTH))
                sources[lang].add(tract["text"])
    for row in load(WORK / "hard_roles.json").values():
        if row["span"] is not None:
            rune, at, stop = row["span"]
            intervals[row["language"]][rune].add((at, stop))
    return intervals, sources


class MatchedDraws(Draws):
    def __init__(self, corpus, rng, reserved, repeated):
        super().__init__(*corpus, rng)
        self.reserved = reserved
        self.strings.update(repeated)
        self.contexts = defaultdict(list)
        for word, placements in self.placements.items():
            for rune, at in placements:
                seq = self.texts[rune]
                if at >= 6 and at + len(word) + 6 <= len(seq):
                    self.contexts[word, partition(seq[at - 6:at + len(word) + 6])].append((rune, at))

    def free(self, rune, at, text):
        return (super().free(rune, at, text)
                and all(stop <= at or at + SOURCE_WIDTH <= start for start, stop in self.reserved[rune]))

    def matched_donor(self, rune, at, text, tags, j, word, rng):
        area = slice(j - 6, j + len(word) + 6)
        profile = partition(text[area])
        glyph_profile = partition(tags[area])
        positions = [pair for pair in self.contexts[word, profile] if pair[0] != rune]
        rng.shuffle(positions)
        for n, (other, origin) in enumerate(positions[:128], 1):
            self.rejections["index_attempts"] += 1
            start = origin - j
            variant = self.texts[other][start:start + SOURCE_WIDTH] if start >= 0 else ""
            if len(variant) != SOURCE_WIDTH or variant == text or not self.free(other, start, variant):
                continue
            if variant.find(word) != j or variant.rfind(word) != j:
                continue
            vtag = tagged(variant)
            if no_doubles(vtag) and partition(vtag[area]) == glyph_profile:
                return other, start, variant, n
        return None

    def paired(self, design_rng, donor_rng):
        tickets = {density: [(kind, site) for kind in TYPES for site in SITES] for density in EXCESSES}
        for stack in tickets.values():
            design_rng.shuffle(stack)
        density_bins = {excess: name for name, cover in EXCESSES.items() for excess in cover}
        for rune, at in self.starts:
            if not any(tickets.values()):
                break
            self.cursor += 1
            text = self.texts[rune][at:at + SOURCE_WIDTH]
            if not self.free(rune, at, text):
                self.rejections["nonfresh"] += 1
                continue
            tags = tagged(text)
            density = density_bins.get(BOUNDARY - WARM - len(set(tags[WARM:BOUNDARY])))
            if density is None or not tickets[density]:
                self.rejections["unneeded_density"] += 1
                continue
            if not no_doubles(tags):
                self.rejections["clean_double"] += 1
                continue
            crib = crib_for(text, self.tokens[rune], at)
            if crib is None:
                self.rejections["no_crib"] += 1
                continue
            fixed, visible = swap_menu(tags, crib)
            if not visible or len(fixed) > 3 * len(self.alphabet) - 2:
                self.rejections["no_visible_swap"] += 1
                continue
            choices = []
            for index, (kind, site) in enumerate(tickets[density]):
                choices = edits_for(text, self.alphabet, kind, site)
                if choices:
                    break
            if not choices:
                self.rejections["no_available_edit"] += 1
                continue
            partner = self.matched_donor(rune, at, text, tags, *crib, donor_rng)
            if partner is None:
                self.rejections["no_eligible_donor"] += 1
                continue
            kind, site = tickets[density].pop(index)
            other_rune, other_at, variant, n = partner
            source, donor = self.enroll(rune, at, text), self.enroll(other_rune, other_at, variant)
            yield source, density, (site, kind, design_rng.choice(choices)), crib, donor, n
        self.unfilled = tickets


def generate():
    start, clock = utc(), time.perf_counter()
    source_rng, design_rng, id_rng, donor_rng = [random.Random(seed) for seed in SEEDS.values()]
    reserved, repeated = reserve()
    observations, roles, cases, corpi, receipts = {}, {}, [], {}, {}
    for lang in CORPORA:
        draw = MatchedDraws(books(lang, corpi), source_rng, reserved[lang], repeated[lang])
        for source, density, edit, crib, donor, attempts in draw.paired(design_rng, donor_rng):
            for packet, role in build_set(lang, draw.alphabet, source, density, edit, crib, donor, design_rng):
                cases.append((packet, {**role, "donor_attempts": attempts}))
        receipts[lang] = {"menu": len(draw.starts), "scanned": draw.cursor,
                          "counts": draw.rejections, "unfilled": draw.unfilled}
    id_rng.shuffle(cases)
    for i, (packet, role) in enumerate(cases, 1):
        ident = f"W266-F{i:03}"
        observations[ident], roles[ident] = packet, role
    receipt = {"observations": save(WORK / "fresh_observations.json", observations, compact=True),
               "roles": save(WORK / "fresh_roles.json", roles, compact=True), "seeds": SEEDS,
               "sources": receipts, "corpora": corpi, "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "fresh_inputs.json", receipt)
    print({"draws": receipts, "scored_observations": len(observations), "seconds": receipt["seconds"]})


def score():
    start, clock = utc(), time.perf_counter()
    receipt = load(RESULTS / "fresh_inputs.json")
    assert receipt["observations"] == record(WORK / "fresh_observations.json")
    observations = load(WORK / "fresh_observations.json")
    decisions = {ident: assess(packet, ident) for ident, packet in observations.items()}
    row = {"observations": receipt["observations"],
           "decisions": save(WORK / "fresh_decisions.json", decisions, compact=True),
           "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "fresh_seal.json", row)
    print(row)


def grade():
    start, clock = utc(), time.perf_counter()
    inputs, seal = (load(RESULTS / f"fresh_{item}.json") for item in ("inputs", "seal"))
    assert inputs["observations"] == seal["observations"] == record(WORK / "fresh_observations.json")
    assert inputs["roles"] == record(WORK / "fresh_roles.json")
    assert seal["decisions"] == record(WORK / "fresh_decisions.json")
    observations, roles, scores = (load(WORK / f"fresh_{item}.json")
                                   for item in ("observations", "roles", "decisions"))
    books = {lang: independent_book(lang) for lang in CORPORA}
    checks, results, subsets, intervals = Counter(), defaultdict(Counter), defaultdict(set), reserve()[0]
    seen, details, source_arms = set(), {}, defaultdict(set)
    for ident, packet in observations.items():
        role, row = roles[ident], scores[ident]
        lang, arm, source = (role[k] for k in ("language", "arm", "source"))
        encoded = packet_replay(packet, role, books[lang])
        check_case(packet, role, row, encoded, checks)
        checks["physical_cells"] += sum(map(len, role["bodies"]))
        assert 1 <= role["donor_attempts"] <= 128
        source_key = (lang, source["rune"], source["start"])
        source_arms[source_key].add(arm)
        for tract in (source, role["donor"]):
            if tract is None:
                continue
            rune, at = tract["rune"], tract["start"]
            key = lang, rune, at
            if key not in seen:
                assert all(hi <= at or at + SOURCE_WIDTH <= lo for lo, hi in intervals[lang][rune])
                intervals[lang][rune].add((at, at + SOURCE_WIDTH))
                seen.add(key)
        if arm == "donor":
            at = role["crib_at"]
            area = slice(at - 6, at + len(packet["word"]) + 6)
            assert signature(encoded[1][area]) == signature(encoded[2][area])
            checks["donors_with_both_partitions"] += 1
        expectation = role["edits"][0][:2] if arm == "plant" else None
        if expectation is not None:
            subsets[lang].add((role["density"], *expectation))
        row_counts = results[lang, arm]
        row_counts["cases"] += 1
        for key in ("two_call", "shared_call", "call"):
            call = row[key]
            row_counts[key + "_exact"] += call is not None and call == expectation
            row_counts[key + "_false"] += call is not None and call != expectation
        for stage, count, field in (("two", 2, "two_call"), ("three", 3, "call")):
            if row[field] is None:
                continue
            deadline = time.process_time() + 10
            for fit in row[stage]:
                if fit["status"] == "viable":
                    continue
                path = tuple(tuple(op) for op in fit["script"])
                status, _ = relation(packet, count, path, deadline,
                                     names=fit["status"] == "letter_exhausted")
                assert status == fit["status"], (ident, stage, path, status, fit["status"])
                checks["replayed_negative_certificates"] += 1
        if row["two_call"] or row["shared_call"] or row["call"]:
            details[ident] = {"language": lang, "role": arm, "expectation": expectation,
                              **{key: row[key] for key in ("two_call", "shared_call", "call")}}
    assert all(arms == {"plant", "donor", "swap"} for arms in source_arms.values())
    summary = {}
    for lang in CORPORA:
        data = {arm: results[lang, arm] for arm in ("plant", "donor", "swap")}
        complete = all(row["cases"] == 24 for row in data.values())
        if complete:
            assert len(subsets[lang]) == 24
        gain = data["plant"]["call_exact"] - data["plant"]["two_call_exact"]
        passed = (complete and data["plant"]["call_exact"] >= 18 and gain >= 6
                  and all(data[arm]["call_false"] <= 2 for arm in ("donor", "swap")))
        summary[lang] = {"qualified": complete, "counts": data, "gain": gain, "passed": passed}
    result = {"summary": summary, "checks": checks, "calls": details,
              "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "fresh_grades.json", result)
    print({"summary": summary, "checks": checks, "seconds": result["seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "grade"))
    {"generate": generate, "score": score, "grade": grade}[parser.parse_args().stage]()
