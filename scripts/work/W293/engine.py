"""Produce and independently verify interval covers of the ordered support menu."""

import ctypes
from hashlib import file_digest
from math import comb
from pathlib import Path
import subprocess
import sys
import time

from framing import BULK, ranking

U64 = ctypes.c_uint64
INT = ctypes.c_int
MASK_POINTER = ctypes.POINTER(U64)
INT_POINTER = ctypes.POINTER(INT)
COMMON_TYPES = [INT, INT, INT, MASK_POINTER, U64, INT]
STATUS = {-1: "UNKNOWN", 0: "EXHAUSTED", 1: "MARGINAL_WITNESS"}


def file_pin(path):
    with path.open("rb") as stream:
        return {"bytes": path.stat().st_size, "sha256": file_digest(stream, "sha256").hexdigest()}


class Engine:
    def __init__(self):
        if sys.byteorder != "little":
            raise ValueError("This certificate format uses little-endian 64-bit masks")
        local = Path(__file__).parent
        for source in ("support_cover", "check_cover"):
            binary = BULK / f"{source}.dylib"
            subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                            "-dynamiclib", str(local / f"{source}.cpp"), "-o", str(binary)], check=True)
        self.make = ctypes.CDLL(str(BULK / "support_cover.dylib")).make_cover
        self.make.argtypes = [*COMMON_TYPES, ctypes.c_double, MASK_POINTER,
                              INT_POINTER, ctypes.c_char_p]
        self.make.restype = INT
        self.check = ctypes.CDLL(str(BULK / "check_cover.dylib")).check_cover
        self.check.argtypes = [*COMMON_TYPES, INT, U64, ctypes.c_double,
                               MASK_POINTER, ctypes.c_char_p]
        self.check.restype = INT


class Demands:
    def __init__(self, ticks, period, labels=None):
        self.period = period
        self.labels = ranking(ticks if labels is None else labels, ticks, period)
        self.ticks = ticks
        self.bits = [sum(1 << residue for residue in {tick % period for tick in ticks[label]})
                     for label in self.labels]

    def support_menu(self, anchor, cap):
        width = self.bits[anchor].bit_count()
        return comb(self.period - width, cap - width) if width <= cap else 0

    def params(self, anchor, cap, direction):
        tail = self.bits[anchor + 1:]
        return self.period, len(tail), cap, (U64 * len(tail))(*tail), self.bits[anchor], direction

    def witness(self, anchor, order, omitted, cap):
        pool = set(self.labels[anchor + 1:])
        if (len(order) != self.period or order[0] != self.labels[anchor]
                or len(set(order)) != self.period or not set(order[1:]) <= pool):
            raise ValueError("Marginal order does not use distinct eligible labels")
        used = sorted({(origin + tick) % self.period for origin, label in enumerate(order)
                       for tick in self.ticks[label]})
        if len(used) > cap or any(omitted & (1 << site) for site in used):
            raise ValueError("Marginal order uses an omitted site or exceeds the ceiling")
        return used


def check_record(engine, models, mode, cap, row, path, deadline):
    slots = row["anchor_rank"]
    code = row["native_code"]
    expected = row["rejected_supports"], row["rejected_subtrees"]
    for document, model in models.items():
        seconds = deadline - time.process_time()
        if seconds <= 0:
            raise TimeoutError("Certificate replay reached its aggregate CPU cap")
        counters = (U64 * 3)()
        verdict = engine.check(*model.params(slots, cap, mode), code,
                               row["witness_prefix"], seconds, counters, bytes(path))
        if verdict == -1:
            raise TimeoutError("Certificate replay reached its aggregate CPU cap")
        if verdict != 0:
            raise ValueError(f"{document} certificate rejected with code {verdict} at rank {slots}")
        if (tuple(counters[:2]) != expected or row["support_menu"] != model.support_menu(slots, cap)
                or counters[0] > row["support_menu"]
                or (code == 0 and counters[0] != row["support_menu"])):
            raise ValueError(f"{document} producer and interval covers disagree at rank {slots}")
        if code == 1 and model.witness(slots, row["order"], counters[2], cap) != row["used_residues"]:
            raise ValueError(f"{document} marginal origin replay differs at rank {slots}")


def run_anchor(engine, models, mode, anchor, cap, path, deadline, reserve=0.1):
    before = time.process_time()
    seconds = deadline - before - reserve
    if seconds <= 0:
        raise TimeoutError("No matching time remains inside the aggregate CPU cap")
    model = next(iter(models.values()))
    counters = (U64 * 4)()
    solution = (INT * model.period)()
    code = engine.make(*model.params(anchor, cap, mode), seconds, counters, solution, bytes(path))
    if code not in STATUS or counters[1] > counters[0]:
        raise ValueError("Invalid native support cover result")
    menu = model.support_menu(anchor, cap)
    row = {
        "anchor_rank": anchor,
        "anchor_label": model.labels[anchor],
        "status": STATUS[code],
        "native_code": code,
        "support_menu": menu,
        "nodes": counters[0],
        "rejected_subtrees": counters[1],
        "rejected_supports": counters[2],
        "witness_prefix": counters[3],
    }
    if code == 1:
        if not all(0 <= index < len(model.labels) - anchor - 1 for index in solution[1:]):
            raise ValueError("Native witness has an invalid label index")
        row["order"] = [model.labels[anchor],
                        *(model.labels[anchor + 1 + index] for index in solution[1:])]
        row["used_residues"] = model.witness(anchor, row["order"], 0, cap)
    row["producer_cpu_seconds"] = time.process_time() - before
    checked = time.process_time()
    try:
        check_record(engine, models, mode, cap, row, path, deadline)
        row["checked_against"] = list(models)
    except TimeoutError:
        row.update(status="UNKNOWN", reason="certificate replay capped", checked_against=[])
    row["proof"] = {"path": path.name, **file_pin(path)}
    row["checker_cpu_seconds"] = time.process_time() - checked
    if time.process_time() > deadline:
        row.update(status="UNKNOWN", reason="aggregate direction cap reached", checked_against=[])
    if row["proof"]["bytes"] != 16 * row["rejected_subtrees"]:
        raise ValueError("Binary cover does not contain one pair per rejected subtree")
    return row
