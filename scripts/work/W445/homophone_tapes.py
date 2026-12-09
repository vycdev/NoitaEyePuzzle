"""Re-encode the wide exposure sources using all 71 ordinary label slots."""

from collections import Counter
import hashlib
import time

from make_tapes import BULK, NOTE, TAGS, load, load_words, rng_for, store


SEED = "20261209:W445:homophone"
MODES = ("reset", "stagger")


def widths(words):
    corpus = ["".join(rune) for rune in words.values()]
    doubles = {a for tape in corpus for a, b in zip(tape, tape[1:]) if a == b}
    order = sorted(set("".join(corpus)))
    sizes = {letter: 1 + (letter in doubles) for letter in order}
    training = Counter("".join("".join(words[index]) for index in range(1, 17)))
    remaining = 71 - sum(sizes.values())
    assert remaining >= 0
    for _ in range(remaining):
        best = order[0]
        for letter in order[1:]:
            if training[letter] * (sizes[best] + 1) > training[best] * (sizes[letter] + 1):
                best = letter
        sizes[best] += 1
    return sizes


def allocate(chart, sizes, seed):
    held = {chart[tag] for tag in TAGS}
    ordinary = [i for i in range(83) if i not in held]
    seed.shuffle(ordinary)
    result = {}
    start = 0
    for letter, size in sizes.items():
        result[letter] = ordinary[start:start + size]
        start += size
    assert start == 71
    return result


def emit(tape, naming, chart, phase):
    old_names = {label: tag for tag, label in naming.items()}
    counters = dict(phase)
    output = []
    for label in tape:
        ordinary = old_names[label]
        if ordinary in counters:
            bank = chart[ordinary]
            output.append(bank[counters[ordinary] % len(bank)])
            counters[ordinary] += 1
        else:
            assert ordinary in TAGS
            output.append(label)
    assert all(a != b for a, b in zip(output, output[1:]))
    return output


def main():
    start = time.monotonic()
    note = NOTE.read_text().split("## Follow-up 7 —", 1)[1].split("\n## ", 1)[0].strip()
    assert SEED in note and "before creating" in note
    base = load(BULK / "exposure_tapes.json")
    provenance = load(BULK / "exposure_truth.json")
    book_widths = {edition: widths(load_words(edition)[0]) for edition in ("EN", "FI")}
    cohorts = []
    charts = {}
    for ticket, (prior, profile) in provenance["lookup"].items():
        if profile != "wide":
            continue
        edition, packet, arm = provenance["wide"]["lookup"][prior]
        source = provenance["wide"]["editions"][edition][packet]
        chart = allocate(source["naming"], book_widths[edition],
                         rng_for(SEED, "naming", edition, packet))
        charts[f"{edition}:{packet}"] = chart
        for mode in MODES:
            altered = []
            for body, tape in enumerate(base[ticket]):
                rng = rng_for(SEED, "phase", edition, packet, body)
                phase = {letter: rng.randrange(len(bank)) if mode == "stagger" else 0
                         for letter, bank in chart.items()}
                altered.append(emit(tape, source["naming"], chart, phase))
            cohorts.append((ticket, mode, altered))
    rng_for(SEED, "tickets").shuffle(cohorts)
    views, lookup = {}, {}
    for index, (prior, mode, altered) in enumerate(cohorts):
        key = f"h{index:03d}"
        views[key] = altered
        lookup[key] = [prior, mode]
    store(BULK / "homophone_tapes.json", views)
    store(BULK / "homophone_truth.json", {
        "lookup": lookup, "widths": book_widths, "charts": charts,
        "protocol_sha256": hashlib.sha256(note.encode()).hexdigest(),
    })
    print(f"{len(views)} homophone tickets in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
