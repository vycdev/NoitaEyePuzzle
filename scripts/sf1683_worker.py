"""Run a single practice-puzzle stage with an explicit input allowlist."""

import ctypes
from pathlib import Path
import sys

from fm1577_common import awake, read, write
from sm1645_prefix import restrict_worker


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, output, deadline, *args = sys.argv[1:]
    output, stop = Path(output), float(deadline)
    paths = [output, output.with_suffix('.json.tmp')]
    if mode == 'tiny':
        restrict_worker(paths)
        from sf1683_checks import check
        write(output, check(stop))
        return
    packet, = map(Path, args[:1])
    paths.append(packet)
    if mode in ('finish', 'build'):
        seed = Path(args[1])
        restrict_worker(paths + [seed])
        from sf1683_prefix import search
        search(read(packet), read(seed)['key'], int(args[2]), stop,
               lambda row: write(output, row), build_only=mode == 'build')
        return
    restrict_worker(paths)
    from sf1683_proposal import SMOOTH_SECONDS, match_counts, random_key, smooth
    # The opened/worker-local packet is public to this child. No answer is read.
    data = read(packet)
    if mode == 'smooth':
        key, metrics = smooth(data, min(awake()+SMOOTH_SECONDS, stop-4))
    elif mode == 'random':
        key, metrics = random_key(data, int(args[1])), dict(seed=int(args[1]))
    else:
        raise ValueError(mode)
    write(output, dict(status='LEGAL', key=key, matches=match_counts(data, key), **metrics))


if __name__ == '__main__':
    main()
