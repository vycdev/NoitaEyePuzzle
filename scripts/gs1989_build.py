"""Add the protected reader clauses to the pinned practice kernels."""

from ft1578_runtime import ROOT, pin, read, verify
from gs1989_run import ARCHIVE, SU, WORK, native, patched_kernel
from su1981_run import COMPILE

SCRIPTS = ROOT / "scripts"
BINARY = WORK / "gs1989-v1"
READER = WORK / "gs1989-reader-v1"


def replace_once(text, anchor, replacement):
    assert text.count(anchor) == 1, anchor
    return text.replace(anchor, replacement)


def build(end):
    frozen = {row["path"]: row for row in read(ARCHIVE / "FREEZE.json")["sources"]}
    root = ROOT / verify(frozen["scripts/cs1984_v1.cpp"])["path"]
    adapter = ROOT / verify(frozen["scripts/mc1986_root.inc"])["path"]
    reader = ROOT / verify(read(SU / "FREEZE.json")["source"])["path"]
    text = patched_kernel(root.read_text(), adapter.read_text())
    anchor = "    // The same propagation workspace serves every DFS level."
    text = replace_once(text, anchor, (SCRIPTS / "gs1989_guard.inc").read_text() + "\n" + anchor)
    anchor = "            const bool legal_bridges = propagate_bridges(s, changed);"
    text = replace_once(text, anchor,
                        "            const bool legal_bridges = propagate_guard(s, changed) &&\n"
                        "                propagate_bridges(s, changed) && propagate_guard(s, changed);")
    (WORK / "gs1989_root_kernel.inc").write_text(text)
    native([*COMPILE, "-I", WORK, SCRIPTS / "gs1989_v1.cpp", "-o", BINARY], end)

    # A complete support makes the guard a static mask on possible readers.
    anchor = "        initial.possible_move = initial.required_move = support;"
    text = replace_once(reader.read_text(), anchor, anchor +
                        "\n        initial.possible_sites &= ~(support | right(support));")
    terminal_source = WORK / "gs1989_reader.cpp"
    terminal_source.write_text(text)
    native([*COMPILE, terminal_source, "-o", READER], end)
    return [pin(path) for path in (BINARY, READER, WORK / "gs1989_root_kernel.inc", terminal_source)]
