"""Use the frozen W144 scorers and literal replay on a follow-up batch."""

import argparse
import time

from packets import ALPHABETS, BULK, RESULTS, dump, load, pin, read_book
from score import ARMS, Tetragrams, select, tables_for, vector_scores
from verify import LiteralScorer, audit_scores, ranking_grade


def seal(folder, stage):
    started = time.monotonic()
    path = folder / f"{stage}.input.json"
    payload = load(path)
    models = {language: Tetragrams(read_book(language)[0], alphabet)
              for language, alphabet in ALPHABETS.items()}
    results = []
    cache = {}
    for packet in payload["packets"]:
        _, tables = tables_for(packet)
        mask = set(packet["mask_sites"])
        cube, sizes = [], []
        key = (packet["language"], bytes(tables[0]), tuple(packet["hidden_names"]), tuple(sorted(mask)))
        for vector in packet["vectors"]:
            lookup = (key, vector)
            if lookup not in cache:
                cache[lookup] = vector_scores(bytes.fromhex(vector), mask, tables, models[packet["language"]])
            scores, partial, full = cache[lookup]
            cube.append(scores)
            sizes.append([partial, full])
        results.append(dict(
            case=packet["case"], menu=packet["menu"], scores=cube, sizes=sizes,
            picks={arm: select(cube, column) for column, arm in enumerate(ARMS)},
        ))
    destination = folder / f"{stage}.seal.json"
    dump(destination, dict(input=pin(path), elapsed_seconds=time.monotonic() - started, results=results))
    print(pin(destination), flush=True)


def reveal(folder, hashes):
    started = time.monotonic()
    truth_path = folder / "evaluator.json"
    truth_pin = pin(truth_path)
    stages = ("primary", "oracle")
    models = {language: LiteralScorer(language) for language in ALPHABETS}
    checks = {}
    packet_stages = {}
    cache = {}
    for stage, digest in zip(stages, hashes):
        destination = folder / f"{stage}.seal.json"
        assert pin(destination)["sha256"] == digest
        sealed = load(destination)
        source = folder / f"{stage}.input.json"
        assert sealed["input"] == pin(source)
        payload = load(source)
        assert payload["evaluator_sha256"] == truth_pin["sha256"]
        packets, results = payload["packets"], sealed["results"]
        assert len(packets) == len(results)
        n, error = audit_scores(packets, results, models, cache)
        checks[stage] = dict(comparisons=n, largest_error=error, scoring_seconds=sealed["elapsed_seconds"])
        packet_stages[stage] = {(packet["case"], packet["menu"]): (packet, row)
                               for packet, row in zip(packets, results)}
    selections = []
    readings = []
    for answer in load(truth_path)["cases"]:
        case = answer["case"]
        row = dict(id=case, construction=answer["construction"])
        if answer["construction"].get("omitted_budget"):
            selections.append(row)
            continue
        alphabet = ALPHABETS[answer["language"]]
        true_table = bytearray(256)
        mapping = answer["ring"]["lambda_"]
        for site, name in enumerate(mapping):
            if name >= 0:
                true_table[site] = ord(alphabet[name])
        withheld = [i for i, site in enumerate(bytes.fromhex(answer["truth"])) if mapping[site] in answer["hidden"]]
        if "offsets" in answer:
            row["source_offsets"] = answer["offsets"]
        for stage, packet_set in packet_stages.items():
            row[stage] = {}
            for menu in answer["orders"][stage]:
                packet, sealed = packet_set[(case, menu)]
                grades, named = ranking_grade(packet, sealed, answer, stage, withheld, true_table)
                row[stage][menu] = grades
                if stage == "primary":
                    readings.append(dict(case=case, menu=menu, representatives=named))
        selections.append(row)
    dump(folder / "readings.json", readings)
    dump(RESULTS / f"{folder.name}.json", dict(
        cases=selections, hashes=dict(zip(stages, hashes)), checks=checks,
        evaluator=truth_pin, replay_seconds=time.monotonic() - started,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", choices=("activity", "source"))
    parser.add_argument("stage", choices=("primary", "oracle", "reveal"))
    parser.add_argument("hashes", nargs="*")
    args = parser.parse_args()
    if args.stage == "reveal":
        if len(args.hashes) != 2:
            parser.error("reveal requires the two prior seal digests")
        reveal(BULK / args.batch, args.hashes)
    else:
        seal(BULK / args.batch, args.stage)
