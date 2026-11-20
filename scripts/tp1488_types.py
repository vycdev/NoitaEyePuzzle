"""Expose the frozen clause engine's move selectors in repository-local copies."""
from pathlib import Path

from sc1409_replay_io import pin

WORK = Path("generated/tp1488")
COPIES = WORK / "engine"


def move_type(row):
    return {0: 0, 3: 1, 4: 2}[sum(i != card for i, card in enumerate(row))]


def assumptions(encoding, assignment):
    return [encoding.moves[int(letter)].type_literals[choice]
            for letter, choice in sorted(assignment.items(), key=lambda item: int(item[0]))]


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def build_copies():
    COPIES.mkdir(exist_ok=True)
    replay = Path("scripts/sc1409_replay_sat.py").read_text()
    replay = replace_once(
        replay, "from sc1409_replay_io import parse, read, write",
        "from sc1409_replay_io import parse, read, write\n"
        "from nm1399_run import legal_row\nfrom tp1488_types import move_type",
    )
    replay = replace_once(
        replay,
        "        if all(mask.bit_count() == 1 for mask in masks):\n            continue",
        "        if all(mask.bit_count() == 1 for mask in masks):\n"
        "            row = [(old - 1) % size for old in move.selected(set(), inverse=True)]\n"
        "            move.type_literals = tuple(formula.fresh() for _ in range(3))\n"
        "            formula.exactly_one(move.type_literals)\n"
        "            if legal_row(row, size, case.readers, x):\n"
        "                formula.add(move.type_literals[move_type(row)])\n"
        "            else:\n"
        "                formula.add()\n"
        "            continue",
    )
    replay = replace_once(
        replay, "        formula.exactly_one([identity, triangle, swaps])",
        "        move.type_literals = (identity, triangle, swaps)\n"
        "        formula.exactly_one(move.type_literals)",
    )
    encoding = replace_once(
        Path("scripts/sc1409_sat.py").read_text(),
        "from sc1409_replay_sat import FALSE, TRUE, Formula, Permutation, awake, key_variables",
        "from sc1409_replay_sat import FALSE, TRUE, Formula, Permutation, awake\n"
        "from tp1488_replay import key_variables",
    )
    engine = replace_once(Path("scripts/cg1426_pool.py").read_text(),
                          "from sc1409_sat import", "from tp1488_encoding import")
    engine = replace_once(
        engine, "import sys\n", "import sys\n\nfrom tp1488_types import assumptions\n",
    )
    engine = replace_once(
        engine, "mode, guided=False):", "mode, guided=False, types=None):",
    )
    engine = replace_once(
        engine, "        get = FixedValues(solver)",
        "        type_assumptions = assumptions(encoding, types or {})\n"
        "        policy['assumed_type_count'] = len(type_assumptions)\n"
        "        get = FixedValues(solver)",
    )
    engine = replace_once(
        engine, "            result = solver.solve_limited()",
        "            result = solver.solve_limited(assumptions=type_assumptions)",
    )
    engine = replace_once(
        engine, '    assert len(settings) == 4 or settings[4:] == ["--guided"]',
        "    assert len(settings) == 5",
    )
    engine = replace_once(
        engine, "settings[3], guided=len(settings) == 5)",
        "settings[3], types=read(settings[4]))",
    )
    files = {}
    for name, content in (("replay", replay), ("encoding", encoding), ("pool", engine)):
        path = COPIES / f"tp1488_{name}.py"
        compile(content, str(path), "exec")
        path.write_text(content)
        files[name] = pin(path)
    return files
