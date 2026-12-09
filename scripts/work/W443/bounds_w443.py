"""Certify chart ambiguity across all subsets of externally supplied words."""

import argparse
from collections import Counter
from pathlib import Path
import time

from protocol import ALPHABET, BULK, GENRES, NOTE, RESULTS, ROOT, SUFFIXES, rng, w380
from run_w443 import certified, ledger, limits, read, store
from donors import primary_inputs
from packets import dump
from replay import naming_menu
from replay443 import literal_slots, parse_books, parse_lexicon
from score import tables_for
from scorer import encoded, lexicon

STAGE_CPU = 30.0
DICTIONARIES = ("grimm", "kalevala", "union", "attested")


def binary_oracle():
    draw = rng("capacity-oracle")
    checked = 0
    for _ in range(128):
        size = draw.randrange(2, 8)
        height = draw.randrange(1, 9)
        board = [[draw.randrange(2) for _ in range(size)] for _ in range(height)]
        gold = draw.randrange(size)
        expected = set(range(size))
        for word in board:
            if word[gold]:
                expected.intersection_update(i for i, hit in enumerate(word) if hit)
        never_behind = set(range(size))
        unique_subset = False
        for mask in range(1 << height):
            scores = [sum(board[w][j] for w in range(height) if mask & (1 << w)) for j in range(size)]
            never_behind.intersection_update(j for j, score in enumerate(scores) if score >= scores[gold])
            unique_subset |= scores[gold] > max(score for j, score in enumerate(scores) if j != gold)
            checked += 1
        assert never_behind == expected and unique_subset == (expected == {gold})
    return checked


def dictionaries(books):
    prose, verse = books["prose"][:16], books["verse"][:16]
    corpora = dict(grimm=prose, kalevala=verse, union=prose + verse, attested=prose)
    fast, literal, counts = {}, {}, {}
    endings = [ending for group in SUFFIXES for ending in group]
    for name in DICTIONARIES:
        words, stems = lexicon(corpora[name])
        literal_words, literal_stems = parse_lexicon(corpora[name])
        assert (words, stems) == (literal_words, literal_stems)
        if name == "attested":
            fast[name] = {encoded(word) for word in words}
            literal[name] = lambda word, forms=literal_words: word in forms
        else:
            fast[name] = {encoded(stem + ending) for stem in stems for ending in endings}
            literal[name] = lambda word, vocabulary=literal_stems: any(
                word.endswith(ending) and word[:-len(ending)] in vocabulary for ending in endings)
        counts[name] = dict(forms=len(fast[name]), stems=len(stems) if name != "attested" else None)
    return fast, literal, counts


def case(answer, books, fast, literal, deadline):
    ring = answer["ring"]
    hidden_names = answer["hidden_names"] if "hidden_names" in answer else answer["names"]
    sites = [site for site, used in enumerate(ring["bank"]) if used]
    disclosure = dict(language="FI", sites=sites, mapping=w380.disclose(ring, hidden_names),
                      hidden_names=hidden_names)
    tables = tables_for(disclosure)[1]
    charts = naming_menu(disclosure)[1]
    gold, = [j for j, chart in enumerate(charts)
             if all(name == ring["lambda_"][site] for site, name in chart.items())]
    tape = bytes.fromhex(answer["truth"])
    slots = literal_slots(books[answer["genre"]], answer["positions"])
    named_complete = "".join(ALPHABET[ring["lambda_"][site]] for site in tape)
    expected = "".join(books[answer["genre"]][section - 1][start:start + width]
                       for section, start, width in answer["positions"])
    assert named_complete == expected
    words = [bytes(tape[i] for i in word) for body in slots for word in body]
    named_words = [[word.translate(table) for table in tables] for word in words]
    direct = [["".join(ALPHABET[chart[v]] for v in raw) for raw in words] for chart in charts]
    cells = {}
    for name in DICTIONARIES:
        vocabulary = fast[name]
        masks = [sum((word in vocabulary) << j for j, word in enumerate(variants)) for variants in named_words]
        gold_hits = [i for i, mask in enumerate(masks) if mask & (1 << gold)]
        survivors = (1 << len(charts)) - 1
        for i in gold_hits:
            survivors &= masks[i]
        rivals = [j for j in range(len(charts)) if survivors & (1 << j)]
        independently = [j for j, words_for_chart in enumerate(direct)
                         if all(not literal[name](g) or literal[name](r)
                                for g, r in zip(direct[gold], words_for_chart))]
        assert rivals == independently
        assert all((mask & (1 << j) != 0) == literal[name](direct[j][i])
                   for i, mask in enumerate(masks) for j in range(len(charts)))
        cells[name] = dict(gold_hits=len(gold_hits), survivors=len(rivals), isolatable=rivals == [gold],
                           informative=sum(mask != (1 << len(charts)) - 1 for mask in (masks[i] for i in gold_hits)),
                           invariant_rivals=sum(all(bool(mask & (1 << gold)) == bool(mask & (1 << j))
                                                    for mask in masks) for j in rivals) - 1)
        w380.check(deadline)
    return cells, len(words)


def run(digest):
    begun = time.monotonic()
    sealed = certified("limited_sealed", digest)
    ready = read(sealed["ready"])
    original = read(read(ready["freeze"])["primary"])
    new_pin = w380.pin(BULK / "limited_answers.json.gz")
    assert new_pin["sha256"] == ready["evaluator_sha256"]
    note = BULK / "capacity_protocol.md"
    with note.open("xb") as file:
        file.write(NOTE.read_bytes())
    frozen = store("capacity_freeze", dict(note=w380.pin(note), script=w380.pin(Path(__file__)),
                                           limited=w380.pin(ledger("limited_sealed")), cpu=STAGE_CPU))
    books = parse_books()
    vocab, literal, counts = dictionaries(books)
    cases = dict(primary=list(primary_inputs(original).values()),
                 limited=[row["known"] for row in read(new_pin).values() if row.get("known") is not None])
    rows = []
    for cohort, packets in cases.items():
        for answer in packets:
            row = dict(cohort=cohort, genre=answer["genre"], packet=answer["packet"], status="unresolved")
            if "truth" in answer:
                output, used = limits(STAGE_CPU, lambda deadline: case(answer, books, vocab, literal, deadline))
                if output is not None:
                    cells, words = output
                    row.update(status="complete", words=words, models=cells)
                row["cpu"] = used
            rows.append(row)
    summaries = {}
    for cohort in cases:
        for genre in GENRES:
            sub = [row for row in rows if row["cohort"] == cohort and row["genre"] == genre and row["status"] == "complete"]
            cell = summaries.setdefault(cohort, {}).setdefault(genre, {})
            for name in DICTIONARIES:
                cell[name] = dict(complete=len(sub), isolated=sum(row["models"][name]["isolatable"] for row in sub),
                                  survivor_sizes=dict(Counter(row["models"][name]["survivors"] for row in sub)),
                                  no_hits=sum(not row["models"][name]["gold_hits"] for row in sub),
                                  informative=sum(row["models"][name]["informative"] for row in sub))
    oracle = binary_oracle()
    dump(RESULTS / "capacity.json", dict(rows=rows, summary=summaries, dictionaries=counts, oracle_subsets=oracle,
                                         utc=w380.utc(), freeze=frozen, wall_seconds=time.monotonic() - begun))
    print(summaries, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("digest")
    run(cli.parse_args().digest)
