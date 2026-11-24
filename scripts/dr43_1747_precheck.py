"""Verify named upstream pins, the worker guard and one fresh physical key."""
from random import Random

from fm1577_common import LENGTHS, decrypt, encrypt, legal
import dr43_1747_runtime as rt

SEED = 1747004300


def fresh():
    rng = Random(SEED)
    n, a = 43, 27
    sites = [n*x//a for x in range(a)]
    q = rng.sample(range(n), n)
    rows = [list(range(n))]
    for x in range(1, a):
        while True:
            row = list(range(n))
            width = rng.choice((0, 3, 4))
            selected = rng.sample(range(n), width)
            sources = selected[1:] + selected[:1] if width == 3 else (
                [selected[i ^ 1] for i in range(width)])
            for dst, src in zip(selected, sources, strict=True):
                row[dst] = src
            if legal(row, x, sites, "L1249", n):
                rows.append(row)
                break
    text = [[rng.randrange(a) for _ in range(length)] for length in LENGTHS]
    cipher = encrypt(text, q, rows, sites)
    assert decrypt(cipher, q, rows, sites) == text
    cuts = [600*length//1027 for length in LENGTHS]
    for i in range(600-sum(cuts)):
        cuts[i] += 1
    pk = dict(n=n, a=a, sites=sites, names=[], moves=[[0, rows[0]]],
              ciphertext=cipher, crib=[m[:cut] + [None]*(len(m)-cut)
                                      for m, cut in zip(text, cuts, strict=True)])
    return pk, dict(q=q, T=rows, plaintext=text)


def check():
    rt.setup()
    end = rt.m43.begin(0, 900)
    rt.ladder.match_commit("8ff914420", rt.M43)
    rule = rt.read(rt.M43)
    for spec in (*rule["code"], *rule["dependencies"], *rule["worker_assets"],
                 *(rule[k] for k in ("historical_pipeline", "stage1", "stage1_depth"))):
        rt.verify(spec)
    for spec in rule["code"]:
        rt.ladder.match_commit("8ff914420", rt.ROOT / spec["path"])
    joint_rules = ["PILOT_RULE.json", "STAGE0.json", "ENUMERATION.json", "FEASIBILITY.json",
                   "STAGE1_SEAL.json", "STAGE1.json", "CLOSEOUT.json"]
    joint = rt.read(rt.JOINT / joint_rules[0])
    for name in joint_rules:
        rt.ladder.match_commit("5e79c43e7", rt.JOINT / name)
    for spec in joint["code"]:
        rt.ladder.match_commit("5e79c43e7", rt.at(spec))
    selected = ("m43-opened-en0-600", "m43-opened-en0-600-initial", "opened-en0-600",
                "sealed-en0-720", "opened-fi0-600", "m43-opened-en0-600-shuffle")
    inputs = {tag: {key: rt.verify(joint["cases"][tag][key])
                    for key in ("packet", "root", "proposal", "archive")} for tag in selected}
    historical_controls = {spec["path"]: rt.verify(spec) for spec in joint["historical_control"]}
    rt.m43.compile_guard(end)
    admitted = rt.launch("limits", (), "guard-check", 15, end)
    rt.m43.check(admitted)
    refused = rt.launch("guard-probe", (), "guard-over-limit", 15, end)
    assert refused["returncode"] == 86 and refused["watchdog"] == "memory", refused
    pk, key = fresh()
    rt.write(rt.WORK / "packets/stage0-known.json", pk)
    rt.write(rt.WORK / "evaluator/stage0-known.json", key)
    assert rt.awake() < end
    rt.m43.checkpoint("STAGE0", status="PASS", free_bytes=rt.free_disk(),
                      m43_revision="8ff914420", m43=rt.pin(rt.M43),
                      joint_revision="5e79c43e7", joint_receipts=joint_rules,
                      joint_code=joint["code"], inputs=inputs, historical_controls=historical_controls,
                      guard=rt.pin(rt.GUARD), admitted=admitted, refused=refused,
                      fresh=dict(seed=SEED, cards=43, messages=9, characters=1027,
                                 supplied=600, exact_round_trip=True),
                      novelty=dict(ledger="notes/IDEAS.md", map="data/research-map.json",
                                   closest=[1294, 1333, 1424, 1425, 1572, 1744],
                                   twist="Join forward and reverse glyph-position sets through shared "
                                         "row sets and one shared reset bijection, including hidden "
                                         "reader evidence. Compare identical prefix-only sets."))


if __name__ == "__main__":
    try:
        check()
    except Exception as exc:
        rt.m43.checkpoint("STAGE0", status="STOPPED", reason=f"{type(exc).__name__}: {exc}")
        raise
