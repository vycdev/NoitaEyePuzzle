"""After sealing, compare the W4 seed to its actual space move as well as the donor."""

from random import Random
from statistics import median

from wm2068_build import OUT, ROOT, WORK, check, checkpoint, environment, read, verify
from wm2068_run import MIN_WIDTH, MAX_WIDTH
from wm2068_sheets import DEV_ROOT, random_move, seed

from dr2012_model import SPACE
from el1774_model import paired_moves
from fm1577_common import encrypt
from md2062_model import distance, support
from wc2048_sheets import seed as window_seed


def audit():
    check()
    checkpoint("CONTROL_AUDIT_START", status="RUNNING")
    index = read(OUT / "STAGE0.json")["dev_inputs"]["W4"]
    seal = read(OUT / "STAGE1_SEAL.json")["sealed"]["W4"]
    answer = read(ROOT / verify(index["answer"])["path"])
    packet = read(ROOT / verify(seal["input"])["path"])
    result = read(ROOT / verify(seal["output"])["path"])
    key = answer["key"]
    sites = key["sites"]
    _, _, rows, _, _ = paired_moves("W4", sites, sites, window_seed(DEV_ROOT, "W4"), check)
    assert encrypt(answer["plain"], key["physical"], rows, sites) == packet["glyphs"]
    reference = rows[SPACE]
    move = result["seeds"][0]["move"]
    size = len(support(move))
    assert MIN_WIDTH <= size <= MAX_WIDTH and len(support(reference)) == 4
    rng = Random(seed(DEV_ROOT, "actual-W4-space-move-null"))
    distances = [distance(random_move(rng, size, sites[SPACE]), reference) for _ in range(199)]
    actual = distance(move, reference)
    return checkpoint("CONTROL_AUDIT", status="PASS" if actual >= median(distances) else "FAIL",
                      rule="Observed distance at least the median among 199 legal same-size random rows.",
                      seed_width=size, true_w4_space_width=4, observed=actual,
                      random_median=median(distances), empirical_lower_rank=
                      (1 + sum(v <= actual for v in distances)) / 200)


if __name__ == "__main__":
    environment(WORK / "tmp")
    audit()
