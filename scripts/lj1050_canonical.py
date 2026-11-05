"""Frozen timing-blind transcript identity for the Noita puzzle engine.

Only the two top-level measured-duration fields in each output row are removed.
Nested data, row order, unknown fields, counters, witnesses and flags survive.
"""
import hashlib
import json
import math

TIMINGS = ('seconds', 'joint_seconds')

def split(rows):
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError('Transcript must be an ordered list of engine objects')
    kept, timings = [], []
    for index, row in enumerate(rows):
        removed = {key: row[key] for key in TIMINGS if key in row}
        if not all(type(v) in (float, int) and math.isfinite(v) and v >= 0
                   for v in removed.values()):
            raise ValueError('Invalid measured duration')
        timings.append(dict(row=index, values=removed))
        kept.append({key: value for key, value in row.items() if key not in TIMINGS})
    return kept, timings

def semantic_output(rows):
    return split(rows)[0]

def canonical_bytes(rows):
    return json.dumps(semantic_output(rows), sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('utf-8')

def canonical_sha256(rows):
    return hashlib.sha256(canonical_bytes(rows)).hexdigest()

def parse_raw(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate transcript key: '+key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError('Nonfinite JSON: '+value)
    return [json.loads(line, object_pairs_hook=unique, parse_constant=invalid)
            for line in raw.splitlines() if line.strip()]
