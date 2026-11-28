"""Certify local move variation with the best-case oracle space schedules."""
import ctypes
from itertools import combinations
from time import process_time

from ft1578_runtime import awake, pin, read, write
from mw1977_model import Replay
from wj1969_windows import equalities

INTS = ctypes.POINTER(ctypes.c_int)


class KnownMove:
    def __init__(self, binary, packet):
        self.run = ctypes.CDLL(str(binary)).mw1977_known_move
        self.run.argtypes = [ctypes.c_int] * 4 + [INTS] * 6
        self.run.restype = ctypes.c_int
        self.n = n = packet["n"]
        self.readers = packet["readers"]
        self.messages = len(packet["spaces"])
        self.packet = packet
        cipher = packet["ciphertext"]
        self.edges = [(i, s, cipher[i][s], j, t, cipher[j][t])
                      for (i, s), (j, t) in sorted(set(equalities(packet["windows"])))]
        pairs = [x for row in self.edges for x in row]
        masks = [x for row in packet["spaces"] for x in row]
        self.lengths = (ctypes.c_int * self.messages)(*map(len, packet["spaces"]))
        self.pairs = (ctypes.c_int * len(pairs))(*pairs)
        self.masks = (ctypes.c_int * len(masks))(*masks)
        self.move = ctypes.c_int * n

    def witness(self, move):
        reset, sites = self.move(), self.move()
        success = self.run(self.n, self.readers, self.messages, len(self.edges), self.lengths,
                           self.masks, self.pairs, self.move(*move), reset, sites)
        if success:
            return dict(move=list(move), reset=list(reset), bank=[i for i, x in enumerate(sites) if x],
                        spaces=self.packet["spaces"], dropped=[])


def neighbors(move, width):
    n = len(move)
    found = {tuple(move)}
    for i, j in combinations(range(n), 2):
        changed = move[:]
        changed[i], changed[j] = changed[j], changed[i]
        if sum(a != b for a, b in enumerate(changed)) == width:
            key = tuple(changed)
            if key not in found:
                found.add(key)
                yield key

        # Replace or exchange a support coordinate by conjugating with a swap.
        args = list(range(n))
        args[i], args[j] = j, i
        key = tuple(args[move[args[k]]] for k in range(n))
        if key not in found:
            found.add(key)
            yield key


def check(binary, packet, planted, folder, end):
    start = process_time()
    replay = Replay(binary)
    model = KnownMove(binary, packet)
    seed = model.witness(planted)
    assert seed
    replay.verify(packet, seed)
    probes = 0
    candidates = [seed]
    varied = set()
    for move in neighbors(planted, packet["width"]):
        if awake() >= end or process_time() - start >= 60:
            break
        probes += 1
        item = model.witness(move)
        if item:
            replay.verify(packet, item)
            varied.update(i for i, (a, b) in enumerate(zip(planted, move, strict=True)) if a != b)
            candidates.append(item)
            if len(candidates) == 1000:
                break
    else:
        complete = True
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "candidates.json"
    write(path, candidates)
    return dict(cpu_seconds=round(process_time() - start, 6), neighbors_checked=probes,
                local_probe_complete=locals().get("complete", False),
                verified_classes_including_plant=len(candidates),
                varied_source_coordinates=sorted(varied), candidates=pin(path))
