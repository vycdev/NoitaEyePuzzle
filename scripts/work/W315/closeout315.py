"""Shared compact receipt writer for the independent W315 follow-ups."""

import json
import subprocess

from frames import BULK, RESULTS

CPU_LIMIT = 1200


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(path, data):
    raw = json.dumps(data, separators=(",", ":"), sort_keys=True).encode() + b"\n"
    if path.parent != RESULTS or len(raw) >= 1_048_576:
        raise ValueError(f"Invalid closeout receipt {path}")
    temp = BULK / (path.name + ".tmp")
    temp.write_bytes(raw)
    temp.replace(path)
