"""Audit a wider direct-gradation ending menu and its optimistic coverage."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
import random
import time
import unicodedata

from audit import ALTS, LABELS, all_cuts as old_cuts, direct_sites, edge_index, group
from audit import independent_score, intervals, load
from gradation import ARMS, BULK, RESULTS, utc, write
from prose import SOURCE, read_prose
from replay import physical_tokens
from sweep import ALL as OLD_PROFILES


STRONG = ("NomSing", "Par", "Ess")
WEAK = ("Gen", "Ine", "Ela", "NomPlur", "Ade", "Abl", "All", "Tra")
END = {
    "back": dict(zip(STRONG + WEAK, ("", "A", "NA", "N", "SSA", "STA", "T", "LLA", "LTA", "LLE", "KSI"))),
    "front": dict(zip(STRONG + WEAK, ("", "Ä", "NÄ", "N", "SSÄ", "STÄ", "T", "LLÄ", "LTÄ", "LLE", "KSI"))),
}
LITERALS = sorted({suffix for d in END.values() for suffix in d.values()}, key=lambda val: (-len(val), val))
PROFILES = {(side, alt, one, two) for side in END for alt in range(len(ALTS))
            for one in STRONG for two in WEAK}


def harmony(stem):
    front = not set(stem).isdisjoint("ÄÖY")
    back = not set(stem).isdisjoint("AOU")
    return None if front and back else ("back" if back else "front")


@lru_cache(maxsize=None)
def cuts(word, mode):
    if mode == "old":
        prior = old_cuts(word)[1]
        if prior:
            stem, side, index = prior
            return ((stem, side, ("Gen", "Par", "Ine", "Ela")[index]),)
        return ()
    matching = [suffix for suffix in LITERALS if word.endswith(suffix)]
    if mode == "longest":
        matching = matching[:1]
    parses = []
    for suffix in matching:
        stem = word[:len(word) - len(suffix)]
        if stem and stem[-1] in "AEIOUYÄÖ":
            side = harmony(stem)
            if side:
                parses.extend((stem, side, role) for role, literal in END[side].items() if literal == suffix)
    return tuple(parses)


def index_words(words, mode):
    inventory = defaultdict(lambda: defaultdict(list))
    for position, word in enumerate(words):
        for stem, _, role in cuts(word, mode):
            inventory[stem][role].append(position)
    return inventory


def true_edges(inventory, licenses):
    pairs = set()
    for stem, endings in inventory.items():
        if set(endings).isdisjoint(STRONG):
            continue
        side = harmony(stem)
        for a, b, alt, left, right in edge_index(stem, 1, 1):
            if stem != a or b not in inventory:
                continue
            for p in set(endings).intersection(STRONG):
                for q in set(inventory[b]).intersection(WEAK):
                    if (side, alt, p, q) in licenses:
                        pairs.add((a, b, alt, left, right, p, q))
    return pairs


def train(records):
    inventory = index_words([row[-1] for row in records if row[0] <= 20], "longest")
    profiles = defaultdict(set)
    for a, b, alt, left, right, p, q in true_edges(inventory, PROFILES):
        assert (a, b, alt, left, right) in direct_sites(a, b, 1, 1)
        profiles[harmony(a), alt, p, q].add((a, b))
    return profiles


def packet_score(words, licenses):
    inventory = index_words(words, "longest")
    neighbors = {stem: {stem} for stem in inventory}
    sites = set().union(*(edge_index(stem, 1, 1) for stem in inventory))
    for a, b, *_ in sites:
        if a in neighbors and b in neighbors and neighbors[a] is not neighbors[b]:
            group = neighbors[a] | neighbors[b]
            for member in group:
                neighbors[member] = group
    roots = {stem: min(members) for stem, members in neighbors.items()}
    opportunities, hit_families = set(), set()
    witnesses = {}
    for a, b, alt, left, right in sites:
        side = harmony(a)
        roles_a, roles_b = inventory.get(a, {}), inventory.get(b, {})
        family = roots[a] if a in roots else roots[b]
        union = roles_a.keys() | roles_b.keys()
        for p in union.intersection(STRONG):
            for q in union.intersection(WEAK):
                if (side, alt, p, q) not in licenses:
                    continue
                opportunities.add(family)
                if p in roles_a and q in roles_b:
                    hit_families.add(family)
                    candidate = (roles_a[p][0], roles_b[q][0], p, q, left, right)
                    witnesses[family, alt] = min(candidate, witnesses.get((family, alt), candidate))
    result = {"opportunities": len(opportunities), "hits": len(hit_families),
              "witnesses": [[LABELS[alt], family, *value] for (family, alt), value in sorted(witnesses.items())]}
    return result, roots


def shuffle(words, mode, seed, roots):
    groups = defaultdict(list)
    rng = random.Random(seed)
    for index, word in enumerate(words):
        parses = cuts(word, "longest")
        if parses:
            assert len(parses) == 1
            stem, side, role = parses[0]
            key = roots[stem] if mode == "grade" else (side, len(stem), len(END[side][role]))
            groups[key].append((index, stem, side, role))
    output = words.copy()
    recuts = changed = 0
    for slots in groups.values():
        if mode == "ending" and len({roots[slot[1]] for slot in slots}) < 2:
            continue
        labels = [slot[1 if mode == "grade" else 3] for slot in slots]
        original = Counter(labels)
        rng.shuffle(labels)
        assert Counter(labels) == original
        for (index, stem, side, role), label in zip(slots, labels):
            new_stem, new_role = (label, role) if mode == "grade" else (stem, label)
            output[index] = new_stem + END[side][new_role]
            recuts += cuts(output[index], "longest") != ((new_stem, side, new_role),)
            changed += output[index] != words[index]
    assert sum(map(len, words)) == sum(map(len, output)) == 1027
    return output, {"recuts": recuts, "changed": changed}


def make_positions(rows, mode, licenses):
    words = [row[-1] for row in rows]
    inventory = index_words(words, mode)
    pairs = []
    for a, b, alt, left, right, p, q in true_edges(inventory, licenses):
        assert (a, b, alt, left, right) in direct_sites(a, b, 1, 1)
        pairs.append((inventory[a][p], inventory[b][q]))
    return pairs


def exists(pairs, start, stop):
    for a, b in pairs:
        i, j = bisect_left(a, start), bisect_left(b, start)
        if i == len(a) or j == len(b) or a[i] >= stop or b[j] >= stop:
            continue
        if (a[i] != b[j] or (i + 1 < len(a) and a[i + 1] < stop)
                or (j + 1 < len(b) and b[j + 1] < stop)):
            return True
    return False


def direct_hit(words, mode, licenses):
    inventory = index_words(words, mode)
    for a, b, alt, _, _, p, q in true_edges(inventory, licenses):
        assert any(first == a and second == b and alt == grade
                   for first, second, grade, _, _ in direct_sites(a, b, 1, 1))
        if any(i != j for i in inventory[a][p] for j in inventory[b][q]):
            return True
    return False


def max_disjoint(bounds):
    stop = 0
    greedy = 0
    endpoints = []
    optimum = [0]
    for a, b in bounds:
        if a >= stop:
            greedy += 1
            stop = b
        compatible = bisect_right(endpoints, a)
        endpoints.append(b)
        optimum.append(max(optimum[-1], optimum[compatible] + 1))
    assert greedy == optimum[-1]
    return greedy


def oracle(books, mode, licenses):
    indexes = {rune: make_positions(rows, mode, licenses) for rune, rows in books.items()}
    supported = defaultdict(list)
    checked = 0
    windows = list(intervals(books, 1027))
    for i, (rune, start, stop) in enumerate(windows):
        hit = exists(indexes[rune], start, stop)
        if hit:
            supported[rune].append((start, stop))
        if i % 137 == 0:
            words = [r[-1] for r in books[rune][start:stop]]
            assert sum(map(len, words)) == 1027
            if mode == "old":
                independent, _, _ = independent_score(words, OLD_PROFILES, widths=(1, 1), check_pairs=True)
                assert hit == bool(independent["hits"])
            else:
                assert hit == direct_hit(words, mode, licenses)
            checked += 1
    return {"hit_windows": sum(map(len, supported.values())),
            "disjoint_hit_windows": sum(max_disjoint(bounds) for bounds in supported.values()),
            "all_windows": len(windows), "replay_windows": checked}


def annotated_match(first, second, role_a, role_b, raw):
    outcomes = []
    for record, role in ((first, role_a), (second, role_b)):
        fields = raw[record[0] - 1].split("\t")
        assert int(fields[0]) == record[2] and fields[1].upper() == record[-1]
        assert fields[2].casefold() == record[3] and fields[3] == record[4]
        features = dict(pair.split("=", 1) for pair in fields[5].split("|") if "=" in pair)
        case, number = features.get("Case"), features.get("Number")
        required_number = {"NomSing": "Sing", "NomPlur": "Plur"}.get(role)
        if required_number:
            outcomes.append(case == "Nom" and number == required_number)
        else:
            outcomes.append(case == role)
    if None in (first[-2], second[-2]):
        return "missing"
    okay = first[3:5] == second[3:5] and first[4] in {"NOUN", "PROPN", "ADJ", "NUM", "PRON"}
    return "corroborated" if okay and all(outcomes) else "unconfirmed"


def run():
    started = utc()
    begin = time.monotonic()
    _, fi = physical_tokens()
    fi_holdout = {rune: rows for rune, rows in group(fi).items() if 26 <= rune < 50}
    pud = read_prose()
    raw_pud = unicodedata.normalize("NFC", SOURCE.read_text(encoding="utf-8")).splitlines()
    training = train(fi)
    old = {(side, alt, "Par", ("Gen", "Par", "Ine", "Ela")[role]) for side, alt, role in OLD_PROFILES}
    sources = {"verse": fi_holdout, "prose": {0: pud}}
    output = {"started_utc": started, "licenses": [[*key, sorted(rows)] for key, rows in sorted(training.items())],
              "oracle": {}, "packets": {}}
    for source, book in sources.items():
        output["oracle"][source] = {
            "W128 open 1/1": oracle(book, "old", old),
            "broader learned": oracle(book, "longest", training),
            "broader open": oracle(book, "longest", PROFILES),
            "all cuts open": oracle(book, "all", PROFILES),
        }
        print(source, output["oracle"][source], flush=True)
    verse = load(BULK / "test_words.json")
    prose_windows = load(RESULTS / "prose.json")["selected"]
    for name in sources:
        source = [p["finnish"] for p in verse] if name == "verse" else [
            [row[-1] for row in pud[a:b]] for a, b in prose_windows]
        seed = 2078102 if name == "verse" else 2078302
        output["packets"][name] = {}
        for policy, menu in (("learned", training), ("open", PROFILES)):
            counts = defaultdict(Counter)
            semantics = defaultdict(Counter)
            packets = []
            for i, (words, english) in enumerate(zip(source, verse)):
                entry, roots = packet_score(words, menu)
                scores = {"finnish": entry, "english": packet_score(english["english"], menu)[0]}
                mobility = {}
                for delta, mode in enumerate(("ending", "grade")):
                    changed, mobility[mode] = shuffle(words, mode, seed + 2 * i + delta, roots)
                    scores[mode] = packet_score(changed, menu)[0]
                for arm in ARMS:
                    n, h = scores[arm]["opportunities"], scores[arm]["hits"]
                    counts[arm]["abstain" if n < 5 else ("pass" if h else "fail")] += 1
                    counts[arm]["packets_with_hits"] += h > 0
                    counts[arm]["hits"] += h
                    counts[arm]["opportunities"] += n
                assert bool(entry["hits"]) == direct_hit(words, "longest", menu)
                for alt, _, a, b, p, q, left, right in entry["witnesses"]:
                    s, _, _ = cuts(words[a], "longest")[0]
                    w, _, _ = cuts(words[b], "longest")[0]
                    assert (s, w, LABELS.index(alt), left, right) in direct_sites(s, w, 1, 1)
                    if name == "prose":
                        start = prose_windows[i][0]
                        status = annotated_match(pud[start + a], pud[start + b], p, q, raw_pud)
                        semantics[alt][status] += 1
                packets.append({"scores": scores, "mobility": mobility})
            output["packets"][name][policy] = {"decisions": counts, "annotations": semantics, "packets": packets}
            print(name, policy, counts, semantics, flush=True)
    output["finished_utc"] = utc()
    output["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "nominal.json", output)


if __name__ == "__main__":
    run()
