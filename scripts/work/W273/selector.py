"""Run the frozen menu on opaque, ranked packets."""

import argparse
import math
import signal
import time
from collections import Counter

from spec import BODIES, BULK, CPU_SECONDS, KEYS, LENGTHS, MOD, PALETTES, TERMS, read, text, utc, write


class BudgetExpired(Exception):
    pass


def expire(_signal, _frame):
    raise BudgetExpired


def decode(cipher, key, palette=None, modulus=MOD):
    a, b = key
    last, older = 0, 0
    plain = []
    for value in cipher:
        current = (value - a * last - b * older) % modulus
        if palette is not None and current not in palette:
            return None
        plain.append(current)
        last, older = current, last
    return plain


def legal(ciphers, palette, keys=KEYS, modulus=MOD):
    survivors = {}
    for key in keys:
        bodies = []
        for body in ciphers:
            trial = decode(body, key, palette, modulus)
            if trial is None:
                break
            bodies.append(trial)
        else:
            survivors[key] = bodies
    return survivors


def trigram_model(serial_counts, palette):
    counts = {(x, y, z): count for x, y, z, count in serial_counts}
    contexts = Counter()
    for (x, y, _), count in counts.items():
        contexts[x, y] += count
    return {
        (x, y, z): math.log((counts.get((x, y, z), 0) + 1) / (contexts[x, y] + len(palette)))
        for x in palette for y in palette for z in palette
    }


def models(counts):
    return {language: trigram_model(counts[language], palette)
            for language, palette in PALETTES.items()}


def score(bodies, model):
    return math.fsum(model[triple] for body in bodies
                     for triple in zip(body, body[1:], body[2:])) / TERMS


def select(census, cutoffs):
    eligible = (
        candidate for candidate in census
        if cutoffs[candidate["language"]] is None
        or candidate["score"] >= cutoffs[candidate["language"]]
    )
    return min(eligible, key=lambda row: (-row["score"], row["key"], row["language"]),
               default=None)


def solve(ciphers, tables, cutoffs):
    assert tuple(map(len, ciphers)) == LENGTHS
    assert all(0 <= value < MOD for body in ciphers for value in body)
    census = [
        {"language": language, "key": list(key), "text": plain, "score": score(plain, tables[language])}
        for language, palette in PALETTES.items()
        for key, plain in legal(ciphers, palette).items()
    ]
    return {"census": census, "offer": select(census, cutoffs)}


def solve_ticket(ciphers, tables, cutoffs):
    started = time.process_time()
    previous = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, CPU_SECONDS)
        if ciphers is None:
            result = {"status": "incomplete", "census": [], "offer": None}
        else:
            result = {"status": "complete", **solve(ciphers, tables, cutoffs)}
    except BudgetExpired:
        result = {"status": "capped", "census": [], "offer": None}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    return {**result, "cpu_seconds": time.process_time() - started}


def run(input_path, output_path):
    packet = read(input_path)
    tables = models(packet["counts"])
    started = utc()
    rows = {ticket: solve_ticket(ciphers, tables, packet["cutoffs"])
            for ticket, ciphers in packet["packets"].items()}
    output = {"started": started, "finished": utc(), "rows": rows}
    write(output_path, output)
    return output


def review(tickets):
    solved = read(BULK / "fresh_solved.json")["rows"]
    for ticket in tickets or solved:
        result = solved[ticket]
        offer = result["offer"]
        if offer is None:
            print(f"{ticket} | {result['status']} | {len(result['census'])} legal cells | no offer")
            continue
        print(f"{ticket} | {offer['language']} | {offer['key']} | {offer['score']:.16f}")
        for name, body in zip(BODIES, offer["text"]):
            print(f"{name}  {text(body)}")
        print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("solve", "review"))
    parser.add_argument("tickets", nargs="*")
    args = parser.parse_args()
    if args.command == "solve":
        assert not args.tickets
        run(BULK / "fresh_input.json", BULK / "fresh_solved.json")
    else:
        review(args.tickets)


if __name__ == "__main__":
    main()
