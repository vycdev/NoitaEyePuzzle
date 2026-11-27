"""Construct and audit bounded path constraints for synthetic L1249 cases."""

from dataclasses import dataclass
from resource import RUSAGE_CHILDREN, getrusage
from subprocess import run
from time import process_time
from types import SimpleNamespace

from ds1484_packets import graph
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from rf1892_reader import candidate_count, retained_masks
from wr1784_repair import fits, masks_for, menus

OUT = ROOT / "results/pathcut_1898_20261127"
WORK = OUT / "generated"
BINARY = WORK / "pc1898_paths"
TAIL = 8
CARD_SPLITS = 48
ROW_SPLITS = 144
CUT_CPU = 600
IMAGE = ((0, 1, 2, 3), (1, 2, 0), (2, 0, 1),
         (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0))


def cpu():
    child = getrusage(RUSAGE_CHILDREN)
    return process_time() + child.ru_utime + child.ru_stime


def packed(row):
    moved = [i for i, j in enumerate(row) if i != j]
    if not moved:
        return 0
    choices = range(1, 3) if len(moved) == 3 else range(3, 6)
    kind = next(k for k in choices if all(row[site] == moved[j]
                                         for site, j in zip(moved, IMAGE[k], strict=True)))
    return (kind << 28) | sum(site << (7*i) for i, site in enumerate(moved))


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def transpose(values, n):
    output = [0] * n
    for i, mask in enumerate(values):
        for j in bits(mask):
            output[j] |= 1 << i
    return output


@dataclass
class Paths:
    base_count: int
    states: int
    edges: list
    anchors: list
    hidden: list
    messages: list


def path_graph(packet):
    """Share all supplied opening states, then extend into each hidden gap."""
    base, links, given = graph(packet | {"readers": packet["sites"]})
    n, sites = packet["n"], packet["sites"]
    assert len(sites) == len(set(sites)) and max(sites) < n
    child = {(left, x): right for left, right, x in links}
    states = base
    edges = [(*edge, -1) for edge in links]
    anchors = list(given)
    hidden = []
    messages = []
    for crib, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        last_known = max((i+1 for i, x in enumerate(crib) if x is not None), default=0)
        end = min(len(crib), last_known + TAIL)
        state = 0
        message = []
        for i in range(end):
            message.append(state)
            x, glyph = crib[i], cipher[i]
            if x is None:
                hidden.append((state, glyph))
            elif state >= base:
                anchors.append((state, sites[x], glyph))
            if i + 1 == end:
                break
            next_state = child.get((state, x)) if crib[i+1] is not None else None
            if next_state is None:
                next_state = states
                states += 1
                edges.append((state, next_state, -1 if x is None else x, glyph))
            state = next_state
        messages.append(message)
    anchors.extend((0, site, glyph) for site, glyph in packet["names"])
    return Paths(base, states, edges, anchors, hidden, messages)


def known_roots(packet):
    paths = path_graph(packet)
    n, a = packet["n"], packet["a"]
    result = [(1 << n) - 1] * ((a + paths.base_count) * n)
    for x, row in packet["moves"]:
        result[x*n:(x+1)*n] = [1 << ((old + 1) % n) for old in row]
    for state, site, glyph in paths.anchors:
        if state < paths.base_count:
            result[(a+state)*n + site] &= 1 << glyph
    return dict(root_consistent=True, root_complete=True, status="ROOT_COMPLETE", root_domains=result)


def load_launch(tag, label):
    from rf1892_run import decision, packet, path

    launch = read(path("launch_" + label))
    assert launch["case"] == tag and launch["mode"] == "release"
    manifest = read(ROOT / verify(launch["manifest"])["path"])
    assert manifest["released"] == launch["released"]
    report = decision(tag)
    if manifest["menus"]:
        assert manifest["menus"] == [str(ROOT / verify(spec)["path"]) for spec in report["ranked_lists"]]
    sources = dict(packet=pin(packet(tag)), domain=verify(launch["domain"]), first=verify(launch["first"]),
                   manifest=verify(launch["manifest"]), menus=report["ranked_lists"] if manifest["menus"] else [])
    return sources, manifest


def inputs(sources):
    spec = lambda k: ROOT / verify(sources[k])["path"]
    packet, root, first = (read(spec(k)) for k in ("packet", "domain", "first"))
    stored = menus([ROOT / item["path"] for item in sources["menus"]], first)
    return packet, root, stored


def frame(path, packet, root, stored, released, card_splits=CARD_SPLITS, row_splits=ROW_SPLITS):
    n, a = packet["n"], packet["a"]
    paths = path_graph(packet)
    assert len(root["root_domains"]) == (a + paths.base_count) * n
    assert set(released).isdisjoint(dict(packet["moves"]))
    basic, retained = retained_masks(SimpleNamespace(n=n, moves=dict(packet["moves"])), root, stored, released)
    forward = basic["root_domains"]
    full = (1 << n) - 1
    states = [transpose(forward[(a+i)*n:(a+i+1)*n], n) for i in range(paths.base_count)]
    states.extend([full] * n for _ in range(paths.states - paths.base_count))
    for state, site, glyph in paths.anchors:
        states[state][glyph] &= 1 << site
    reader_mask = sum(1 << site for site in packet["sites"])
    for state, glyph in paths.hidden:
        states[state][glyph] &= reader_mask
    with path.open("w") as stream:
        stream.write(f"{n} {a} {paths.states} {card_splits} {row_splits}\n")
        def line(seq):
            stream.write(" ".join(map(str, seq)) + "\n")

        line(packet["sites"])
        line([len(released), *released])
        line([len(paths.edges)])
        for left, right, x, glyph in paths.edges:
            line([a+left, a+right, x, glyph])
        fixed = dict(packet["moves"])
        for x in range(a):
            if x in fixed:
                line([1, packed(fixed[x])])
            elif x in retained:
                line([len(retained[x]), *(packed(row) for row in retained[x])])
            else:
                line([-1])
        for table in [forward[i*n:(i+1)*n] for i in range(a)] + states:
            line(v for mask in table for v in (mask & ((1 << 64) - 1), mask >> 64))
    return paths, retained


def read_cut(path, packet, root, paths):
    n, a = packet["n"], packet["a"]
    with path.open() as stream:
        status, operations, tested, dead, useful = stream.readline().split()
        counts = [int(v) for v in stream.readline().split()]
        tables = []
        for line in stream:
            values = list(map(int, line.split()))
            assert len(values) == n*2
            tables.append([v | (hi << 64) for v, hi in zip(values[::2], values[1::2], strict=True)])
    assert status in {"COMPLETE", "PARTIAL_CPU_CAP", "SCOPED_UNSAT"}
    assert len(tables) == a + paths.states and len(counts) == a
    masks = [item for table in tables[:a] for item in table]
    for p in range(paths.base_count):
        masks.extend(transpose(tables[a+p], n))
    assert all(before & after == after for before, after in zip(root["root_domains"], masks, strict=True))
    if status != "SCOPED_UNSAT":
        assert all(counts) and all(masks)
    return tables, counts, dict(status=status, operations=int(operations), tested=int(tested),
                                dead=int(dead), useful=int(useful)), dict(root, root_domains=masks)


def cut(label, packet, root, stored, released, *, budget=CUT_CPU, splits=(CARD_SPLITS, ROW_SPLITS),
        cutoff=float("inf"), audit=None, transient=False):
    started = cpu()
    input_file = WORK / f"{label}.paths.in"
    output_file = WORK / f"{label}.paths.out"
    paths, retained = frame(input_file, packet, root, stored, released, *splits)
    n = packet["n"]
    before = {x: candidate_count(masks_for(root, x, n)) for x in released}
    left = budget - (cpu() - started) - 3
    assert left > 0 and cutoff > awake()
    run([str(BINARY), str(input_file), str(output_file), f"{left:.6f}"],
        check=True, timeout=cutoff-awake() if cutoff < float("inf") else None)
    tables, counts, trace, narrowed = read_cut(output_file, packet, root, paths)
    result = dict(**trace, released=released, before=before, after={x: counts[x] for x in released},
                  retained_before={x: len(rows) for x, rows in retained.items()},
                  retained_after={x: counts[x] for x in retained},
                  hidden_observations=len(paths.hidden), all_tables=len(tables),
                  cpu_seconds=round(cpu() - started, 6))
    assert result["cpu_seconds"] <= budget
    for x in released:
        assert counts[x] == candidate_count(tables[x])
    if audit is not None:
        result["audit"] = audit(tables, counts, retained, paths, trace)
    if transient:
        input_file.unlink()
        output_file.unlink()
    else:
        root_file = WORK / f"{label}.cut.json"
        write(root_file, narrowed)
        result["bulk"] = dict(frame=pin(input_file), tables=pin(output_file), reader_domains=pin(root_file))
    result["cpu_seconds"] = round(cpu()-started, 6)
    return result


def key_fits(packet, tables, key, paths=None):
    n, a = packet["n"], packet["a"]
    assert all(fits(row, tables[x], n) for x, row in enumerate(key["T"]))
    assert all(tables[a][glyph] & (1 << site) for site, glyph in enumerate(key["q"]))
    if paths is not None:
        for text, message in zip(key["plaintext"], paths.messages, strict=True):
            deck = list(key["q"])
            for letter, state in zip(text[:len(message)], message, strict=True):
                assert all(tables[a+state][glyph] & (1 << site) for site, glyph in enumerate(deck))
                shifted = deck[1:] + deck[:1]
                deck = [shifted[old] for old in key["T"][letter]]
    return True
