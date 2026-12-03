"""Run the frozen W150 screen on fresh English packets with the full verse alphabet."""

import argparse
import itertools
import unicodedata

import glyph_prediction
import prepare
import run
import source_audit

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
FIRST = 3000
EN = "EN"


def full_verse(text):
    lines = text.splitlines()
    old = prepare.independent_verse(EN, text)

    def words(line):
        normalized = unicodedata.normalize("NFC", unicodedata.normalize("NFC", line).upper())
        return tuple("".join(group) for alphabetic, group in itertools.groupby(normalized, str.isalpha)
                     if alphabetic)

    all_letters = {rune: [(line, words(lines[line - 1])) for line, _ in old[rune]] for rune in old}
    return old, all_letters


def generate():
    data = (prepare.ROOT / prepare.CORPUS[EN]).read_text(encoding="utf-8-sig")
    previous, full = full_verse(data)
    alphabet = "".join(sorted({letter for lines in full.values() for _, words in lines
                               for word in words for letter in word}))
    assert alphabet == prepare.ALPHABET[EN] + "ÈÉ"
    assert all(previous[rune] == full[rune] for rune in range(26, 51))
    inventory = source_audit.independent_inventory(full, alphabet)
    old_inventory = prepare.inventory(EN, previous)
    assert inventory[:len(alphabet)] == list(alphabet)
    source, candidates = prepare.late_book(full, inventory)
    _, original = prepare.late_book(previous, old_inventory)
    old = {(row.rune, row.start): row.units for row in original}
    new = {(row.rune, row.start): row.units for row in candidates}
    earlier = glyph_prediction.existing_intervals(EN, source)
    last = prepare.read(GENERATED / "prediction_EN_answer.json")
    for packet in last["packets"]:
        for window in packet["windows"]:
            rune, start, stop, _, _ = window["location"]
            earlier[rune].append((start, stop))
    public = []
    private = []
    for case in range(FIRST, FIRST + prepare.CASES):
        cribs = prepare.choose_cribs(candidates, earlier, prepare.rng(EN, case, "source"))
        arms, keys = prepare.generate_case(EN, case, inventory, cribs, source)
        omission_chart = prepare.chart(prepare.rng(EN, case, "omission-chart"))
        extra = {"È": omission_chart[78:81], "É": omission_chart[81:83]}
        assert all(g not in {x for pool in keys["omissions"].values() for x in pool} for pool in extra.values() for g in pool)
        for arm, rows in arms.items():
            windows = [dict(glyphs=row["glyphs"], length=sum(map(len, row["blocks"])),
                            source="".join(row["blocks"]) if i < 6 else None)
                       for i, row in enumerate(rows)]
            public.append(dict(case=case, arm=arm, windows=windows))
            answer = dict(case=case, arm=arm, windows=rows, key=keys.get(arm))
            if arm == "omissions":
                answer["unused_aliases"] = extra
            private.append(answer)
    stats = dict(candidates_original=len(original), candidates_full=len(candidates),
                 matched_line_starts=len(set(old) & set(new)), changed_segmentations=sum(
                     old[key] != new[key] for key in old.keys() & new.keys()),
                 removed_eligibility=len(old.keys() - new.keys()), added_eligibility=len(new.keys() - old.keys()),
                 added_units=sorted(set(inventory) - set(old_inventory)),
                 removed_units=sorted(set(old_inventory) - set(inventory)))
    shared = dict(edition=EN, units=inventory, capacity=prepare.capacity(EN) + [3, 2], stats=stats)
    prepare.write(GENERATED / "alphabet_EN_input.json", dict(shared, packets=public))
    prepare.write(GENERATED / "alphabet_EN_answer.json", dict(shared, packets=private))


def train():
    path = GENERATED / "alphabet_EN_input.json"
    book = prepare.read(path)
    records = []
    for packet in book["packets"]:
        result = run.train_packet(book["units"], book["capacity"], packet)
        records.append(result)
        print(packet["case"], packet["arm"], round(result["charged"], 3), flush=True)
    artifact = GENERATED / "alphabet_EN_sealed.json"
    prepare.write(artifact, dict(time=prepare.utc(), input_sha=prepare.sha(path.read_bytes()),
                                 records=records))
    prepare.write(RESULTS / "alphabet_seal.json",
                  dict(time=prepare.utc(), sha256=prepare.sha(artifact.read_bytes())))


def reveal():
    path = GENERATED / "alphabet_EN_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "alphabet_seal.json")["sha256"]
    sealed = prepare.read(path)
    public = GENERATED / "alphabet_EN_input.json"
    assert prepare.sha(public.read_bytes()) == sealed["input_sha"]
    book = prepare.read(public)
    secret = prepare.read(GENERATED / "alphabet_EN_answer.json")
    results = []
    for packet, recorded, answer in zip(book["packets"], sealed["records"], secret["packets"]):
        assert (packet["case"], packet["arm"]) == (recorded["case"], recorded["arm"]) == (answer["case"], answer["arm"])
        if packet["arm"] == "omissions":
            expanded = dict(answer["key"], **answer["unused_aliases"])
            assert [len(expanded[letter]) for letter in book["units"][:28]] == book["capacity"]
            assert sorted(glyph for pool in expanded.values() for glyph in pool) == list(range(83))
            for row in answer["windows"]:
                assert all(g in expanded[s[p]] for g, s, p in zip(row["glyphs"], row["blocks"], row["emission"]))
        result = run.reveal_packet(book, packet, answer, recorded)
        results.append(dict(case=packet["case"], arm=packet["arm"], qualified=result["qualified"],
                            uncertain=result["uncertain"], cpu=result["charged"],
                            training={model: info["status"] for model, info in recorded["inferred"].items()},
                            joint={model: info["status"] for model, info in result["detail"].items()},
                            predictions=recorded["predictions"], grades=result["grades"]))
    assert len(results) == 4 * prepare.CASES
    prepare.write(RESULTS / "alphabet_EN.json", dict(time=prepare.utc(), alphabet=book["units"][:28],
                                                     stats=book["stats"], results=results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "train", "reveal"))
    args = parser.parse_args()
    {"generate": generate, "train": train, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
