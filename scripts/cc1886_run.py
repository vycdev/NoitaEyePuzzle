"""Replay and calibrate the Noita trimmed-window chart on synthetic decks."""

from collections import Counter, defaultdict
from dataclasses import replace
from datetime import datetime, timezone
from itertools import combinations
import argparse
import json
import shutil
import subprocess
import time

from cc1886_chart import BASE, OUT, ROOT, WORK, Chart, blind, bridges, detectors, replay_parent, write
from es1884_build import cpu
from es1884_load import LENGTHS, digest, pin, read
from es1884_practice import ARMS, LAWS, PREFIX, merged, source_books, wilson
from fs1883_geometry import forks, scan, trim
from fs1883_sources import ALPHABET, encode, make_pair, rng

LANGUAGES = ("English", "Finnish")
STRATA = tuple((lang, law) for lang in LANGUAGES for law in LAWS)
FIRST, LAST = 38, 106
PAIR = (6, 8)
PILOT_SIZE = 10
MAIN_SIZE = 40
FAULT_SIZE = 40
START = read(OUT / "START.json")
CLOCK = OUT / "CLOCK.jsonl"


def history():
    return [json.loads(line) for line in CLOCK.read_text().splitlines()] if CLOCK.exists() else []


PREVIOUS_CPU = sum(r["command_cpu_seconds"] for r in history() if "command_cpu_seconds" in r)


def limits():
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["uptime_anchor"]
    start = datetime.fromisoformat(START["first_precheck_utc"])
    anchor = datetime.fromisoformat(START["anchor_utc"])
    awake = elapsed + (anchor - start).total_seconds()
    free = shutil.disk_usage(ROOT).free
    spent = PREVIOUS_CPU + cpu()
    return dict(awake_seconds=round(awake, 3), cumulative_cpu_seconds=round(spent, 4),
                free_bytes=free)


def check():
    clock = limits()
    if clock["awake_seconds"] >= START["awake_cap_seconds"]:
        raise TimeoutError("Two-hour awake cap reached")
    if clock["cumulative_cpu_seconds"] >= START["cpu_cap_seconds"]:
        raise TimeoutError("1,500 CPU-second cap reached")
    if clock["free_bytes"] < 6 * 2**30:
        raise RuntimeError("Free disk is below 6 GiB")
    return clock


def event(name, **fields):
    row = dict(event=name, utc=datetime.now(timezone.utc).isoformat(), **limits(), **fields)
    with CLOCK.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)


def stage0():
    receipt = replay_parent()
    receipt["ledger"] = dict(paths=["notes/IDEAS.md", "notes/EYE_FACTS.md", "notes/pending/"],
                             rate_already_measured=False,
                             overlap_1861="Fact 117 concerns gap disagreements, not blind chart-failure incidence.")
    write("STAGE0.json", receipt)


def decks():
    """Recreate the original natural source allocation and verify every text hash."""
    old = {r["label"]: r for r in read(BASE / "PRACTICE_CASES.json")["rows"]}
    opening = [tuple(p) for p in read(BASE / "EYE_SUPPLY.json")["header"]["opening_pairs"]]
    all_decks = defaultdict(list)
    available = {}
    for book, audit, _ in source_books(opening):
        blocked = list(book.forbidden)
        lang = audit["language"]
        for law in LAWS:
            for k in range(MAIN_SIZE):
                label = f"{PREFIX}/PG{book.number}/{law}/{k}"
                arm = ARMS[k % len(ARMS)]
                draw, used = make_pair(replace(book, forbidden=tuple(blocked)), label, opening)
                text, _ = draw[arm]
                receipt = old[label]
                assert digest(used) == receipt["source_ranges"]
                assert digest(text) == receipt["plaintext_sha256"]
                blocked = merged(blocked + used)
                all_decks[lang, law].append((f"{label}/{arm}", text, receipt["glyph_sha256"]))
        available[lang] = replace(book, forbidden=tuple(blocked))
    return all_decks, available, opening


def geometry(text, passage, label, edit_count=None):
    """Copy a natural passage to E4 and E5 one clock apart, then substitute."""
    generator = rng(f"{label}/edit")
    if edit_count is None:
        edit_count = generator.randint(1, 3)
    edit = generator.randint(68, 80)
    edited = list(passage)
    for p in range(edit - FIRST, edit - FIRST + edit_count):
        edited[p] = generator.choice(ALPHABET.replace(edited[p], ""))
    output = list(text)
    a, b = PAIR
    output[a] = text[a][:FIRST] + passage + text[a][LAST:]
    output[b] = text[b][:FIRST+1] + "".join(edited) + text[b][LAST+1:]
    return output, list(range(edit, edit + edit_count))


def geometry_shuffle(text, opening, edits, label):
    """Shuffle row tails and the copied passage while retaining exact mismatch geometry."""
    generator = rng(f"{label}/matched-shuffle")
    a, b = PAIR
    protected = {a: (FIRST, LAST), b: (FIRST + 1, LAST + 1)}
    output = [list(row) for row in text]
    for i, row in enumerate(text):
        cut = max(n for j, k, n in opening if i in (j, k)) + 1
        lo, hi = protected.get(i, (cut, cut))
        positions = [p for p in range(cut, len(row)) if p < lo or p >= hi]
        letters = [row[p] for p in positions]
        generator.shuffle(letters)
        for p, h in zip(positions, letters, strict=True):
            output[i][p] = h
    for positions in ([p for p in range(FIRST, LAST) if p not in edits], edits):
        cells = [(text[a][p], text[b][p+1]) for p in positions]
        generator.shuffle(cells)
        for p, (x, y) in zip(positions, cells, strict=True):
            output[a][p], output[b][p+1] = x, y
    output = ["".join(row) for row in output]
    assert [p for p in range(FIRST, LAST) if output[a][p] != output[b][p+1]] == edits
    assert all(Counter(x) == Counter(y) for x, y in zip(text, output, strict=True))
    assert forks(output) == opening
    return output


def passage_pool(available, namespace, n):
    """Draw new non-overlapping passages, excluding every reconstructed 1884 draw."""
    reserved = defaultdict(list)
    if namespace == "main":
        # Recreate earlier draws to keep the main passage inventory disjoint.
        for old, count in (("sound", FAULT_SIZE), ("pilot", PILOT_SIZE)):
            allocation = STRATA if old == "pilot" else [STRATA[k % 6] for k in range(count)]
            for lang, law in allocation:
                repetitions = count if old == "pilot" else 1
                for _ in range(repetitions):
                    available[lang].draw(rng(f"cc1886/{old}/{len(reserved[lang])}/PG{available[lang].number}"),
                                         LAST-FIRST, reserved[lang])
    results = defaultdict(list)
    for lang, law in STRATA:
        for _ in range(n):
            generator = rng(f"cc1886/{namespace}/{len(reserved[lang])}/PG{available[lang].number}")
            results[lang, law].append(available[lang].draw(generator, LAST-FIRST, reserved[lang]))
    return results


def toy_control(native):
    passed = faults_detected = edges = 0
    for k in range(64):
        generator = rng(f"cc1886/toy/{k}")
        sites = generator.sample(range(7), 4)
        reset = generator.sample(range(7), 7)
        actions = [generator.sample(range(7), 7) for _ in sites]
        plain = [[generator.randrange(4) for _ in range(n)] for n in LENGTHS]
        plain[0][:12] = [generator.randrange(4) for _ in range(12)]
        plain[1][:10] = plain[0][:10]
        plain[3][4:14] = plain[2][3:13]
        rows = []
        for row in plain:
            state, emitted = reset, []
            for letter in row:
                emitted.append(state[sites[letter]])
                state = [state[p] for p in actions[letter]]
            rows.append(emitted)
        assert forks(rows) == forks(plain)
        true_edges = [((i, s), (j, t)) for i, j in combinations(range(9), 2)
                      for s in range(8) for t in range(8) if plain[i][s] == plain[j][t]]
        checker = Chart(rows, native)
        assert checker.passes(true_edges), ("toy true chart failure", k)
        i, j, depth = next(pair for pair in checker.pairs if pair[2] == 0)
        faults_detected += not checker.passes([*true_edges, ((i, depth), (j, depth))])
        passed += 1
        edges += len(true_edges)
    assert faults_detected == passed
    return dict(passed=passed, true_edges=edges, fork_faults_detected=faults_detected)


def stage1():
    native = detectors()
    toys = toy_control(native)
    allocation, books, opening = decks()
    full = []
    used = defaultdict(list)
    for k in range(FAULT_SIZE):
        check()
        lang, law = STRATA[k % 6]
        base_label, source, _ = allocation[lang, law][k // 6]
        label = f"cc1886/sound/{k}"
        generator = rng(f"cc1886/sound/{len(used[lang])}/PG{books[lang].number}")
        passage = books[lang].draw(generator, LAST-FIRST, used[lang])
        plain, (edit,) = geometry(source, passage, label, 1)
        rows = encode(plain, law, base_label)
        assert forks(rows) == forks(plain) == opening
        observation = blind(rows, native)
        a, b = PAIR
        true = {((a, p), (b, p + 1)) for p in range(FIRST, LAST) if p != edit}
        true.update(((i, p), (j, q)) for (i, p), (j, q) in observation["edges"]
                    if plain[i][p] == plain[j][q])
        checker = Chart(rows, native)
        true_edges = sorted(true)
        assert checker.passes(true_edges), ("full-size true chart failure", k)
        fault = ((a, edit), (b, edit + 1))
        assert plain[a][edit] != plain[b][edit+1]
        guarded = not checker.passes([*true_edges, fault])
        full.append(dict(label=label, language=lang, law=law, true_edges=len(true), edit=edit,
                         passes_true=True, detects_wrong_edge=guarded))
    bad = sum(r["detects_wrong_edge"] for r in full)
    write("STAGE1.json", dict(toy=toys, full_true_passes=len(full), fault_trials=len(full),
                             faults_detected=bad, fault_wilson95=wilson(bad, len(full)), cases=full))


def assess(observed, text, edit):
    """Grade only after the glyph-only candidate list has been computed."""
    false_edges = [e for e in observed["edges"] if text[e[0][0]][e[0][1]] != text[e[1][0]][e[1][1]]]
    true_candidates = [k for k, release in enumerate(observed["releases"])
                       if release["edge"] in false_edges]
    location = []
    for i, j in observed["bridges"]:
        a, b = observed["windows"][i], observed["windows"][j]
        # Positive means the edit is right of the left end or the right start.
        location.append(dict(pair=[i, j], trim_spacing=b["s"] - (a["s"] + a["n"]),
                             direct_pair_conflict=tuple(sorted((i, j))) in observed["cores"],
                             relative_edits=[[p - (a["s"] + a["n"] - 1), p - b["s"]] for p in edit],
                             edit_in_windows=[sum(w["s"] <= p < w["s"] + w["n"] for p in edit)
                                              for w in (a, b)]))
    return dict(blind_sha256=digest(observed), hits=len(observed["windows"]), edges=len(observed["edges"]),
                geometry=bool(observed["bridges"]), conflict=observed["conflict"],
                core_sizes=[len(c) for c in observed["cores"]], core_calls=observed["core_calls"],
                complete_through_four=observed.get("complete_through_four", True),
                false_edges=false_edges, releases=observed["releases"],
                true_release_indices=true_candidates, location=location)


def geometry_trial(native, text, passage, law, label, count, max_attempts):
    natural, edits = geometry(text, passage, label)
    shuffled = geometry_shuffle(natural, forks(text), edits, label)
    first = None
    for attempt in range(max_attempts):
        check()
        key_label = f"{label}/geometry-key/{attempt}"
        rows = encode(natural, law, key_label)
        assert forks(rows) == forks(text)
        hits = native.scan(rows)
        picked = bool(bridges([dict(id=k, i=i, s=s, j=j, t=t, n=n)
                               for k, (i, s, j, t, n) in enumerate(trim(hits))]))
        if attempt == 0 or picked or attempt == max_attempts - 1:
            observed = blind(rows, native, hits)
            assert picked == bool(observed["bridges"])
            if count == 0 and attempt == 0:
                assert scan(rows) == hits
            scored = assess(observed, natural, edits)
            scored["glyph_sha256"] = digest(rows)
        if attempt == 0:
            first = scored
        if picked or attempt == max_attempts - 1:
            control = encode(shuffled, law, key_label)
            assert forks(control) == forks(text)
            control_score = assess(blind(control, native), shuffled, edits)
            control_score["glyph_sha256"] = digest(control)
            return dict(label=label, edits=edits, attempts=attempt+1, first=first,
                        selected=scored, shuffle=control_score)
    raise AssertionError("Missing geometry result")


def intervals(rows):
    n = len(rows)
    failures = sum(r["conflict"] for r in rows)
    return dict(conflicts=failures, decks=n, rate=failures/n if n else None,
                wilson95=wilson(failures, n))


def statistics(rows):
    valid = [r for r in rows if r["geometry"]]
    failures = [r for r in rows if r["conflict"]]
    abutting = [r for r in valid if any(t["trim_spacing"] == 0 for t in r["location"])]
    direct = [dict(conflict=any(t.get("direct_pair_conflict", False) for t in r["location"])) for r in valid]
    return dict(overall=intervals(rows), geometry=intervals(valid),
                exact_abutment=intervals(abutting), direct_split_conflict=intervals(direct),
                core_sizes=dict(Counter(n for r in failures for n in r["core_sizes"])),
                same_geometry_cores=dict(Counter(n for r in valid if r["conflict"] for n in r["core_sizes"])),
                conflict_decks_with_any_release=sum(bool(r["releases"]) for r in failures),
                conflict_decks_with_true_release=sum(bool(r["true_release_indices"]) for r in failures),
                exactly_one_wrong_edge_in_releases=sum(len(r["false_edges"]) == len(r["true_release_indices"]) == 1
                                                       for r in failures),
                geometry_bridge_count=sum(len(r["location"]) for r in valid),
                geometry_bridges_with_edit_in_either_trim=sum(any(t["edit_in_windows"]) for r in valid
                                                              for t in r["location"]),
                geometry_bridges_with_edit_in_both_trims=sum(all(t["edit_in_windows"]) for r in valid
                                                             for t in r["location"]),
                geometry_bridges_with_no_gap=dict(Counter(t["trim_spacing"] for r in valid
                                                          for t in r["location"])))


def stage2(phase, attempts):
    native = detectors()
    allocation, books, opening = decks()
    n = MAIN_SIZE if phase == "main" else PILOT_SIZE
    namespace = "main" if phase == "main" else "pilot"
    passages = passage_pool(books, namespace, n)
    suites = {}
    stacks = defaultdict(list)
    for lang, law in STRATA:
        samples = []
        for k in range(n):
            check()
            base_label, text, glyph_pin = allocation[lang, law][k if phase == "main" else (k + 30) % 40]
            if phase == "main":
                original = encode(text, law, base_label)
                assert digest(original) == glyph_pin
                baseline = assess(blind(original, native), text, [])
            else:
                baseline = None
            label = f"cc1886/{namespace}/{lang}/{law}/{k}"
            packet = geometry_trial(native, text, passages[lang, law][k], law, label, k, attempts)
            if baseline is not None:
                packet["baseline"] = baseline
            samples.append(packet)
        strata = ["first", "selected", "shuffle"]
        if phase == "main":
            strata.append("baseline")
        key = f"{lang}/{law}"
        suites[key] = dict(cases=samples, summaries={s: statistics([x[s] for x in samples]) for s in strata})
        for s in strata:
            stacks[law, s].extend(x[s] for x in samples)
        event(f"{phase}_arm_checkpoint", arm=key, cases=n,
              geometry_first=suites[key]["summaries"]["first"]["geometry"]["decks"],
              geometry_selected=suites[key]["summaries"]["selected"]["geometry"]["decks"],
              selected_conflicts=suites[key]["summaries"]["selected"]["overall"]["conflicts"],
              key_attempts=sum(x["attempts"] for x in samples))
        if phase == "main":
            write(f"MAIN_{lang.upper()}_{law.upper()}.json", suites[key], compact=True)
        else:
            write(f"{phase.upper()}_CASES.json", suites, compact=True)
    pooled = {law: {s: statistics(stacks[law, s]) for s in strata} for law in LAWS}
    write(f"{phase.upper()}_SUMMARY.json", dict(
        attempts_per_case=attempts, cohort=phase, per_arm={k: v["summaries"] for k, v in suites.items()},
        by_move=pooled), compact=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("stage0", "stage1", "pilot", "pilot_fix", "main"))
    args = parser.parse_args()
    command = args.command
    check()
    event(f"{command}_start")
    status = "failed"
    try:
        if command == "stage0":
            stage0()
        elif command == "stage1":
            stage1()
        elif command == "main":
            frozen = read(OUT / "PROTOCOL.json")
            assert all(pin(p["path"]) == p for p in frozen["pins"])
            published = read(OUT / "PUSH.json")
            assert pin(OUT / "PROTOCOL.json") == published["protocol"]
            path = published["protocol"]["path"]
            committed = subprocess.check_output(["git", "show", f'{published["commit"]}:{path}'])
            assert committed == (OUT / "PROTOCOL.json").read_bytes()
            assert subprocess.run(["git", "merge-base", "--is-ancestor", published["commit"],
                                   "origin/main"], check=False).returncode == 0
            stage2("main", frozen["attempts_per_geometry_case"])
        else:
            stage2(command, 1 if command == "pilot" else 24)
        status = "complete"
    finally:
        event(f"{command}_checkpoint", status=status, command_cpu_seconds=round(cpu(), 5))


if __name__ == "__main__":
    main()
