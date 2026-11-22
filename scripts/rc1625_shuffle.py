"""Run the stock ending with a trace of withheld tails for readability review."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch

from cf1583_pins import cuts_of
import lg1603_worker as frozen


def main(output, stop, packet, prior, assets, trace):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    frozen.c1.ASSETS = assets
    frozen.restrict([packet, prior, output, output.with_suffix('.json.tmp'), trace,
                     Path(frozen.c1.GUARDS), *map(Path, frozen.c1.paths('en'))])
    cuts = cuts_of(frozen.read(packet)['crib'])
    key_stream = frozen.key_stream
    with trace.open('x', buffering=1) as tails:
        def observe(*args):
            inner = key_stream(*args)
            try:
                while True:
                    try:
                        key = next(inner)
                    except StopIteration as done:
                        return done.value
                    withheld = [body[cut:] for body, cut in zip(key['plaintext'], cuts, strict=True)]
                    tails.write(json.dumps(withheld, separators=(',', ':')) + '\n')
                    yield key
            finally:
                inner.close()

        with patch.object(frozen, 'key_stream', observe):
            frozen.search(packet, prior, output, stop, 'en')


if __name__ == '__main__':
    out, stop, packet, prior, assets, trace = sys.argv[1:]
    main(Path(out), float(stop), *map(Path, (packet, prior, assets, trace)))
