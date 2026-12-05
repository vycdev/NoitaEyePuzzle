#!/usr/bin/env python3
"""Replay the capped run's Eye and synthetic stages with separate receipts."""

import json
import time

from replay import physical_eyes
from replicated import calibrated, case_source, run_controls, screen
from screen import INPUT, ROOT, load_eyes


OUT = ROOT / "results/work/W320"


def write(name, result):
    (OUT / name).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def main():
    source = case_source()
    begin = time.process_time()
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye = screen(eyes, source)
    eye_time = time.process_time() - begin
    write("replicated_eye.json", {"eye": eye, "cpu_seconds": eye_time})
    print(json.dumps({"orders": eye["orders"], "reference_orders": eye["reference"]["orders"],
                      "eye_cpu_seconds": eye_time}), flush=True)

    begin = time.process_time()
    controls = run_controls(source)
    control_time = time.process_time() - begin
    power = calibrated(controls)
    write("replicated_controls.json", {"controls": controls, "calibrated": power,
                                       "cpu_seconds": control_time})
    print(json.dumps({"calibrated": power, "controls_cpu_seconds": control_time}), flush=True)


if __name__ == "__main__":
    main()
