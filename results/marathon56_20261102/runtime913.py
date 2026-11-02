"""Step 913 execution adapter; copied scientific primitives stay byte-identical."""
import common901 as frozen
import datetime
import hashlib
import subprocess

frozen.START = datetime.datetime(2026, 11, 2, 15, 1, 57, tzinfo=datetime.timezone.utc)


def seed913(tag):
    if tag.startswith('901|inherited-I-key|'):
        tag = '913|' + tag[4:]
    assert tag.startswith('913|'), tag
    return int.from_bytes(hashlib.sha256(tag.encode()).digest(), 'big')


frozen.seed = seed913
from common901 import *


def clock(stage, **kw):
    now = datetime.datetime.now(datetime.timezone.utc)
    awake = (now - START).total_seconds()
    row = dict(utc=now.isoformat(), stage=stage, awake_seconds=awake,
               machine_seconds=machine_seconds(), **kw)
    with (P / 'CLOCK.jsonl').open('a') as f:
        f.write(canonical(row) + '\n')
    print(canonical(row), flush=True)
    assert awake < 12600, '3.5h awake cap'
    assert machine_seconds() < 3600, '60m numerical cap'
    return row


def build():
    clock('STAGE0_BUILD_BEFORE')
    t = time.monotonic()
    for files, name in [(['observer899.cpp'], 'observer'),
                        (['source901.cpp'], 'source'),
                        (['vendor/core751.cpp', 'vendor/walk770.cpp', 'vendor/core759.cpp'], 'vendor'),
                        (['vendor/native879.cpp'], 'native879'),
                        (['inverse901.cpp'], 'inverse901')]:
        subprocess.run(['clang++', '-O3', '-std=c++17', '-dynamiclib', *files,
                        '-o', str(G / (name + '.dylib'))], cwd=P, check=True)
    charge('build', t)
    clock('STAGE0_BUILD_CHECKPOINT')


if __name__ == '__main__':
    build()
