"""Clock and file custody for the step 2081 puzzle experiment."""

from hashlib import sha256
from random import Random

from ft1578_runtime import ROOT, awake, environment, free_disk, read, utc, write


OUT = ROOT / 'results/windowseed_2081_20261129'
WORK = OUT / 'generated'
BUILD = WORK / 'build'
START = read(OUT / 'START.json')
END = START['uptime_s'] + START['hard_awake_s'] - 180


def seed(*parts):
    label = '/'.join(map(str, ('step2081/wsd2081-v1', *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], 'big')


def rng(*parts):
    return Random(seed(*parts))


def check():
    if awake() >= END:
        raise TimeoutError('Measured awake limit reached with three minutes reserved for closeout')
    return END - awake()


def checkpoint(stage, **fields):
    receipt = dict(utc=utc(), awake_s=round(awake() - START['uptime_s'], 3), **fields)
    write(OUT / f'{stage}.json', receipt)
    print(stage, receipt.get('status'), receipt['awake_s'], flush=True)
    return receipt


def begin(stage):
    check()
    environment(WORK / 'tmp')
    return checkpoint(f'{stage}_START', status='RUNNING', free_bytes=free_disk())
