"""Adapt the supplied-move Separator16 puzzle binary without spawning a subprocess."""

import argparse
import json
import os
from pathlib import Path
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    for name in ('packet', 'guess', 'verdict', 'key'):
        parser.add_argument(f'--{name}', required=True, type=Path)
    parser.add_argument('--cpu-cap', required=True, type=int)
    args = parser.parse_args()
    packet, guess = (json.loads(path.read_bytes()) for path in (args.packet, args.guess))
    if packet['kind'] not in {'practice', 'control', 'toy'}:
        parser.error('This supplied-move reader accepts only synthetic packets')
    n, a = packet['n'], packet['a']
    bodies = packet['ciphertext']
    rows = [[n, a, packet['width'], len(bodies)], [-1] * a, [-1] * n,
            packet['separator_row']]
    for body, spaces in zip(bodies, guess['spaces'], strict=True):
        spaces = set(spaces)
        rows.append([len(body)])
        rows.extend([(-1 if i >= guess['depth'] else a - 1 if i in spaces else -2), glyph]
                    for i, glyph in enumerate(body))
    rows.extend([[0] * a] * (a + 1)**2)
    wire = args.verdict.with_name('native-input.txt')
    wire.write_text(''.join(' '.join(map(str, row)) + '\n' for row in rows))
    deadline = time.clock_gettime(time.CLOCK_UPTIME_RAW) + 525
    args.binary.resolve(strict=True)
    os.execv(args.binary, [str(args.binary), str(wire), str(args.key), str(args.verdict),
                          str(args.verdict.with_name('native-progress.jsonl')),
                          str(args.cpu_cap), str(deadline), '1'])


if __name__ == '__main__':
    main()
