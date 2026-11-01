"""Exact path/function AST reader. Never imports or executes historical modules."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / "generated" / "extraction.jsonl"

def log(event):
    event["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with AUDIT.open("a") as stream:
        stream.write(json.dumps(event, sort_keys=True) + "\n")

def extract(path, names, phase="independent"):
    path = str(Path(path).absolute())
    config = json.loads((ROOT / "ALLOWLIST.json").read_text())
    allowed = dict(config["preseal_scientific"])
    if phase == "comparison":
        seal = ROOT / "INDEPENDENT_SEAL.json"
        if not seal.exists():
            log({"action": "deny", "path": path, "names": names, "reason": "no seal"})
            raise PermissionError("comparison requires independent seal")
        allowed.update(config.get("postseal_ast", {}))
    if path not in allowed or any(name not in allowed[path] for name in names):
        log({"action": "deny", "path": path, "names": names, "reason": "unlisted path/function"})
        raise PermissionError("unlisted path/function (rejected before file read)")
    data = Path(path).read_bytes()
    syntax = ast.parse(data, filename=path)
    functions = {node.name: node for node in syntax.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    constants = {}
    # Literal containers may spell finite index lists as list(range(k)). No
    # imports, attribute calls, comprehensions, names or arbitrary calls qualify.
    def literal_syntax(node):
        if isinstance(node, ast.Constant):
            return isinstance(node.value, (int, float, str, bool, type(None)))
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            return all(literal_syntax(n) for n in node.elts)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return literal_syntax(node.operand)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('list', 'tuple', 'range') and not node.keywords:
            return all(literal_syntax(n) for n in node.args)
        return False
    for node in syntax.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if literal_syntax(node.value):
                constants[node.targets[0].id] = node
    missing = [name for name in names if name not in functions and name not in constants]
    if missing:
        log({"action": "missing", "path": path, "names": missing})
        raise LookupError("INPUT_LIMITED: missing requested definitions")
    nodes = [functions.get(name, constants.get(name)) for name in names]
    dependencies = {n.id for node in nodes for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    nodes += [node for name, node in constants.items() if name in dependencies and name not in names]
    nodes.sort(key=lambda n: n.lineno)
    output = "\n\n".join(ast.get_source_segment(data.decode(), node) for node in nodes)
    log({"action": "allow", "path": path, "names": names, "constants": [n.targets[0].id for n in nodes if isinstance(n, ast.Assign)], "file_sha256": hashlib.sha256(data).hexdigest(), "extracted_sha256": hashlib.sha256(output.encode()).hexdigest()})
    return output

def denial_controls():
    generator = "/Users/vycdev/code/NoitaEyePuzzle-lane2/results/delayed_rung_reissue_20261101/source_model795.py"
    cases = [(generator, ["make_key"]), (generator, ["source", "encode"]), ("/never/read/unlisted/source_probability.py", ["source"])]
    for path, names in cases:
        try:
            extract(path, names)
        except PermissionError:
            continue
        raise AssertionError("denial control leaked")
    return {"denials_passed": len(cases)}

if __name__ == "__main__":
    if sys.argv[1:] == ["--denial-controls"]:
        print(json.dumps(denial_controls()))
    else:
        print(extract(sys.argv[1], sys.argv[2:]))
