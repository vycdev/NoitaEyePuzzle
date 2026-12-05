"""Compare independent incidence and shifted-sum ceilings to the frozen results."""

import json
import subprocess
import time

from core import RESULTS, WORK
from run import write


def main():
    start = time.monotonic()
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    plants = json.loads((RESULTS / "plants.json").read_text())
    batches = [(row["arrows"], {d: r for d, r in enumerate(row["by_prefix"])})
               for row in exposure["witnesses"].values()]
    batches.extend((list(enumerate(row["permutation"])), {83: row["scores"]}) for row in plants["packets"])
    request = [str(len(batches))]
    request.extend(" ".join(str(v) for v in [len(pairs)] + [k for cell in pairs for k in cell])
                   for pairs, _ in batches)
    output = subprocess.run([WORK / "ceilings"], check=True, text=True, capture_output=True,
                            input="\n".join(request) + "\n")
    compared = set()
    for line in output.stdout.splitlines():
        i, d, *counts = map(int, line.split())
        expected = batches[i][1].get(d)
        if expected is None:
            continue
        flat = [expected[kind][metric][field]
                for kind in ("affine", "projective")
                for metric in ("observed", "permutation_ceiling", "complete_ceiling")
                for field in ("value", "ties")]
        assert counts == flat, (i, d, counts, flat)
        compared.add((i, d))
    assert compared == {(i, d) for i, (_, queries) in enumerate(batches) for d in queries}
    write("ceiling_replay.json", {"rows": len(compared), "compared_score_and_tie_fields": 12 * len(compared),
                                    "menu": 571704, "seconds": time.monotonic() - start})


if __name__ == "__main__":
    main()
