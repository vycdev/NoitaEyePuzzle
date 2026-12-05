"""Generate and qualify a native checker that can load a previously verified prefix."""

import subprocess

from common import GEN, RESULTS, load, sha
from native_replay import COMPILER_INPUT, TARGET, native
from replay_controls import pigeonholes

SOURCE = GEN / "root_rup_prefix.cpp"
CHECKER = GEN / "root_rup_prefix"


def build():
    pins = load(TARGET)["qualification"]
    assert sha(COMPILER_INPUT) == pins["checker_source_sha256"]
    source = COMPILER_INPUT.read_text()
    substitutions = (
        ('if (argc != 3)', 'if (argc != 4)'),
        ('usage: root_rup input.cnf proof.rup', 'usage: root_rup_prefix input.cnf proof.rup checked_prefix'),
        ('        std::ifstream formula(argv[1]);',
         '        const auto checked_prefix = std::stoull(argv[3]);\n        std::ifstream formula(argv[1]);'),
        (
            '            if (!checker.proves(row)) {\n                if (switched',
            '            if (checked < checked_prefix && row.empty()) {\n'
            '                throw std::runtime_error("closing empty clause is inside the claimed prefix");\n'
            '            }\n'
            '            if (checked >= checked_prefix && !checker.proves(row)) {\n'
            '                if (switched',
        ),
    )
    for before, after in substitutions:
        assert source.count(before) == 1
        source = source.replace(before, after)
    SOURCE.write_text(source)
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(SOURCE), "-o", str(CHECKER)], check=True)


def resume(clauses, top, packed, limit, prefix):
    result = native(clauses, top, packed, limit, work_stem="prefix_check",
                    checker=CHECKER, extra=(str(prefix),))
    result["checked_prefix"] = prefix
    if result["status"] == "UNSAT":
        result["checked_suffix"] = result["additions"] - prefix
        assert result["checked_suffix"] > 0
    return result


def qualify():
    build()
    toy = load(RESULTS / "replay_controls.json")["records"][0]
    clauses, top = pigeonholes(toy["holes"])
    path = GEN / f"delete_every_{toy['holes']}.rup.gz"
    assert sha(path) == toy["proof_sha256"]
    proof = resume(clauses, top, path, 4, 1)
    bad = resume(clauses, top, path, 4, toy["native"]["additions"] + 1)
    assert proof["status"] == "UNSAT" and proof["additions"] == toy["native"]["additions"]
    assert bad["status"] == "UNKNOWN" and "inside the claimed prefix" in bad["reason"]
    return {"valid": proof, "bad_prefix": bad, "source_sha256": sha(SOURCE),
            "binary_sha256": sha(CHECKER)}
