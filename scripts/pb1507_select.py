"""Order certified puzzle texts and accept only a completed distance proof."""
from dataclasses import replace
from hashlib import sha256
import os

from pb1507_run import (
    GIB, PYTHON, RADIUS, ROOT, SCRIPTS, WORK, awake, child, clean, pin, read, verify, write,
)

from ds1484_packets import graph, replay
from lo1505_common import ASSETS, LanguageScore
from nm1399_run import physical
from pf1474_engine import hidden_positions
from pf1474_select import save_case
from cs1464_engine import prefix_packet

for setting in ("TMP", "TEMP", "TMPDIR"):
    os.environ[setting] = str(WORK / "tmp")
os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache")
os.environ["PYTHONPYCACHEPREFIX"] = str(WORK / "cache")

import numpy as np


def cert(case, row):
    key = row["witness"]
    flat = replay(case.packet(), key)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    assert flat == row["flat"] and sha256(flat).hexdigest() == row["text_sha256"]


def alternating(left, right, limit):
    result = {}
    for i in range(max(len(left), len(right))):
        for order in (left, right):
            if i < len(order):
                row = order[i]
                result.setdefault(row["text_sha256"], row)
                if len(result) == limit:
                    return list(result.values())
    return list(result.values())


def medoids(pool):
    if not pool:
        return []
    n, length = len(pool), len(pool[0]["flat"])
    data = np.frombuffer(b"".join(row["flat"] for row in pool), dtype=np.uint8).reshape(n, length)
    # Sum all distances by counting each symbol once per position.
    distances = np.zeros(n, dtype=np.int64)
    for j in range(length):
        letters = data[:, j]
        distances += n - np.bincount(letters, minlength=27)[letters]
    return [pool[i] for i in np.argsort(distances, kind="stable")[:3]]


def orders(case, pool, c1_language=None, priority=None, cache=None):
    if cache is None:
        cache = {}
    language_orders = {}
    for language in ("en", "fi"):
        if language not in cache:
            cache[language] = LanguageScore(case, language)
        scorer = cache[language]
        language_orders[language] = sorted(scorer.scores(pool), key=lambda row: (-row["S"], row["rank"]))[:3]
    a = alternating(language_orders["en"], language_orders["fi"], 6)
    d = medoids(pool)
    result = {"P-A": a, "P-D": d, "P-U": alternating(d, a, 6)}
    if c1_language:
        ordered = language_orders[c1_language]
        result["P-C1"] = alternating([priority], ordered, 3) if priority else ordered
    return result


def root_export(case, directory, binary, deadline, *, neutral=False, supplied_layout=True, reuse=False):
    cap = min(60, deadline - awake() - .4)
    if cap < 2:
        return None, None
    directory.mkdir(parents=True, exist_ok=True)
    prefix, sites, output = (directory / name for name in ("prefix.txt", "readers.txt", "root.json"))
    if neutral:
        lm, model = neutral_assets()
    else:
        lm, model = (ASSETS / name for name in ("lm_en.bin", "S_en.bin"))
    prefix_packet(replace(case, lm=str(lm), source_model=str(model)), prefix, max(1, int(cap)))
    sites.write_text(" ".join(map(str, case.readers)) + "\n")
    command = [binary, prefix, output, "root"]
    if supplied_layout:
        command.append(sites)
    record = directory / "root_child/child.json"
    if reuse and record.is_file():
        timing = read(record)
        assert timing["argv"] == list(map(str, command))
    else:
        timing = child(directory / "root_child", cap, lambda _: command)
    if timing["watchdog"]:
        return None, timing
    clean(timing)
    masks = read(output)
    assert masks["status"] == "ROOT_COMPLETE", masks["status"]
    domains = masks["root_domains"]
    assert len(domains) == (graph(case.packet())[0] + case.a) * case.n
    assert all(0 < mask < (1 << case.n) for mask in domains)
    return output, timing


def neutral_assets():
    directory = WORK / "neutral"
    directory.mkdir(exist_ok=True)
    paths = []
    for name in ("lm_en.bin", "S_en.bin"):
        path = directory / name
        if not path.exists():
            with path.open("xb") as stream:
                stream.truncate((ASSETS / name).stat().st_size)
        paths.append(path)
    return paths


class Proofs:
    """Cache exact verdicts within one packet; share only measured proof time."""
    def __init__(self, case, directory, binary, account, *, packet=None, root=None):
        self.case = case
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)
        self.packet = packet or directory / "packet.json"
        if packet is None:
            save_case(replace(case, lm="-", source_model="-"), self.packet)
        self.root = root
        self.binary = binary
        self.account = account
        self.exact = {}
        self.query_count = 0

    def verdict(self, candidate, pool, deadline):
        digest = candidate["text_sha256"]
        cert(self.case, candidate)
        # The witness is legal even when the candidate came from another arm.
        for other in pool:
            far = sum(x != y for x, y in zip(candidate["flat"], other["flat"], strict=True))
            if far > RADIUS:
                cert(self.case, other)
                return dict(status="SAT_POOL", distance=far, far_sha256=other["text_sha256"])
        if digest in self.exact:
            return dict(self.exact[digest], cached=True)
        available = min(deadline - awake(), self.account["limit"] - self.account["seconds"])
        if available < 5:
            return dict(status="BUDGET")
        if self.root is None:
            folder = self.directory / f"root_{self.query_count}"
            self.query_count += 1
            self.root, timing = root_export(self.case, folder, self.binary, deadline, neutral=True)
            if self.root is None:
                return dict(status="TIMEOUT", reason="root budget", timing=timing)
        cap = min(300, deadline - awake() - .3, self.account["limit"] - self.account["seconds"] - .3)
        if cap < 5:
            return dict(status="BUDGET")
        folder = self.directory / f"proof_{self.query_count}"
        self.query_count += 1
        reference, output = self.directory / f"reference_{digest}.json", folder / "result.json"
        write(reference, candidate["witness"]["plaintext"])
        timing = child(folder, cap, lambda start: [
            PYTHON, "-B", SCRIPTS / "pf1474_engine.py", "--prove", self.packet, self.root, reference,
            RADIUS, output, start + cap - .6])
        self.account["seconds"] += timing["awake_seconds"]
        self.account["calls"] += 1
        saved = read(output) if output.is_file() else {}
        if timing["watchdog"]:
            state = "TIMEOUT"
        else:
            clean(timing)
            state = saved["status"]
            assert state in {"SAT", "UNSAT", "TIMEOUT"}
        result = dict(status=state, seconds=timing["awake_seconds"], watchdog=timing["watchdog"],
                      peak_rss_bytes=timing["peak_rss_bytes"], budget_seconds=cap,
                      cnf=saved.get("cnf"), receipt=pin(output) if output.is_file() else None)
        if state == "SAT":
            far = saved["far"]
            cert(self.case, dict(witness=far, flat=bytes(s for row in far["plaintext"] for s in row),
                                 text_sha256=saved["far_sha256"]))
            assert saved["distance"] == sum(
                far["plaintext"][m][i] != candidate["witness"]["plaintext"][m][i]
                for m, i in hidden_positions(self.case)) > RADIUS
            result.update(distance=saved["distance"], far_sha256=saved["far_sha256"])
        if state != "TIMEOUT":
            self.exact[digest] = result
        return result

    def decide(self, choices, pool, deadline, memo):
        attempts = []
        for row in choices:
            digest = row["text_sha256"]
            if digest not in memo:
                memo[digest] = self.verdict(row, pool, deadline)
            decision = dict(text_sha256=digest, rank=row["rank"], **memo[digest])
            attempts.append(decision)
            if decision["status"] == "UNSAT":
                return row, attempts
        return None, attempts
