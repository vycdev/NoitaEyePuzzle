"""Record the exact source and settings before any new Eye score."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import numpy as np

from xe1872_runtime import OUT, checkpoint, read, write
from xe1872_scoring import COUNT, FORK, FORK_OLD, GAP, GLYPHS, RESIDUE, RETURN, VALUE, WINDOW, residue

ROOT = Path.cwd()
SCORES = {
    "forkdrift": dict(steps=[1848, 1850], replay="fork",
                      settings="K=24, branch_permute_cells, same 9,999 shared relabeling draws, upper tail <= .01."),
    "valuedeck": dict(steps=[1852], replay="value",
                      settings="K=32, 720 orders x 82 advances, frozen 360 maxima, cutoff 86 and inclusive upper tail <= .01. Primary maximum only."),
    "residue": dict(steps=[1769], replay="residue", window=WINDOW,
                    settings="T=24. All four archived null upper tails must be <= .05/6. 499 references in each cell."),
    "return": dict(steps=[1800], replay="return", member="front",
                   settings="Use the 1800 front signature. Flag each language if both of its inclusive two-sided B4 tails are <= .05, the event used for practice hits. Also report the original gated Eye range comparison using the 400 presealed same-seed practice profiles and the same four archived control banks."),
    "countfield": dict(steps=[1856], replay="count",
                        settings="All 170 rules. Both inclusive pooled tails <= .05, on the frozen 99,999 paired index permutations and 240-book maximum histogram."),
}
INPUTS = (
    "results/commtrim_1761_20261125/PROTOCOL.json",
    "results/glyph_orders_998_20261104/GEO_ORDERS998.json",
    f"results/{FORK}/PROTOCOL.json", f"results/{FORK}/STAGE0.json",
    f"results/{FORK_OLD}/STAGE0.json", f"results/{FORK_OLD}/DEVELOPMENT.json",
    f"results/{VALUE}/STAGE0.json", f"results/{VALUE}/PROTOCOL.json", f"results/{VALUE}/REFERENCE.json",
    f"results/{RESIDUE}/PROTOCOL.json", f"results/{RESIDUE}/SCORES.json",
    f"results/{RETURN}/STATISTIC.json", f"results/{RETURN}/SOURCES.json",
    f"results/{GAP}/B4_CONTROLS.json",
    f"results/{COUNT}/PROTOCOL.json", f"results/{COUNT}/STAGE0.json",
    f"results/{COUNT}/MENU.json", f"results/{COUNT}/STAGE1.json",
)


def pin(path):
    data = Path(path).read_bytes()
    return dict(path=str(path), sha256=sha256(data).hexdigest(), bytes=len(data))


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], timeout=45).strip()


if __name__ == "__main__":
    qualification = read(OUT.relative_to("results") / "xe1872_qualification.json")
    paths = set(INPUTS)
    for file in OUT.glob("xe1872_*.json"):
        paths.add(str(file))
    paths.update(str(path) for path in Path("scripts").glob("xe1872_*.py"))
    for module in tuple(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            source = Path(filename).resolve()
            if source.is_relative_to(ROOT / "scripts"):
                paths.add(str(source.relative_to(ROOT)))
    scores = {}
    for name, spec in SCORES.items():
        replay = read(OUT.relative_to("results") / f"xe1872_replay_{spec['replay']}.json")
        assert replay["status"] == "EXACT" and len(replay["rows"]) == 2 * len(spec["steps"])
        for step in spec["steps"]:
            assert any(arm["qualifies"] for arm in qualification["candidates"][str(step)]["arms"])
        scores[name] = spec
    eye_blob = git("rev-parse", f"HEAD:{GLYPHS}").decode()
    eye = read(f"{RESIDUE}/PROTOCOL.json")["eye"]
    assert eye_blob == "f3f0b29eea5d4b306ac47277de5cbb07b4607813"
    assert eye["sha256"] == residue.EYE_SHA
    write("freeze", dict(
        scores=scores, hashes=[pin(path) for path in sorted(paths)],
        odds_formula=qualification["odds_formula"], eye_input=dict(
            path=GLYPHS, git_blob=eye_blob, sha256=eye["sha256"],
            framing="Original engine order, first glyph as header, nine bodies of 1,027 glyphs in total.",
            other_edition="1856 previously cross-checked equivalent CSV framing. Use the committed JSON only here."),
        permissions="One score per distinct frozen score ID. A single retry is available only after a crash before any output. No key fitting or decoding.",
        python=sys.version, numpy=np.__version__, worker_threads=1,
        awake_cap_seconds=7200, total_cpu_cap_seconds=5000,
        prior_input_scope="Step 1871 pins and archived Eye scores, framing, copy masks and residue counts. No new Eye score in Stages 0 and 1.",
    ))
    checkpoint("stage1_complete", stage=1, qualifying_candidates=6, distinct_scores=len(scores),
               exact_practice_decks=12, eye_glyph_files_opened=0)
