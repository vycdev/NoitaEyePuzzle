"""Run W273's full menu on the W295 arithmetic payloads."""

import argparse
import math
import signal
import time

from protocol import BULK, PALETTES, TERMS, read, text, unframe, utc, validate, write
from protocol import BODIES, CPU_SECONDS
from work.W273.selector import BudgetExpired, expire, legal, models, select


def solve_ticket(packet, tables, cutoffs):
    started = time.process_time()
    status, census, offer = "complete", [], None
    if packet is None:
        status = "incomplete"
    else:
        previous = signal.signal(signal.SIGPROF, expire)
        try:
            signal.setitimer(signal.ITIMER_PROF, CPU_SECONDS)
            validate(packet)
            payloads = [unframe(body) for body in packet]
            for language, palette in PALETTES.items():
                table = tables[language]
                for key, plaintext in legal(payloads, palette).items():
                    score = math.fsum(table[triple] for body in plaintext
                                      for triple in zip(body, body[1:], body[2:])) / TERMS
                    census.append({"language": language, "key": list(key),
                                   "text": plaintext, "score": score})
            offer = select(census, cutoffs)
        except BudgetExpired:
            status, census = "capped", []
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            signal.signal(signal.SIGPROF, previous)
    return {"status": status, "census": census, "offer": offer,
            "cpu_seconds": time.process_time() - started}


def solve_packets(challenge):
    started = utc()
    tables = models(challenge["counts"])
    rows = {ticket: solve_ticket(packet, tables, challenge["cutoffs"])
            for ticket, packet in challenge["packets"].items()}
    return {"started": started, "finished": utc(), "rows": rows}


def print_offer(ticket, result):
    offer = result["offer"]
    print(f"{ticket} | {result['status']} | {len(result['census'])} legal cells")
    if offer:
        print(f"{offer['language']} | {offer['key']} | {offer['score']:.16f}")
        for name, body in zip(BODIES, offer["text"]):
            print(f"{name}  {text(body)}")
    print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("solve", "review"))
    args = parser.parse_args()
    if args.command == "solve":
        challenge = read(BULK / "fresh_input.json")
        print(write(BULK / "fresh_solved.json", solve_packets(challenge)))
    else:
        for ticket, result in read(BULK / "fresh_solved.json")["rows"].items():
            print_offer(ticket, result)


if __name__ == "__main__":
    main()
