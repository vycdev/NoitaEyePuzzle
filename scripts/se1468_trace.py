"""Trace a pilot's blind branch ancestry and match the planted path after sealing."""
from pathlib import Path

from se1468_packets import graph
from se1468_replay import CAP, FRONTIER
from se1468_runtime import WORK, children, iter_lines, native_path, pin, verify

SOURCE = WORK / "trace.cpp"
BINARY_TRACE = WORK / "trace"


def build(source_pin):
    """Add output-only ancestry logging to the exact F1 source."""
    source = Path(verify(source_pin)["path"]).read_text()
    condition = "if(ok&&propagate()){++legalchildren;enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree);if(depth==0)subtree_expanded.push_back(0);}"
    sample = "\\t"
    new_condition = (
        "if(ok&&propagate()){++legalchildren;parent=st->serial;cell=bv;chosen=y;side=arm;"
        "enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree);if(depth==0)subtree_expanded.push_back(0);}"
    )
    patches = (
        ("  auto enqueue=[&](int depth,int subtree){",
         '  ofstream ancestry(out+".ancestry.tsv"); ancestry.precision(17);\n'
         "  if(!ancestry)throw runtime_error(\"cannot write blind ancestry\\n\");\n"
         "  uint64_t parent=0;int cell=-1,chosen=-1,side=-1;\n"
         "  auto enqueue=[&](int depth,int subtree){"),
        ("   frontier.insert(std::move(st));",
         f"   ancestry<<st->serial<<\"{sample}\"<<parent<<\"{sample}\"<<expanded<<\"{sample}\"<<cell"
         f"<<\"{sample}\"<<chosen<<\"{sample}\"<<side<<\"{sample}\"<<depth<<\"{sample}\"<<p.decided"
         f"<<\"{sample}\"<<elapsed()<<'\\n';\n"
         "   frontier.insert(std::move(st));"),
        ("    bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));\n    " + condition,
         "    bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));\n    " + new_condition),
    )
    for old, new in patches:
        assert source.count(old) == 1
        source = source.replace(old, new)
    SOURCE.write_text(source)
    argv = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I",
            "scripts", SOURCE, "-o", BINARY_TRACE]
    timing = children([("build_trace", argv, 100)])["build_trace"]
    assert timing["returncode"] == 0 and not timing["watchdog"]
    return dict(source=pin(SOURCE), binary=pin(BINARY_TRACE), timing=timing,
                observation="Inputs remain blind. Output-only logging records enqueued states' binary ancestry.")


def trace_command(tag, reference_tag):
    inp = WORK / "inputs" / f"{reference_tag}.txt"
    assert inp.read_text().splitlines()[-1] == "- 0 frequent"
    return tag, [BINARY_TRACE.resolve(), inp.resolve(), native_path(tag).resolve(),
                 f"--frontier-{FRONTIER}"], CAP


def common_prefix(official, diagnostic):
    left, right = (native_path(tag, ".expansions.jsonl") for tag in (official, diagnostic))
    last = count = 0
    if not left.exists() or not right.exists():
        return dict(matching_records=0, last_common_completed_expansion=0, mismatch_after_expansion=None)
    with left.open("rb") as lhs, right.open("rb") as rhs:
        for first, second in zip(lhs, rhs):
            if first != second:
                return dict(matching_records=count, last_common_completed_expansion=last,
                            mismatch_after_expansion=last)
            count += 1
            last = int(first.split(b",", 1)[0].split(b":", 1)[1])
    return dict(matching_records=count, last_common_completed_expansion=last, mismatch_after_expansion=None)


def truth_cells(packet, truth):
    n = packet["n"]
    states, edges, _ = graph(packet)
    perm = [[(value + 1) % n for value in row] for row in truth["T"]]
    perm.append(truth["q"])
    perm.extend([None] * (states - 1))
    a = packet["a"]
    for parent, child, letter in edges:
        perm[a + child] = [perm[a + parent][i] for i in perm[letter]]
    return [x for row in perm for direction in (row, [row.index(i) for i in range(n)]) for x in direction]


def path_observation(official, diagnostic, packet, truth):
    shared = common_prefix(official, diagnostic)
    expected = truth_cells(packet, truth)
    last = shared["last_common_completed_expansion"]
    official_last = max((row["node"] for row in iter_lines(native_path(official, ".expansions.jsonl"))),
                        default=0)
    truth_serial = None
    depth_reached = -1
    first = None
    path = native_path(diagnostic, ".ancestry.tsv")
    if path.exists():
        with path.open() as body:
            for line in body:
                raw = line.split()
                assert len(raw) == 9
                serial, parent, node, cell, chosen, arm, depth, decided = map(int, raw[:8])
                if node > last:
                    break
                if cell < 0 or (parent == truth_serial and (expected[cell] == chosen) == (arm == 0)):
                    assert depth == depth_reached + 1
                    depth_reached, truth_serial = depth, serial
                    if decided > 0:
                        first = dict(depth=depth, scored_suffix_characters=decided, parent_expansion=node,
                                     diagnostic_seconds=float(raw[8]))
                        break
    return dict(**shared, official_last_completed_expansion=official_last,
                complete_official_prefix=last == official_last, deepest_common_planted_depth=depth_reached,
                first_scored=first)
