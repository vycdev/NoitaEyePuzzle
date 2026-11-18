"""Run one timed synthetic BESTTAIL span or one frozen practice case."""
import ctypes
from random import Random
import sys

from bt1440_pins import WORK, awake
from lr1434_score import Model
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, write
from ts1437_search import (MESSAGES, SEED, WIDTHS, Search as LegacySearch,
                           hidden_start, key_domains)

LIBRARY = WORK / "stock/besttail.dylib"
SPAN_SECONDS = 300
POPS = 10_000_000
TOP = 20
REPAIR_SECONDS = 1800
BUILD = ["clang++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-dynamiclib",
         "scripts/bt1440_tail.cpp", "-o", LIBRARY]


class Search:
    def __init__(self, case, model, root=None):
        self.case = case
        self.model = model
        self.masks = key_domains(case, root)
        self.library = ctypes.CDLL(str(LIBRARY.resolve()))
        self.native = self.library.bt1440_fill
        self.native.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
                                ctypes.c_void_p, ctypes.c_double, ctypes.c_uint64,
                                ctypes.c_char_p, ctypes.c_char_p]
        self.native.restype = ctypes.c_int

    ranking = LegacySearch.ranking

    def span(self, key, message, start, stem, deadline, masks=None, forced_tail=(), probes=None):
        case, text = self.case, key["plaintext"]
        width = len(text[message]) - start
        assert hidden_start(case.crib[message]) <= start < len(text[message])
        data = [case.n, case.a, len(text), message, start, *case.readers, *key["q"]]
        for row in key["T"]:
            data.extend(row)
        for cipher, plain, hidden in zip(case.ciphertext, text, self.model.hidden, strict=True):
            positions = set(hidden)
            data.extend([len(cipher), *cipher, *plain,
                         *(int(i in positions) for i in range(len(cipher)))])
        data.extend((len(forced_tail), *forced_tail))
        data.extend(self.masks if masks is None else masks)
        input_file, output, fills = (stem.with_suffix(suffix)
                                     for suffix in (".input", ".native.json", ".ranked"))
        input_file.write_text(" ".join(map(str, data)))
        audit_input, audit_output = None, None
        if probes is not None:
            audit_input, audit_output = (stem.with_suffix(suffix)
                                          for suffix in (".probe_in", ".probe_out"))
            audit_input.write_text("\n".join(" ".join(map(str, (len(p), *p))) for p in probes)+"\n")
        ret = self.native(bytes(input_file), bytes(output), bytes(fills),
                          self.model.tables[5].ctypes.data, min(deadline, awake() + SPAN_SECONDS),
                          POPS, bytes(audit_input) if audit_input else b"",
                          bytes(audit_output) if audit_output else b"")
        if ret:
            raise RuntimeError(f"native span returned {ret}: {output.read_text()}")
        stats = read(output)
        assert stats["elapsed"] >= 0

        def witness(line, q, rows):
            updated = list(text)
            updated[message] = line
            result = dict(q=q, T=rows, plaintext=updated)
            physical(case.packet(), result, updated, case.names, case.moves)
            return result

        line = stats.pop("line")
        assert line[:start] == text[message][:start]
        best = witness(line, stats.pop("q"), stats.pop("T"))
        assert self.model.score(best["plaintext"]) == stats["best_S"], "frozen R2 differs"
        ranked = []
        for row in fills.read_text().splitlines():
            first, *tokens = row.split()
            score = float(first)
            values = list(map(int, tokens))
            assert len(values) == width + case.n * (case.a+1)
            q = values[width:width+case.n]
            rows = [values[i:i+case.n] for i in range(width+case.n, len(values), case.n)]
            line = text[message][:start] + values[:width]
            candidate = witness(line, q, rows)
            assert score == self.model.score(candidate["plaintext"])
            ranked.append(dict(S=score, witness=candidate, text_sha256=text_hash(candidate["plaintext"])))
        assert len(ranked) == stats["fillings"] <= TOP
        assert len({row["text_sha256"] for row in ranked}) == len(ranked)
        assert ranked == sorted(ranked, key=lambda row: (-row["S"], row["witness"]["plaintext"][message]))
        if ranked:
            assert ranked[0]["S"] == stats["best_S"] and stats["gap"] == 0
        stats.update(log=pin(fills), native=pin(output), input=pin(input_file),
                     proven_best=bool(ranked or stats["gap"] == 0), top20_proven=len(ranked) == TOP,
                     unforced_rows=sum(n > 1 for n in stats["row_counts"]),
                     nodes_per_second=stats["nodes"] / max(stats["elapsed"], 1e-9))
        if audit_output is not None:
            stats["audit_bounds"] = list(map(float, audit_output.read_text().split()))
            stats["audit_files"] = [pin(audit_input), pin(audit_output)]
        return best, stats, ranked


def setup(packet, root, seed):
    case = parse(packet)
    start = read(seed)["witness"]
    physical(case.packet(), start, start["plaintext"], case.names, case.moves)
    model = Model(case)
    return case, Search(case, model, read(root)), start


def one_span(packet, root, seed, run, size, query, deadline):
    case, search, key = setup(packet, root, seed)
    message = 7
    hidden = hidden_start(case.crib[message])
    i = hidden if size == "whole" else max(hidden, len(case.crib[message])-int(size))
    forced = () if query == "-" else read(query)["suffix"]
    best, stats, ranked = search.span(key, message, i, WORK / "outputs" / run,
                                      deadline, forced_tail=forced)
    write(WORK / "outputs" / f"{run}.json",
          dict(start=i, message=message+1, size=len(case.crib[message])-i,
               stats=stats, ranked=ranked, witness=best))


def run_case(packet, root, seed, mode, tag, deadline):
    case, search, incumbent = setup(packet, root, seed)
    started = awake()
    score = search.model.score(incumbent["plaintext"])
    rng = Random(SEED) if mode == "RANDOM" else None
    output = WORK / "outputs" / f"{tag}.json"
    logs = WORK / "outputs" / tag
    logs.mkdir(exist_ok=True)
    row = dict(status="RUNNING", mode=mode, tag=tag, start_S=score,
               start_sha256=text_hash(incumbent["plaintext"]), spans=[], passes=[])
    active = None
    shortlist = {}

    def snapshot():
        write(output, row | dict(witness=incumbent, final_S=score,
                                 active=active, elapsed=awake()-started,
                                 top20=list(shortlist.values())))

    snapshot()
    while awake() < deadline:
        previous = score
        order = search.ranking(incumbent, rng)
        row["passes"].append([m+1 for m in order])
        for message in order:
            line = incumbent["plaintext"][message]
            hidden = hidden_start(case.crib[message])
            starts = dict.fromkeys([*(max(hidden, len(line)-width) for width in WIDTHS), hidden])
            for start in starts:
                if awake() >= deadline:
                    break
                active = dict(number=len(row["spans"])+1, sweep=len(row["passes"]),
                              message=message+1, start_index=start, size=len(line)-start,
                              whole=start == hidden, start_S=score)
                snapshot()
                stem = logs / f"span_{active['number']:03d}"
                candidate, stats, ranked = search.span(incumbent, message, start, stem, deadline)
                assert stats["stop"] != "INCONSISTENT_FIXED", "legal incumbent vanished from scope"
                accepted = stats["best_S"] > score
                if accepted:
                    incumbent, score = candidate, stats["best_S"]
                for entry in ranked:
                    shortlist.setdefault(entry["text_sha256"], entry)
                shortlist = dict(sorted(shortlist.items(), key=lambda x: -x[1]["S"])[:TOP])
                row["spans"].append(active | stats | dict(accepted=accepted))
                active = None
                snapshot()
            if awake() >= deadline:
                break
        if score == previous:
            row["status"] = "CASE_TIME" if awake() >= deadline else "NO_IMPROVEMENT"
            break
    if row["status"] == "RUNNING":
        row["status"] = "CASE_TIME"
    snapshot()


if __name__ == "__main__":
    mode, *args, end = sys.argv[1:]
    {"case": run_case, "span": one_span}[mode](*args, float(end))
