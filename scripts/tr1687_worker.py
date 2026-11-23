"""Run one synthetic-practice worker with an explicit file allowlist."""

import ctypes
from pathlib import Path
import sys

from fm1577_common import ROOT, awake, read, write
from sm1645_prefix import restrict_worker

WORK = ROOT/'generated/toprows31_1687'


def temporary(path):
    return path.with_suffix(path.suffix + '.tmp')


def generate(output, stop, freeze):
    import cb1654_generate as generator
    plan = read(freeze)
    generator.WORK = WORK
    generator.FI = plan['fresh_finnish']['id']
    master = bytes.fromhex(plan['fresh_finnish']['master_seed_hex'])

    def seed(length):
        assert length == len(master) == 32
        return master

    generator.token_bytes = seed
    generator.generate(output, stop, ROOT/plan['fresh_finnish']['generation_plan']['path'])


def smooth(output, stop, prefix, tables, seed, archive_at=None):
    import numpy as np
    from tr1687_rank import top_domains
    from tr1687_sat import LADDER, SMOOTH_SECONDS
    from tr1687_smoother import match_counts, smooth as smoother

    packet = read(prefix)
    key, metrics, weights, masks, archive = smoother(
        packet, min(awake()+SMOOTH_SECONDS, stop-7), archive_at)
    domains = top_domains(weights, masks, LADDER[-1], seed)
    assert [row[0] for row in domains['smoother']] == key['T']
    with tables.open('wb') as stream:
        extra = {} if archive is None else {'archived_weights': archive}
        np.savez(stream, weights=weights, mask=masks, **extra)
    write(output, dict(status='RANKED', proposal_matches=sum(match_counts(packet, key)),
                       metrics=metrics, archived_table_captured=archive is not None, **domains))


def eager(output, stop, packet, assets, prior, metrics):
    from ef1662_ending import key_stream
    import lg1603_worker as stock

    stock.c1.ASSETS = assets
    restrict_worker([packet, output, temporary(output), metrics, temporary(metrics),
                     Path(stock.c1.GUARDS), *map(Path, stock.c1.paths('fi')),
                     *([prior] if prior else [])])
    began = awake()

    def report(row):
        write(metrics, row | dict(awake_seconds=awake()-began))

    stock.key_stream = lambda data, case, hint, seed, end: key_stream(
        data, case, hint, seed, end, 'eager', report)
    stock.search(packet, prior, output, stop, 'fi')


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, output, deadline, *args = sys.argv[1:]
    output, stop = Path(output), float(deadline)
    files = [output, temporary(output)]
    if mode == 'generate':
        generate(output, stop, Path(args[0]))
    elif mode == 'tiny':
        restrict_worker(files)
        from tr1687_checks import check
        write(output, check(stop))
    elif mode == 'smooth':
        prefix, tables = map(Path, args[:2])
        restrict_worker(files+[prefix, tables])
        archive = tuple(map(int, args[3:])) or None
        smooth(output, stop, prefix, tables, int(args[2]), archive)
    elif mode == 'search':
        packet, ranking = map(Path, args[:2])
        restrict_worker(files+[packet, ranking])
        from tr1687_sat import search
        search(read(packet), read(ranking)[args[2]], stop, lambda row: write(output, row))
    elif mode == 'eager':
        packet, assets, prior, metrics = map(Path, args)
        eager(output, stop, packet, assets, None if prior == Path('-') else prior, metrics)
    else:
        raise ValueError(mode)


if __name__ == '__main__':
    main()
