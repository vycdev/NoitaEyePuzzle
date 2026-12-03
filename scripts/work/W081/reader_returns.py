"""W081's frozen eight-packet same-reader return benchmark."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import re
from subprocess import check_output
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BOOK_HASH = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
GENERATED = ROOT / "generated/work_W081"
RESULTS = ROOT / "results/work/W081"
SEEDS = range(2026120308101, 2026120308109)
SCAN_CAP = 50_000


def utc():
    return check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, sort_keys=True, indent=2)
        stream.write("\n")


def project_rune():
    raw = BOOK.read_bytes()
    assert sha256(raw).hexdigest() == BOOK_HASH
    lines = raw.decode("utf-8").splitlines()
    heading = lines.index("RUNE II.")
    end = lines.index("RUNE III.", heading + 1)
    subtitle = next(i for i in range(heading + 1, end) if lines[i].strip())
    assert lines[subtitle] == "WAINAMOINEN’S SOWING."
    letters = re.findall("[A-Z]", "".join(lines[subtitle + 1:end]).upper())
    return tuple((ord(letter) - ord("A")) % 4 for letter in letters)


def sample_key(seed, degree):
    rng = random.Random(seed)
    actions = []
    for _ in range(4):
        destinations = list(range(degree))
        rng.shuffle(destinations)
        actions.append(tuple(destinations))
    return tuple(actions)


def deck_reads(source, actions, reader=0):
    deck = list(range(len(actions[0])))
    reads = [deck[reader]]
    for action in source:
        after = [None] * len(deck)
        for card, destination in zip(deck, actions[action]):
            after[destination] = card
        deck = after
        reads.append(deck[reader])
    return reads


def chronological_image(word, actions, reader=0):
    position = reader
    for action in word:
        position = actions[action][position] if action >= 0 else actions[~action].index(position)
    return position


def inverse(word):
    return tuple(~action for action in reversed(word))


def windows(source, start, stop, lengths=range(3, 9)):
    for left in range(start, stop):
        for length in lengths:
            end = left + length
            if end <= stop:
                yield left, end, source[left:end]


def select_packet(source, reads):
    training = []
    holdout = []
    excluded = set()
    seen = set()
    scan_end = 0
    training_scans = 0
    holdout_scans = 0
    for left, end, word in windows(source, 0, len(source)):
        training_scans += 1
        scan_end = max(scan_end, end)
        if reads[left] == reads[end] and word not in excluded:
            excluded.update((word, inverse(word)))
            training.append((left, end, word))
        if len(training) == 12 or training_scans >= SCAN_CAP:
            break

    if len(training) == 12 and training_scans < SCAN_CAP:
        for left, end, word in windows(source, scan_end, len(source)):
            holdout_scans += 1
            if word not in seen and word not in excluded:
                seen.add(word)
                holdout.append((left, end, word))
            if len(holdout) == 48 or training_scans + holdout_scans >= SCAN_CAP:
                break
    return training, holdout, [training_scans, holdout_scans], scan_end


def corrupt_words(words):
    return [
        word if index % 2 else (*word[:-1], (word[-1] + 1) % 4)
        for index, word in enumerate(words)
    ]


def raw_loop_graph(words):
    edges = []
    next_vertex = 1
    for word in words:
        source = 0
        for offset, label in enumerate(word):
            if offset == len(word) - 1:
                destination = 0
            else:
                destination = next_vertex
                next_vertex += 1
            edges.extend(((source, label, destination), (destination, ~label, source)))
            source = destination
    return next_vertex, edges


def folded_graph(words):
    """Quotient the loop graph by deterministic forward and reverse transitions."""
    vertex_count, edges = raw_loop_graph(words)
    parents = list(range(vertex_count))

    def representative(vertex):
        while parents[vertex] != vertex:
            parents[vertex] = parents[parents[vertex]]
            vertex = parents[vertex]
        return vertex

    while True:
        transition = {}
        merged = False
        for source, label, destination in edges:
            key = representative(source), label
            destination = representative(destination)
            previous = representative(transition.setdefault(key, destination))
            if previous != destination:
                low, high = sorted((previous, destination))
                parents[high] = low
                merged = True
        if not merged:
            return transition


def graph_endpoint(graph, word):
    vertex = 0
    for label in word:
        vertex = graph.get((vertex, label))
        if vertex is None:
            break
    return vertex


def prepare():
    start = perf_counter()
    source = project_rune()
    packets = []
    answers = []
    for seed in SEEDS:
        actions = sample_key(seed, degree=11)
        emits = deck_reads(source, actions)
        training, holdout, counts, boundary = select_packet(source, emits)
        packets.append({"seed": seed, "training": training, "holdout": holdout,
                        "scanned": counts, "holdout_start": boundary})
        answers.append({"seed": seed, "actions": actions,
                        "withheld_endpoints": [(emits[left], emits[end]) for left, end, _ in holdout]})
    write(GENERATED / "primary_inputs.json", packets)
    write(GENERATED / "primary_answers.json", answers)
    return {"rune_length": len(source), "seconds": perf_counter() - start}


def predict():
    start = perf_counter()
    packets_file = GENERATED / "primary_inputs.json"
    predictions = []
    for packet in read(packets_file):
        words = [tuple(row[2]) for row in packet["training"]]
        holdout = [tuple(row[2]) for row in packet["holdout"]]
        graphs = {"true": folded_graph(words), "corrupt": folded_graph(corrupt_words(words))}
        menus = {name: [i for i, word in enumerate(holdout) if graph_endpoint(graph, word) == 0]
                 for name, graph in graphs.items()}
        literal = set(words) | {inverse(word) for word in words}
        menus["literal"] = [i for i, word in enumerate(holdout) if word in literal]
        sizes = {name: len({0} | {vertex for vertex, _ in graph}) for name, graph in graphs.items()}
        predictions.append({"seed": packet["seed"], "menus": menus, "vertices": sizes})
    output = GENERATED / "primary_predictions.json"
    write(output, {"sealed_utc": utc(), "inputs_sha256": digest(packets_file), "rows": predictions})
    return {"predictions_sha256": digest(output), "seconds": perf_counter() - start}


def evaluate():
    start = perf_counter()
    packet_file = GENERATED / "primary_inputs.json"
    predictions_file = GENERATED / "primary_predictions.json"
    answers_file = GENERATED / "primary_answers.json"
    packets = read(packet_file)
    predictions = read(predictions_file)
    answers = read(answers_file)
    assert predictions["inputs_sha256"] == digest(packet_file)
    rows = []
    for packet, predicted, answer in zip(packets, predictions["rows"], answers):
        assert packet["seed"] == predicted["seed"] == answer["seed"]
        actions = answer["actions"]
        words = [tuple(row[2]) for row in packet["training"]]
        holdout = [tuple(row[2]) for row in packet["holdout"]]
        assert all(chronological_image(word, actions) == 0 for word in words)
        equality = [chronological_image(word, actions) == 0 for word in holdout]
        assert equality == [left == right for left, right in answer["withheld_endpoints"]]
        assert not set(holdout).intersection(set(words) | {inverse(word) for word in words})
        complete = len(words) == 12 and len(holdout) == 48
        scores = {}
        for name, indices in predicted["menus"].items():
            hits = sum(equality[i] for i in indices)
            false = len(indices) - hits
            scores[name] = {"correct": hits, "false": false,
                            "qualifies": complete and hits >= 2 and false == 0, "indices": indices}
        rows.append({"seed": packet["seed"], "training": words, "heldout_words": len(holdout),
                     "actual_heldout_loops": sum(equality), "scanned": packet["scanned"],
                     "holdout_start": packet["holdout_start"], "vertices": predicted["vertices"],
                     "corrupt_training_true": sum(chronological_image(word, actions) == 0
                                                  for word in corrupt_words(words)),
                     "scores": scores})
    qualified = {name: sum(row["scores"][name]["qualifies"] for row in rows)
                 for name in ("true", "corrupt", "literal")}
    receipt = {"written_utc": utc(), "primary_qualifies": qualified["true"] >= 6 and qualified["corrupt"] <= 1,
               "qualified_packets": qualified, "rows": rows, "seconds": perf_counter() - start,
               "hashes": {path.name: digest(path) for path in (BOOK, packet_file, answers_file, predictions_file)}}
    write(RESULTS / "primary.json", receipt)
    return {"qualified": qualified, "passed": receipt["primary_qualifies"], "seconds": receipt["seconds"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "predict", "evaluate", "all"))
    stage = parser.parse_args().stage
    stages = {"prepare": prepare, "predict": predict, "evaluate": evaluate}
    for name in (stages if stage == "all" else (stage,)):
        print(name, stages[name]())


if __name__ == "__main__":
    main()
