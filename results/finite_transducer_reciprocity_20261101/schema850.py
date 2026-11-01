"""Only shared schema, canonical JSON and accounting plumbing; no semantics."""
import json
import os
import signal
import faulthandler
import resource
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KEYS = ('constructions', 'transitions', 'visits', 'labels', 'rows', 'bytes')
GLOBAL = dict(zip(KEYS, (100000, 10000000, 20000000, 12000000, 2000000, 2000000000)))
COMPONENT = dict(zip(KEYS, (6300, 300000, 500000, 700000, 20000, 20000000)))


def entry():
    faulthandler.enable()
    signal.alarm(0)
    signal.setitimer(signal.ITIMER_REAL, 0)
    resource.setrlimit(resource.RLIMIT_CPU, (7, 7))
    os.environ.update(TMPDIR=str(ROOT/'generated/tmp'), XDG_CACHE_HOME=str(ROOT/'generated/cache'))


class Meter:
    def __init__(self):
        self.n = dict.fromkeys(KEYS, 0)

    def add(self, key, n=1):
        self.n[key] += n

    def path(self, length):
        self.add('constructions')
        self.add('transitions', length)
        self.add('labels', 4*length+2)


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def stored_nodes(value, meter):
    # Every serializer visit is charged, including repeated report copies.
    stack = [value]
    while stack:
        value = stack.pop(); meter.add('labels')
        if isinstance(value, dict):
            stack.extend(value.values())
        elif isinstance(value, list):
            stack.extend(value)


def write(path, value, meter):
    stored_nodes(value, meter)
    raw = (dump(value)+'\n').encode()
    Path(path).write_bytes(raw)
    meter.add('bytes', len(raw))
    meter.add('rows')


def lines(path, values, meter):
    with Path(path).open('w') as f:
        for value in values:
            stored_nodes(value, meter)
            raw = dump(value)+'\n'
            f.write(raw)
            meter.add('bytes', len(raw.encode()))
            meter.add('rows')


def read(path, meter):
    raw = Path(path).read_bytes()
    meter.add('bytes', len(raw))
    return json.loads(raw)
