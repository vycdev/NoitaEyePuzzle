"""Verify and retain only SATPORT29 certificates and compact receipts."""
from pathlib import Path
import shutil

from ds1484_packets import replay
from sc1409_replay_io import pin, read, text_hash, verify
from sp1534_formula import CERTS, GIB, OUT, WORK
from sp1534_run import case_for, certificate_rows
from sp1534_watch import checkpoint

SEALS = ("REPRODUCTION_SEAL", "PILOT_SEAL", "PILOT_FALLBACK_SEAL", "STAGE2_SEAL")


def close():
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] == "PASS":
        assert (OUT / "STAGE2.json").is_file(), "The main panel is still open"
    kept = {}
    for name in SEALS:
        seal = OUT / f"{name}.json"
        if not seal.exists():
            continue
        for run, info in read(seal)["runs"].items():
            path = CERTS / f"{run}.jsonl"
            timing = info["timing"]
            assert timing["reaped"]
            if info["certificate_file"] is None:
                # Only the complete records that passed the time and RSS rules
                # belong in the retained pool.
                if path.exists():
                    for row in certificate_rows(path):
                        assert row["seconds"] > timing["budget_seconds"] or row["peak_rss_bytes"] >= 4 * GIB
                    path.unlink()
                continue
            assert verify(info["certificate_file"])["path"] == str(path)
            packet = case_for(info["label"]).packet()
            hashes = set()
            messages = 0
            with path.open() as source:
                complete_end = 0
                while line := source.readline():
                    if not line.endswith("\n"):
                        break
                    complete_end += len(line.encode())
            with path.open("r+b") as source:
                source.truncate(complete_end)
            valid = []
            for row in certificate_rows(path):
                if row["seconds"] > timing["budget_seconds"] or row["peak_rss_bytes"] >= 4 * GIB:
                    continue
                key = row["witness"]
                assert len(replay(packet, key)) == 1027
                digest = text_hash(key["plaintext"])
                assert row["text_sha256"] == digest and digest not in hashes
                hashes.add(digest)
                messages += 9
                valid.append(row)
            assert len(valid) == info["certificates"]
            assert info["C1_pick_sha256"] is None or info["C1_pick_sha256"] in hashes
            if len(valid) != sum(1 for _ in certificate_rows(path)):
                import json

                with path.open("w") as destination:
                    for row in valid:
                        destination.write(json.dumps(row, separators=(",", ":")) + "\n")
            kept[run] = dict(certificate_file=pin(path), distinct=len(hashes), messages_replayed=messages)
    assert set(CERTS.iterdir()) == {Path(row["certificate_file"]["path"]) for row in kept.values()}
    removed = {}
    for path in sorted(WORK.iterdir()):
        if path == CERTS or path.name == ".gitignore":
            continue
        if path.is_dir():
            removed[path.name] = sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
            shutil.rmtree(path)
        else:
            removed[path.name] = path.stat().st_size
            path.unlink()
    checkpoint("RETAINED", status="CLEAN", kept=kept,
               bytes_kept=sum(row["certificate_file"]["bytes"] for row in kept.values()),
               certificates=sum(row["distinct"] for row in kept.values()),
               messages_replayed=sum(row["messages_replayed"] for row in kept.values()),
               bytes_removed=sum(removed.values()), removed=removed,
               purpose="Preserve replayable synthetic witnesses and the compact tracked grades. "
                       "Stage 0 records hashes of the removed formulas and variable maps.")


if __name__ == "__main__":
    close()
