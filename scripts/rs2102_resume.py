"""Resume step 2102 with verified books from a public Project Gutenberg mirror."""

import subprocess
from unittest.mock import patch

import rs2102_pilot as pilot
from rs2102_prefix import BOOK_IDS, development
from rs2102_run import OUT, PROGRAM, WORK, awake, begin, check, mark, native, read, runtime, stage_end

original_books = pilot.books


def mirror_url(book_id):
    digits = "/".join(str(book_id)[:-1])
    return f"https://mirrors.xmission.com/gutenberg/{digits}/{book_id}/{book_id}-0.txt"


def recovered_books(end):
    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    for book_id in BOOK_IDS.values():
        check(end)
        path = directory / f"pg{book_id}.txt"
        provenance = path.with_suffix(".url")
        if path.exists():
            continue
        url = mirror_url(book_id)
        temporary = path.with_suffix(".part")
        subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                        "--retry", "2", "--max-time", "15", "--output", str(temporary), url],
                       check=True, timeout=min(55, end - awake()))
        temporary.replace(path)
        provenance.write_text(url + "\n")
    inputs = original_books(end)
    for item in inputs.values():
        provenance = directory / f"pg{item['id']}.url"
        if provenance.exists():
            item["url"] = provenance.read_text().strip()
    mark("BOOKS", status="PINNED", inputs=inputs, recovery="Project Gutenberg endpoint returned HTTP 503. "
         "Used the same preregistered book IDs from the public XMission mirror before drawing any pilot.")
    return inputs


def active_stage(stage):
    return stage_end(1) if stage == 1 else begin(stage)


def dev_once(end):
    existing = read(OUT / "STAGE1.json")
    if existing:
        assert existing["status"] == "COMPLETE"
    else:
        development(end)
    smoke_admission(end)


def smoke_admission(end):
    """Check both admission wire formats on a known-key sheet with zero proposals."""
    lines = (WORK / "intake/audit.in").read_text().splitlines()
    space = int(lines[11].split()[-1])
    _, advance, seed, cap, _ = lines[0].split()
    public = [f"7 {advance} {seed} {cap} 0", *lines[1:11], "0", str(space)]
    runs = {}
    for arm in ("A", "B"):
        if arm == "A":
            admission = "-1"
        else:
            sites = ranked[-16:]
            admission = " ".join(map(str, [len(sites), *sites]))
        wire = "\n".join([*public, admission]) + "\n"
        job = native("arm-" + arm, PROGRAM, wire, "smoke", end)
        assert job.receipt["exit"] == 0
        _, _, rounds, _, ranked, partners = pilot.raced_output(job.output, space)
        assert list(rounds[0]) == (ranked if arm == "A" else sites)
        tmstats = next(line.split() for line in job.output.read_text().splitlines()
                       if line.startswith("tmstats "))
        assert int(tmstats[2]) == 0
        runs[arm] = dict(run=job.receipt, admitted=len(rounds[0]), compatible=len(partners),
                         proposals=0)
    mark("ADMISSION_SMOKE", status="PASS", runs=runs)


if __name__ == "__main__":
    runtime.interruptible()
    with patch.multiple(pilot, begin=active_stage, books=recovered_books, development=dev_once):
        pilot.main("run")
