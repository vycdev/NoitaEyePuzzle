#!/usr/bin/env python3
"""Verify which shared-word witnesses lie entirely in the preserved prefix."""

import json
import time

from anchors import test
from replay import physical_eyes
from replicated import case_source
from screen import INPUT, ROOT, load_eyes


OUT = ROOT / "results/work/W320"


def main():
    begun = time.process_time()
    full = json.loads((OUT / "anchors_eye.json").read_text(encoding="utf-8"))["eye"]
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    prefix = test(tuple(body[:25] for body in eyes), case_source())
    full_sets = [{tuple(map(tuple, layout)) for layout in group} for group in full]
    assert all(set(local) <= original for local, original in zip(prefix, full_sets))
    result = {
        "prefix_counts": list(map(len, prefix)),
        "full_counts": list(map(len, full_sets)),
        "all_layouts_preserved": all(set(local) == original for local, original in zip(prefix, full_sets)),
        "cpu_seconds": time.process_time() - begun,
    }
    (OUT / "anchors_prefix.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
