"""Run the frozen E+P practice-puzzle engine with the declared alternate seed."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd() / "scripts"))
import kn25_1493_eager as engine

started = engine.awake()
packet, root, output, deadline, limit, invoked, arm = sys.argv[1:]
assert engine.SEED == 1409 and arm == "E+P"
engine.SEED = 1537
engine.solve(engine.load_case(packet), engine.read(root), Path(output),
             float(deadline), int(limit), started, float(invoked), arm)
