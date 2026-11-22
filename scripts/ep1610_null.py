"""Search a matched shuffle for one legal nine-message physical ending."""
import ctypes
from pathlib import Path
import sys

from cl1466_engine import load_case
from fm1577_common import read, write
from lg1603_worker import key_hint, key_stream, restrict


def main(output, stop, packet_path, key_path):
    restrict([output, output.with_suffix(".json.tmp"), packet_path, key_path])
    packet, case = read(packet_path), load_case(packet_path)
    prior = read(key_path)["certificate"] if key_path else None
    seed = key_hint(packet, prior)
    stream = key_stream(packet, case, prior, seed, stop)
    write(output, dict(status="SEARCHING", direct=seed is not None))
    try:
        certificate = next(stream)
    except StopIteration as done:
        write(output, dict(status=done.value, direct=False))
    else:
        write(output, dict(status="CERTIFICATE", certificate=certificate, direct=seed is not None))
    finally:
        stream.close()


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, packet, prior = sys.argv[1:]
    main(Path(output), float(stop), Path(packet), None if prior == "-" else Path(prior))
