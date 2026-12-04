"""Bounded conflict-core branching and the all-equation fallback."""

import math
import os
import resource
import subprocess
import time

from cores import word_inventory
from inputs import GENERATED, HERE
from certificates import validate_chart


def cpu_seconds():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


class Budget:
    def __init__(self, ceiling):
        self.ceiling = ceiling
        self.start = cpu_seconds()

    @property
    def used(self):
        return cpu_seconds() - self.start

    @property
    def remaining(self):
        return self.ceiling - self.used

    def check(self):
        if self.remaining <= 0.1:
            raise TimeoutError("aggregate CPU budget exhausted")


class Native:
    def __init__(self, budget, name="full"):
        self.path = GENERATED / name
        self.budget = budget
        subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                        str(HERE / "full.cpp"), "-o", str(self.path)],
                       check=True, env={**os.environ, "TMPDIR": str(GENERATED)},
                       preexec_fn=self.watchdog(min(20, self.budget.remaining)))

    @staticmethod
    def watchdog(limit):
        def restrict():
            seconds = max(1, math.ceil(limit))
            resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds + 1))
        return restrict

    def solve(self, packet, retained, limit=90, slopes=()):
        """Use only slope relations proved by two triangles in retained rows."""
        self.budget.check()
        maps = {
            i: [(x, y) for j, (i0, x, y) in enumerate(packet.types)
                if i0 == i and j in retained]
            for i in packet.physical
        }
        as_maps = {i: dict(row) for i, row in maps.items()}
        assert all(len(maps[i]) == len(as_maps[i]) for i in maps)
        f, h, g = (as_maps[i] for i in (8, 10, 14))
        triangle = sum(y in g and x in h and g[y] == h[x] for x, y in f.items()) >= 2
        triangle = triangle and not slopes
        tokens = [("joint", packet.p, len(maps), len(slopes), int(triangle))]
        tokens.extend((len(row), *(value for pair in row for value in pair)) for row in maps.values())
        tokens.extend(slopes)
        payload = "\n".join(" ".join(map(str, line)) for line in tokens) + "\n"
        limit = min(limit, max(0.01, self.budget.remaining - 2))
        command = [str(self.path), str(limit)]
        out = subprocess.run(command, input=payload, text=True, capture_output=True,
                             preexec_fn=self.watchdog(limit))
        if out.returncode < 0:
            return {"status": "U", "signal": -out.returncode}, None
        if out.returncode:
            raise RuntimeError(out.stderr)
        summary, *witness_lines = out.stdout.splitlines()
        code, case, status, menu, *counts = summary.split()
        assert (code, case) == ("C", "joint")
        info = {"status": status, "menu": int(menu), "counts": list(map(int, counts))}
        info["untested"] = info["menu"] - sum(info["counts"])
        if status != "S":
            assert not witness_lines
            return info, None
        line, = witness_lines
        head, case, family, route, *raw = line.split()
        assert (head, case, family) == ("W", "joint", "AGL")
        numbers = list(map(int, raw))
        multipliers, size, labels, coords = (numbers[:4], numbers[4], numbers[5::2], numbers[6::2])
        assert len(labels) == len(coords) == size
        names = dict(zip(labels, coords))
        unused = iter(sorted(set(range(packet.p)) - set(coords)))
        chart = [names[x] if x in names else next(unused) for x in range(packet.p)]
        params = {}
        for (i, row), a in zip(maps.items(), multipliers):
            b = (chart[row[0][1]] - a * chart[row[0][0]]) % packet.p if row else 0
            params[i] = (a, b)
        witness = {"chart": chart, "params": params}
        validate_chart(packet, set(range(len(packet.types))) - set(retained), witness)
        info["route"] = route
        return info, witness


def repair_search(packet, depth, budget, native, native_limit=90):
    proofs, masks, nodes = [], [], {}
    all_types = set(range(len(packet.types)))

    def search(omitted):
        if omitted in nodes:
            return
        budget.check()
        kept = all_types.difference(omitted)
        viable = [i for i, core in enumerate(masks) if core <= kept]
        if viable:
            index = min(viable, key=lambda i: (len(masks[i]), i))
        else:
            first = next(word_inventory(packet.types, sorted(kept), packet.p, 6, budget.check), None)
            if first is None:
                info, witness = native.solve(packet, kept, limit=native_limit)
                if witness:
                    nodes[omitted] = {"witness": witness, "native": info,
                                      "replay": validate_chart(packet, set(omitted), witness)}
                    return
                if info["status"] != "X":
                    nodes[omitted] = {"status": "unknown", "native": info}
                    return
                first = {"kind": "joint", "core": sorted(kept), "native": info}
            else:
                first["core"] = list(first["core"])
            index = len(proofs)
            proofs.append(first)
            masks.append(set(first["core"]))
        members = sorted(masks[index])
        branches = [tuple(sorted((*omitted, j))) for j in members] if len(omitted) < depth else []
        nodes[omitted] = {"proof": index, "children": branches}
        for child in branches:
            search(child)

    search(())
    return {"proofs": proofs, "nodes": nodes}
