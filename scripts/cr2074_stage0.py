"""Rebuild the two frozen puzzle tools and replay two completed archived K runs."""

import ctypes as ct
from itertools import accumulate, chain
import json
import os

from cr2074_common import (BASELINE, BR, BUILD, CELLS, LENGTHS, N, NATIVE, PR, ROOT, SPACE,
                           begin, build, checkpoint, command, directory, from_pin, git,
                           literal, pin, read, replay, replace_deadline, setup,
                           stable_reader_output, trace, verify)


def scorer():
    api = ct.CDLL(str(BUILD / "nd2059-score.dylib"))
    ints = ct.POINTER(ct.c_int)
    api.nd_create.argtypes = [ct.c_int] * 4 + [ints] * 3 + [ct.c_int]
    api.nd_create.restype = ct.c_void_p
    api.nd_destroy.argtypes, api.nd_destroy.restype = [ct.c_void_p], None
    api.nd_score_deck.argtypes = [ct.c_void_p, ct.POINTER(ct.c_uint8), ct.c_int]
    api.nd_score_deck.restype = ct.c_int

    def score(glyphs, deck, move, site):
        values = ([0, *accumulate(map(len, glyphs))], list(chain.from_iterable(glyphs)), move)
        arrays = [(ct.c_int * len(row))(*row) for row in values]
        handle = api.nd_create(N, SPACE + 1, len(glyphs), 20, *arrays, site)
        assert handle
        try:
            return api.nd_score_deck(handle, (ct.c_uint8 * N)(*deck), 0)
        finally:
            api.nd_destroy(handle)

    return score


def stable(blob):
    return [line for line in stable_reader_output(blob).splitlines() if not line.startswith(b"cpu ")]


def audit():
    setup()
    end = begin("STAGE0")
    started = os.times()
    try:
        search = command(
            ["rg", "-ni",
             "consensus|agreement|BASINREACH|br2061|forced.replay.*restart|restart.*forced.replay",
             "notes/IDEAS.md"],
            end, capture_output=True, text=True,
        ).stdout.splitlines()
        relevant = [line for line in search
                    if any(word in line.lower() for word in ("deck", "restart", "basinreach", "br2061", "1250", "1383"))]
        ledger_hits = directory("stage0") / "ledger-review.txt"
        ledger_hits.write_text("\n".join(relevant) + "\n")
        baseline = json.loads(git(end, "show", "00432cfdf:results/basinreach_2061_20261129/FREEZE.json"))
        receipt = build(end, baseline)
        tables = [r for r in read(PR / "PROTOCOL.json")["inputs"] if r["path"].endswith(("/en.lm", "/fi.lm"))]
        paths = [str(ROOT / verify(r)["path"]) for r in tables]
        files = read(BR / "PILOT_INPUTS.json")["jobs"]
        seal = read(BR / "PILOT_SEAL.json")["jobs"]
        score = scorer()
        controls = {}
        for name in ("K-scrambled-24-en1", "K-paired-48-fi1"):
            archived = seal[name]
            case = from_pin(files[name]["evaluator_input"])["case"]
            key, glyphs, plain = (case[name] for name in ("key", "glyphs", "plain"))
            deck, move, site = key["physical"], key["row"], key["sites"][SPACE]
            known = [[-1, 1, 0, 30, end], deck, *([len(row), *row] for row in glyphs),
                     key["sites"], move]
            roundtrip = command([str(BASELINE), *paths], end, capture_output=True, text=True,
                                input="\n".join(" ".join(map(str, line)) for line in known) + "\n").stdout
            header, decoded = roundtrip.splitlines()
            assert header.split()[:2] == ["decode", str(CELLS)]
            assert trace(key, glyphs) == plain
            assert list(map(int, decoded.split())) == list(chain.from_iterable(plain))
            assert replay(key, plain, glyphs) == LENGTHS
            assert score(glyphs, deck, move, site) == literal(glyphs, deck, move, site)[0] == 0
            expected = (ROOT / verify(archived["output"])["path"]).read_bytes()
            blob = (ROOT / verify(archived["input"])["path"]).read_text()
            packet = replace_deadline(blob, end, "C")
            got = command([str(NATIVE), *paths], end, capture_output=True, input=packet.encode()).stdout
            assert stable(got) == stable(expected), f"R=1 replay changed for {name}"
            inp = directory("stage0") / f"{name}.in"
            out = inp.with_suffix(".out")
            inp.write_text(packet)
            out.write_bytes(got)
            controls[name] = dict(input=pin(inp), output=pin(out), archived_output=archived["output"],
                                  correct_chars=CELLS, replayed_bodies=len(LENGTHS), true_score=0)
        elapsed = os.times()
        cpu = sum(elapsed[:4]) - sum(started[:4])
        checkpoint("STAGE0", status="PASS", build=receipt, models=tables, controls=controls, cpu_s=round(cpu, 3),
                   comparison="Byte equality after replacing exact/search elapsed fields and omitting the CPU-only footer.",
                   ledger=dict(review_file=pin(ledger_hits), matching_lines=len(search),
                               closest_steps=[1250, 1383, 2061], exact_repeat=False))
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", detail=str(exc))
        raise


if __name__ == "__main__":
    audit()
