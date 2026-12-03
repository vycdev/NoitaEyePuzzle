"""Audit exact context novelty and test fresh packets with disjoint eight-gram sets."""

import argparse
from collections import Counter

import alphabet_audit
import glyph_prediction
import prepare
import run

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
FIRST = 4000


def grams(text, size):
    return {text[i:i + size] for i in range(len(text) + 1 - size)}


def reserve(taken, windows):
    for row in windows:
        rune, start, stop, _, _ = row["location"]
        taken[rune].append((start, stop))


def generate(edition):
    book = run.public_book(edition)
    text = (prepare.ROOT / prepare.CORPUS[edition]).read_text(encoding="utf-8-sig")
    if edition == "EN":
        _, verse = alphabet_audit.full_verse(text)
        adjusted = prepare.read(GENERATED / "alphabet_EN_input.json")
        book.update(units=adjusted["units"], capacity=adjusted["capacity"])
    else:
        verse = prepare.verse(edition, text)
    source, candidates = prepare.late_book(verse, book["units"])
    taken = glyph_prediction.existing_intervals(edition, source)
    for packet in prepare.read(GENERATED / f"prediction_{edition}_answer.json")["packets"]:
        reserve(taken, packet["windows"])
    if edition == "EN":
        for packet in prepare.read(GENERATED / "alphabet_EN_answer.json")["packets"]:
            if packet["arm"] == "units":
                reserve(taken, packet["windows"])
    substrings = [grams("".join(crib.units), 8) for crib in candidates]
    packets = []
    secrets = []
    sizes = []
    for case in range(FIRST, FIRST + prepare.CASES):
        generator = prepare.rng(edition, case, "source")
        chosen = []
        previous = set()
        for i in range(8):
            eligible = [k for k, crib in enumerate(candidates)
                        if not prepare.overlapping(crib.start, crib.stop, taken[crib.rune])
                        and (i < 6 or not (substrings[k] & previous))]
            if i >= 6:
                sizes.append(len(eligible))
            select = generator.choice(eligible)
            crib = candidates[select]
            taken[crib.rune].append((crib.start, crib.stop))
            chosen.append(crib)
            previous |= substrings[select]
        arms, keys = prepare.generate_case(edition, case, book["units"], chosen, source)
        for arm, rows in arms.items():
            windows = [dict(glyphs=row["glyphs"], length=sum(map(len, row["blocks"])),
                            source="".join(row["blocks"]) if i < 6 else None)
                       for i, row in enumerate(rows)]
            packets.append(dict(case=case, arm=arm, windows=windows))
            answer = dict(case=case, arm=arm, windows=rows, key=keys.get(arm))
            if edition == "EN" and arm == "omissions":
                labels = prepare.chart(prepare.rng(edition, case, "omission-chart"))
                answer["unused_aliases"] = {"È": labels[78:81], "É": labels[81:83]}
            secrets.append(answer)
    shared = dict(edition=edition, units=book["units"], capacity=book["capacity"], selection_counts=sizes)
    prepare.write(GENERATED / f"novel_{edition}_input.json", dict(shared, packets=packets))
    prepare.write(GENERATED / f"novel_{edition}_answer.json", dict(shared, packets=secrets))


def train(edition):
    path = GENERATED / f"novel_{edition}_input.json"
    book = prepare.read(path)
    records = []
    for packet in book["packets"]:
        result = run.train_packet(book["units"], book["capacity"], packet)
        records.append(result)
        print(edition, packet["case"], packet["arm"], round(result["charged"], 3), flush=True)
    artifact = GENERATED / f"novel_{edition}_sealed.json"
    prepare.write(artifact, dict(time=prepare.utc(), input_sha=prepare.sha(path.read_bytes()),
                                 records=records))


def seal():
    artifacts = [GENERATED / f"novel_{edition}_sealed.json" for edition in prepare.ALPHABET]
    files = {path.name: prepare.sha(path.read_bytes()) for path in artifacts}
    prepare.write(RESULTS / "novel_seal.json", dict(time=prepare.utc(), sha256=files))


def novel_text(training, phrase):
    return all(not row["source"].count(phrase) for row in training)


def novel_glyphs(training, phrase):
    return all(tuple(phrase) not in grams(tuple(row["glyphs"]), len(phrase)) for row in training)


def replay_contexts(packet, fit, result):
    looked = []
    training = packet["windows"][:6]
    for i, (chosen, grade) in enumerate(zip(fit["predictions"], result["grades"]), 6):
        proposal = chosen["variable"]
        if not proposal:
            continue
        target = packet["windows"][i]["glyphs"]
        glyphs = target[proposal["start"]:proposal["stop"]]
        text = proposal["context"]
        looked.append(dict(holdout=i, text=text, correct=grade["score"]["correct"],
                           glyphs=glyphs, novel_text=novel_text(training, text),
                           novel_glyphs=novel_glyphs(training, glyphs)))
    return looked


def independent_disjoint(rows):
    texts = ["".join(row["blocks"]) for row in rows]
    for i in (6, 7):
        context = texts[i]
        for j in range(len(context) - 7):
            phrase = context[j:j + 8]
            assert all(text.find(phrase) < 0 for text in texts[:i])


def reveal(edition):
    path = GENERATED / f"novel_{edition}_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "novel_seal.json")["sha256"][path.name]
    sealed = prepare.read(path)
    public = GENERATED / f"novel_{edition}_input.json"
    assert prepare.sha(public.read_bytes()) == sealed["input_sha"]
    book = prepare.read(public)
    secret = prepare.read(GENERATED / f"novel_{edition}_answer.json")
    results = []
    for packet, recorded, answer in zip(book["packets"], sealed["records"], secret["packets"]):
        assert (packet["case"], packet["arm"]) == (recorded["case"], recorded["arm"]) == (answer["case"], answer["arm"])
        if packet["arm"] != "wrong":
            independent_disjoint(answer["windows"])
        if "unused_aliases" in answer:
            expanded = dict(answer["key"], **answer["unused_aliases"])
            assert sorted(g for pool in expanded.values() for g in pool) == list(range(83))
            assert [len(expanded[ch]) for ch in book["units"][:28]] == book["capacity"]
            for row in answer["windows"]:
                assert all(g in expanded[s[p]] for g, s, p in zip(row["glyphs"], row["blocks"], row["emission"]))
        result = run.reveal_packet(book, packet, answer, recorded)
        contexts = replay_contexts(packet, recorded, result)
        if packet["arm"] == "units":
            assert all(c["novel_text"] and c["novel_glyphs"] for c in contexts if c["correct"])
        results.append(dict(case=packet["case"], arm=packet["arm"], qualified=result["qualified"],
                            uncertain=result["uncertain"], cpu=result["charged"], contexts=contexts,
                            joint={model: cell["status"] for model, cell in result["detail"].items()}))
    assert len(results) == 4 * prepare.CASES
    prepare.write(RESULTS / f"novel_{edition}.json", dict(time=prepare.utc(), records=results,
                                                       selection_counts=book["selection_counts"]))


def primary_audit():
    values = {}
    for edition in prepare.ALPHABET:
        path = GENERATED / f"primary_{edition}_sealed.json"
        assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "seal.json")["sha256"][path.name]
        sealed = prepare.read(path)["records"]
        grade = prepare.read(GENERATED / f"primary_{edition}_graded.json")["records"]
        data = run.public_book(edition)
        rows = []
        for packet, record, result in zip(data["packets"], sealed, grade):
            contexts = replay_contexts(packet, record, result)
            if contexts:
                rows.append(dict(case=packet["case"], arm=packet["arm"], contexts=contexts))
        values[edition] = rows
    prepare.write(RESULTS / "primary_novelty.json", dict(time=prepare.utc(), editions=values))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "train", "seal", "reveal", "audit"))
    parser.add_argument("edition", choices=prepare.ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage in ("generate", "train", "reveal"):
        {"generate": generate, "train": train, "reveal": reveal}[args.stage](args.edition)
    else:
        {"seal": seal, "audit": primary_audit}[args.stage]()


if __name__ == "__main__":
    main()
