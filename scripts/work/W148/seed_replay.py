"""Rebuild every emitted synthetic input from the final code without overwriting it."""

from collections import Counter
import json
import time
from unittest.mock import patch

import carrier
import generate
import offset
from common import OUTPUT, dump, load
from law import RULES


def audit():
    start = time.monotonic()
    files = Counter()

    def compare(path, value):
        # Normalize the freshly reconstructed Python containers as JSON first.
        expected = json.loads(json.dumps(value, ensure_ascii=False))
        assert load(path) == expected, path
        experiment = path.parts[path.parts.index("work_W148") + 1]
        files[experiment] += 1

    with patch.object(generate, "dump", compare), patch.object(offset, "dump", compare), patch.object(carrier, "dump", compare):
        generate.generate("main", (1, 11, 21, 31), 2)
        generate.generate("wider", (2, 12, 22, 32), 2)
        offset.generate_projection()
        offset.generate_projection("boundary", (4, 14, 24, 34))
        for experiment, (runes, table) in RULES.items():
            generate.generate(experiment, runes, 2, filler_law=table)
        carrier.generate()
        carrier.generate("unregistered", 24, (2, 12, 22), 27, expose_training_spans=False)

    result = {"matching_json_files": dict(files), "total": sum(files.values()), "seconds": time.monotonic() - start}
    dump(OUTPUT / "seed_replay.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    audit()
