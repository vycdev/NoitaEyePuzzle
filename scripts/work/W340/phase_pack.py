"""Store large phase proofs losslessly while keeping W340 bulk storage bounded."""

import argparse
import gzip
import hashlib
import json
import struct
from pathlib import Path

import trial

MAGIC = b"W340-PHASE-PACK-1\n"
CERTIFICATE = struct.Struct("<IBBIB")
CENSUS = struct.Struct("<IIIII")
BUDGET = 1024 ** 3
PACKED = trial.RESULTS / "bulk_pack.json"


def original_lines(path):
    with gzip.open(path, "rb") as file:
        assert file.read(len(MAGIC)) == MAGIC
        while True:
            marker = file.read(1)
            if marker == b"D":
                values = CENSUS.unpack(file.read(CENSUS.size))
                yield b"D " + b" ".join(str(x).encode("ascii") for x in values) + b"\n"
                assert file.read(1) == b""
                break
            assert marker == b"C"
            values = CERTIFICATE.unpack(file.read(CERTIFICATE.size))
            terms = file.read(2 * values[-1])
            assert len(terms) == 2 * values[-1]
            yield b"C " + b" ".join(str(x).encode("ascii") for x in (*values, *terms)) + b"\n"


def check_lines(lines, identity, output=None):
    digest, size = hashlib.sha256(), 0
    for line in lines:
        digest.update(line)
        size += len(line)
        if output is not None:
            output.write(line)
    assert size == identity["bytes"] and digest.hexdigest() == identity["sha256"]


def pack_file(original, archive):
    source = trial.ROOT / archive["path"]
    assert trial.pin(source) == archive
    packed = Path(str(source).removesuffix(".gz") + ".packed.gz")
    pending = packed.with_suffix(".gz.part")
    with gzip.open(source, "rb") as data, pending.open("wb") as target:
        with gzip.GzipFile(filename="", mode="wb", fileobj=target, compresslevel=1, mtime=0) as encoded:
            encoded.write(MAGIC)
            for line in data:
                marker, *fields = line.split()
                if marker == b"C":
                    values = list(map(int, fields[:5]))
                    assert len(fields) == 5 + 2 * values[-1]
                    encoded.write(marker + CERTIFICATE.pack(*values) + bytes(map(int, fields[5:])))
                else:
                    assert marker == b"D"
                    encoded.write(marker + CENSUS.pack(*map(int, fields)))
    check_lines(original_lines(pending), original)
    pending.replace(packed)
    info = trial.pin(packed)
    return {"original": original, "gzip": archive, "packed": info}


def archives():
    def rows(name, key):
        return json.loads((trial.RESULTS / f"{name}.json").read_text(encoding="utf-8"))[key]

    answer = [(row["original"], row["archive"]) for row in rows("phase_proof_storage", "stored")]
    for name in ("robust_independent", "robust_influential"):
        answer.extend((row["proof_file"], row["compressed_proof"]) for row in rows(name, "cases")
                      if "compressed_proof" in row)
    for name in ("phase_resume", "phase_resume_influential"):
        answer.extend((row["reverse"]["proof_file"], row["reverse"]["compressed_proof"])
                      for row in rows(name, "cases") if "compressed_proof" in row["reverse"])
    return sorted(answer, key=lambda pair: -pair[1]["bytes"])


def bulk_size():
    return sum(file.stat().st_size for file in trial.BULK.rglob("*") if file.is_file())


def pack():
    before = bulk_size()
    items = json.loads(PACKED.read_text(encoding="utf-8"))["items"] if PACKED.is_file() else []
    completed = {item["gzip"]["path"]: item for item in items}
    current = before
    for original, archive in archives():
        if current <= BUDGET:
            break
        path = trial.ROOT / archive["path"]
        if not path.is_file():
            continue
        row = completed.get(archive["path"])
        if row is None:
            row = pack_file(original, archive)
            items.append(row)
            current += row["packed"]["bytes"]
        else:
            assert trial.pin(trial.ROOT / row["packed"]["path"]) == row["packed"]
        current -= archive["bytes"]
        trial.save(PACKED, {"bytes_before": before, "bytes_after": current, "items": items, "utc": trial.utc()})
        path.unlink()
        print(f"{row['original']['path']} packed to {row['packed']['bytes']:,} bytes", flush=True)
    after = bulk_size()
    assert current == after
    trial.save(PACKED, {"bytes_before": before, "bytes_after": after, "items": items, "utc": trial.utc()})


def restore(name):
    data = json.loads(PACKED.read_text(encoding="utf-8"))
    row, = [item for item in data["items"] if item["original"]["path"] == name]
    path = trial.ROOT / name
    if path.is_file():
        assert trial.pin(path) == row["original"]
        return
    source = trial.ROOT / row["packed"]["path"]
    pending = path.with_suffix(".proofs.part")
    with pending.open("wb") as out:
        check_lines(original_lines(source), row["original"], out)
    pending.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("restore", nargs="?", help="Exact repository-relative text-proof path to restore")
    options = parser.parse_args()
    if options.restore:
        restore(options.restore)
    else:
        pack()
