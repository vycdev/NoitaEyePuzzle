"""Run the pinned 29-card synthetic puzzle roots under the step 1543 clock."""
from pathlib import Path
import subprocess

from sc1409_replay_io import pin, read, verify
from rd1543_watch import OUT, PYTHON, ROOT, WORK, awake, checkpoint, start_clock, supervise


SOURCE = ROOT / "generated/sd1540"
SOLVER = SOURCE / "solver"
PRIOR = ROOT / "results/seedvary29_1541_20261121"
BG = ROOT / "results/budget29_1535_20261120"
VARIANTS = tuple(15431 + 104729 * index for index in range(6))
EN400, EN391, P1, P3, P4, SHUFFLE = "400-en1", "1528-en1", "360-p1", "360-p3", "360-p4", "360-shuffle"
LIMIT = 14400
CLOSEOUT_RESERVE = 300


def begin(stage):
    deadline = start_clock() + (3000 if stage == "STAGE0" else LIMIT - CLOSEOUT_RESERVE)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=deadline,
               seconds_available=round(deadline - awake(), 3))
    if awake() >= deadline:
        raise TimeoutError(f"{stage}: awake budget exhausted")
    return deadline


def worker(name, cap, action, *args):
    output = WORK / "outputs" / f"{name}.json"

    def argv(begun):
        command = [PYTHON, "-B", ROOT / "scripts/rd1543_worker.py", action]
        if action == "search":
            mode, variant, spec, calls = args
            return [*command, mode, variant, spec["packet"]["path"], spec["root"]["path"],
                    output, begun + cap - .8, begun, calls]
        if action == "check":
            mode, variant, spec, *wrong = args
            return [*command, mode, variant, *(spec[field]["path"] for field in ("packet", "root", "answer")),
                    output, *wrong]
        return [*command, *args, output]

    return name, cap, argv, SOLVER


def plan_reached_remote():
    path = OUT / "PLAN.md"
    relative = path.relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                     cwd=ROOT, text=True, timeout=30).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"],
                   cwd=ROOT, timeout=30, check=True)
    for pinned in (relative, *(OUT.relative_to(ROOT) / f"{name}.json"
                               for name in ("SOURCE", "INPUTS", "DIVERSIFIER", "STAGE0")),
                   *(Path(f"scripts/rd1543_{name}.py")
                     for name in ("watch", "support", "diversifier", "worker", "campaign"))):
        content = subprocess.check_output(["git", "show", f"{commit}:{pinned}"], cwd=ROOT, timeout=30)
        assert content == (ROOT / pinned).read_bytes(), pinned
    return dict(commit=commit, **pin(path))


def load_sources():
    sources = read(SOURCE / "manifest.json")
    pins = read(OUT / "INPUTS.json")
    verify(pins["manifest"])
    for label, spec in pins["cases"].items():
        assert all(spec[field] == sources[label][field] for field in ("packet", "root", "known"))
    return sources
