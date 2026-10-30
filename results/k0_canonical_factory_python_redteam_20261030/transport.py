"""Reader-only correction after zero-row precomparison stop.
The original frozen factory, physics, scorer, comparator and renderer are untouched.
Only intended regex search semantics replaces start-only match semantics. Identity
fields are adjacent as explicitly constructed in the producer exporter specification.
"""
import hashlib
import json
import re
from pathlib import Path
import factory as F
import pipeline as P

def select(path,ids,expected):
    pattern=re.compile(rb'"id"\s*:\s*"NAT"\s*,\s*"trial"\s*:\s*([0-9]+)\s*[,}]')
    out=[];h=hashlib.sha256();size=0
    with Path(path).open('rb') as f:
        for line in f:
            h.update(line);size+=len(line)
            m=pattern.search(line)
            if m and int(m.group(1)) in ids:out.append(json.loads(line))
    if (size,h.hexdigest())!=(expected['bytes'],expected['sha256']):raise P.Incomplete('carrier differs from pinned manifest '+str(path))
    return out

def selected_history(path,ids):
    pins=json.loads((P.P/'CONTRACT.json').read_bytes())['historical_expected_inventory']
    expected=next(z for z in pins if z['path']==str(path))
    return select(path,ids,expected)
