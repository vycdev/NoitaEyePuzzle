"""Input-only site sweep around the unchanged br2061-v1 native reader."""

from dataclasses import dataclass
from pathlib import Path
import subprocess
import time
import os

from br2061_grade import literal
from dr2012_model import LENGTHS, N, make_key, replay
from sw2075_panel import seed
from sw2075_setup import PROGRAM, ROOT, awake, check, free_disk, pin, read, site_set, verify


@dataclass
class Trial:
    site: int
    cap: float
    arm: str
    deck: list


def wire(packet, label, trial, end, top):
    assert list(map(len, packet["glyphs"])) == LENGTHS
    assert sorted(trial.deck) == list(range(N)) and trial.site in site_set(packet["move"])
    parts = [[2, 1, seed(label, trial.site, trial.arm, "reader"), trial.cap, end],
             trial.deck, *([len(body), *body] for body in packet["glyphs"]),
             [trial.site, 0], packet["move"], [trial.arm, top]]
    return "\n".join(" ".join(map(str, part)) for part in parts) + "\n"


def verify_zero(packet, site, deck):
    value, bank, paths = literal(packet["glyphs"], deck, packet["move"], site)
    assert value == 0 and all(p in bank for path in paths for p in path)
    unnamed = [[bank.index(p) for p in path] for path in paths]
    assert replay(make_key(deck, 1, bank, packet["move"]), unnamed, packet["glyphs"]) == LENGTHS


def search(packet, cap, slice_s, top_k):
    """Yield independent native trials and rank using only their public outputs."""
    sites = site_set(packet["move"])
    assert set(packet) <= {"glyphs", "move", "deck", "site"}
    reserve = 5.0
    jobs, spent, result = [], 0.0, None
    if "site" in packet:
        trial = Trial(packet["site"], cap - reserve, "K", packet["deck"])
        job, deck = yield trial
        jobs.append(job)
        if job["score"] == 0:
            verify_zero(packet, trial.site, deck)
        return bundle(jobs, [], job, sites)
    assert slice_s * len(sites) + reserve < cap
    reached = {}
    for site in sites:
        job, deck = yield Trial(site, slice_s, "A", packet["deck"])
        jobs.append(job)
        reached[site] = job, deck
        spent += job["cpu_s"]
        if job["score"] == 0:
            verify_zero(packet, site, deck)
    ranked = sorted(sites, key=lambda s: (reached[s][0]["score"], s))
    for position, site in enumerate(ranked[:top_k]):
        job, deck = reached[site]
        if result is None or job["score"] < result["score"]:
            result = job
        if job["score"] == 0:
            break
        allowance = (cap - spent - reserve) / (top_k - position)
        assert allowance > 0
        job, updated = yield Trial(site, allowance, "K", deck)
        jobs.append(job)
        spent += job["cpu_s"]
        if job["score"] < result["score"]:
            result = job
        if job["score"] == 0:
            verify_zero(packet, site, updated)
            break
    return bundle(jobs, ranked, result, sites)


def bundle(jobs, rank, selected, sites):
    return dict(rank=rank, selected=selected, jobs=jobs, legal_count=len(sites),
                zero_sites=sorted({r["site"] for r in jobs if r["score"] == 0}),
                cpu_s=round(sum(r["cpu_s"] for r in jobs), 6))


def recognize(output):
    first, final, deck, *_ = output.read_text().splitlines()
    assert first.startswith("basin ") and final.startswith("final ") and deck.startswith("deck ")
    _, score, depth, capped = final.split()
    score, depth, capped = map(int, (score, depth, capped))
    deck = list(map(int, deck.split()[1:]))
    assert sorted(deck) == list(range(N)) and score >= 0
    return dict(score=score, depth=depth, capped=bool(capped)), deck


def launch(folder, label, packet, trial, knobs, end):
    check(end)
    stem = f"{trial.arm}-{trial.site:02}"
    input_file, output, log = (folder / f"{stem}.{ext}" for ext in ("in", "out", "log"))
    input_file.write_text(wire(packet, label, trial, end, knobs["native_top"]))
    with input_file.open("rb") as stdin, output.open("wb") as stdout, log.open("wb") as stderr:
        process = subprocess.Popen([str(PROGRAM), *(str(ROOT / r["path"]) for r in knobs["tables"])],
                                   stdin=stdin, stdout=stdout, stderr=stderr, cwd=folder)
    return process, trial, input_file, output, log


def reap(active):
    process, trial, input_file, output, log = active
    pid, status, usage = os.wait4(process.pid, os.WNOHANG)
    if not pid:
        return None
    process.returncode = os.waitstatus_to_exitcode(status)
    if process.returncode:
        raise RuntimeError(f"Native trial failed for {input_file}: {log.read_text()}")
    info, deck = recognize(output)
    cpu_s = usage.ru_utime + usage.ru_stime
    return dict(**info, returncode=0, cpu_s=round(cpu_s, 6), cap=trial.cap,
                arm=trial.arm, site=trial.site, input=pin(input_file), output=pin(output), log=pin(log)), deck


def solve(packet_specs, knobs, end, save):
    """Run two native workers in parallel and keep one sequential trial stream per sheet."""
    pending = iter(packet_specs.items())
    running = {}
    try:
        while True:
            while len(running) < 2 and (entry := next(pending, None)) is not None:
                check(end)
                free_disk()
                label, spec = entry
                path = ROOT / verify(spec["packet"])["path"]
                packet = read(path)
                steps = search(packet, spec["cap"], spec["slice"], knobs["top_k"])
                active = launch(path.parent, label, packet, next(steps), knobs, end)
                running[label] = steps, path, packet, active
            if not running:
                return
            check(end)
            for label, (steps, path, packet, active) in tuple(running.items()):
                outcome = reap(active)
                if outcome is None:
                    continue
                del running[label]
                try:
                    following = steps.send(outcome)
                except StopIteration as stop:
                    result = stop.value
                    assert result["cpu_s"] <= packet_specs[label]["cap"]
                    save(label, path.parent, result)
                else:
                    active = launch(path.parent, label, packet, following, knobs, end)
                    running[label] = steps, path, packet, active
            time.sleep(0.12)
    finally:
        for _, _, _, (process, *_files) in running.values():
            if process.returncode is None:
                process.kill()
                process.wait()
