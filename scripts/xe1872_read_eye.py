"""Read one verified frozen score on the public Noita Eye puzzle glyphs."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import subprocess
from time import process_time

from xe1872_runtime import OUT, check_time, write
from xe1872_scoring import SCORE_IDS, score_eye
from xe1872_freeze import git


def verify_freeze(revision):
    location = OUT / "xe1872_freeze.json"
    frozen_bytes = subprocess.check_output(["git", "show", f"{revision}:{location}"], timeout=30)
    assert frozen_bytes == location.read_bytes()
    frozen = json.loads(frozen_bytes)
    for pin in frozen["hashes"]:
        data = Path(pin["path"]).read_bytes()
        assert len(data) == pin["bytes"] and hashlib.sha256(data).hexdigest() == pin["sha256"], pin["path"]
    assert set(frozen["scores"]) == set(SCORE_IDS)
    assert git("rev-parse", f"{revision}:{frozen['eye_input']['path']}").decode() == frozen["eye_input"]["git_blob"]
    return frozen


def read_once(args):
    check_time()
    published = json.loads((OUT / "xe1872_stage2_start.json").read_text())
    assert args.revision == published["freeze_revision"]
    subprocess.run(["git", "merge-base", "--is-ancestor", args.revision, published["remote_revision"]],
                   check=True, timeout=15)
    freeze = verify_freeze(args.revision)
    markers = OUT / "generated"
    markers.mkdir(exist_ok=True)
    prior = markers / f"xe1872_{args.score}_started"
    result_path = OUT / f"xe1872_eye_{args.score}.json"
    assert not result_path.exists()
    marker = prior
    if args.retry_without_output:
        assert prior.exists()
        marker = prior.with_suffix(".retry")
    with marker.open("x") as stream:
        stream.write(args.revision + "\n")

    info = freeze["eye_input"]
    raw = subprocess.check_output(["git", "show", f"{args.revision}:{info['path']}"], timeout=30)
    assert hashlib.sha256(raw).hexdigest() == info["sha256"]
    messages = sorted(json.loads(raw)["messages"].values(), key=lambda row: row["engine_id"])
    assert len(messages) == 9
    bodies = [message["values"][1:] for message in messages]
    frames = [message["values"][0] for message in messages]
    assert sum(map(len, bodies)) == 1027
    row = score_eye(args.score, bodies, frames)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(f"eye_{args.score}", dict(status="EXPLORATORY", freeze=args.revision,
          score_id=args.score, steps=freeze["scores"][args.score]["steps"],
          attempt=2 if args.retry_without_output else 1, glyph_reads=1,
          result=row, readable_text=False, cpu_seconds=process_time() + children.ru_utime + children.ru_stime))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("score", choices=SCORE_IDS)
    parser.add_argument("revision")
    parser.add_argument("--retry-without-output", action="store_true")
    resource.setrlimit(resource.RLIMIT_CPU, (400, 410))
    read_once(parser.parse_args())
