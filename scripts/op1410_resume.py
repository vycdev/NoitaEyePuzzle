"""Bind the missing grading import and resume from frozen decoder receipts."""

import ast
from pathlib import Path
import sys

import op1410_portfolio as portfolio
from op1410_common import R, ROOT, check_pin, checkpoint, pin, read


def grading_function():
    # Reuse the committed scoring body after its stream seal. No search,
    # selector, flag or guard logic is replaced.
    path = ROOT / "scripts/op1410_portfolio.py"
    tree = ast.parse(path.read_text())
    scoring = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == "decode_case")
    body = next(i for i, stmt in enumerate(scoring.body)
                if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
                and isinstance(stmt.value.func, ast.Name) and stmt.value.func.id == "evaluate")
    wrapper = ast.parse("def grade_sealed(tag, packet, bank, receipts, flags, start):\n    pass")
    wrapper.body[0].body = scoring.body[body:]
    space = vars(portfolio).copy()
    exec(compile(ast.fix_missing_locations(wrapper), str(path), "exec"), space)
    return space["grade_sealed"]


def resume():
    portfolio.Path = Path
    portfolio.verify_design()
    original_decode = portfolio.decode_case
    grade_sealed = grading_function()

    def decode_case(tag, packet, bridge, flags):
        path = R / f"SEALED_{tag}.json"
        if not path.exists():
            return original_decode(tag, packet, bridge, flags)
        data = read(path)
        begin = read(R / f"DECODE_{tag}_BEGIN.json")
        start = read(R / "START.json")["start_awake"] + begin["awake_seconds"]
        assert begin["bridge"] == pin(bridge) and begin["flags"] == flags
        return grade_sealed(tag, packet, check_pin(data["prefilter"]["bank"]), data["beams"],
                            flags, start)

    def preserve_begin(name, **fields):
        path = R / f"{name}.json"
        if name == "STAGE3_BEGIN" and path.exists():
            return read(path)
        return checkpoint(name, **fields)

    portfolio.decode_case = decode_case
    portfolio.checkpoint = preserve_begin
    if not (R / "GRADING_RUNTIME_FIX.json").exists():
        checkpoint("GRADING_RUNTIME_FIX",
                   issue="The frozen parser referenced Path without a binding after EN_c sealed.",
                   correction="Bind pathlib.Path and resume at the unchanged post-seal grader.",
                   adapter=pin(Path(__file__).resolve()), sealed=pin(R / "SEALED_EN_c.json"),
                   decoder_settings_unchanged=True)
    if sys.argv[1] == "stage3":
        portfolio.stage3()
    elif sys.argv[1] == "stage4":
        import op1410_quarter
        op1410_quarter.stage4()
    else:
        raise ValueError(sys.argv[1])


if __name__ == "__main__":
    resume()
