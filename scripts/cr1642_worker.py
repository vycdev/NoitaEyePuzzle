"""Grade every distinct legal one-row reading with cached stock score inputs."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from time import process_time

from fm1577_common import LENGTHS, ROOT, awake, decrypt, read, replay, write
from lr1434_score import ALPHABET
from ore1638_checks import legal_witness
from ore1638_search import (CUTS, body_evidence, c1, choose, constraints, model_for,
                            native_records, native_sweep, pool_receipt, restrict, score, witness)

WORK = ROOT / "generated/cachedrowrepair1642"


class CachedScores:
    def __init__(self, model, fixed, weak):
        self.cut = next(i for i, x in enumerate(fixed[weak]) if x is None)
        length = len(fixed[weak])
        assert model.hidden[weak] == list(range(self.cut, length))
        assert fixed[weak][self.cut:] == [None] * (length - self.cut)
        self.prefix = bytes(fixed[weak][:self.cut])
        self.length = length
        self.before = b"".join(bytes(line) for line in fixed[:weak])
        self.after = b"".join(bytes(line) for line in fixed[weak+1:])
        self.count = sum(map(len, model.hidden))
        self.orders = {}
        for order in (4, 5):
            first, last = 0.0, []
            for b, (line, hidden) in enumerate(zip(fixed, model.hidden, strict=True)):
                if b == weak:
                    continue
                terms = model.terms(line, order)
                if b < weak:
                    for i in hidden:
                        first += terms[i]
                else:
                    last.extend(terms[i] for i in hidden)
            # Before scoring the first hidden letter, only its order-1
            # predecessors can affect the rolling code.
            code = 0
            for letter in self.prefix[-(order-1):]:
                code = code * ALPHABET + letter
            self.orders[order] = (first, code, ALPHABET**order, model.offsets[order][self.cut:length],
                                  memoryview(model.tables[order]), last)

    def mean(self, suffix, order):
        total, code, modulus, offsets, table, last = self.orders[order]
        for letter, offset in zip(suffix, offsets, strict=True):
            code = (code * ALPHABET + letter) % modulus
            total += table[offset + code]
        # Preserve the stock left-to-right additions after the changed body,
        # including the rounding at each individual term.
        for value in last:
            total += value
        return total / max(1, self.count)

    def entry(self, native):
        x, row, weak_text = native
        line = bytes(weak_text)
        assert len(line) == self.length and line.startswith(self.prefix)
        suffix = line[self.cut:]
        flat = self.before + line + self.after
        return dict(flat=flat, text_sha256=sha256(flat).hexdigest(),
                    old4=self.mean(suffix, 4), S=self.mean(suffix, 5),
                    changed_row=x if x >= 0 else None, native=(x, row, line))


def rank(entries):
    ordered = sorted(entries, key=lambda row: (-row["S"], row["flat"]))
    for position, row in enumerate(ordered, 1):
        row["rank"] = position
    return ordered


def final_selection(case, packet, key, fixed, weak, ordered):
    top = ordered[:20]
    for entry in top:
        x, row, line = entry["native"]
        cert = witness(key, fixed, weak, x, row, list(line))
        assert legal_witness(packet, cert) == 9
        entry["witness"] = cert
    return c1.choose_c1(c1.Pool(None, case, top, {}), top)


def worker(request, output, assets, deadline):
    cpu, start = process_time(), awake()
    data = read(request)
    packet, key = data["packet"], data["key"]
    language, weak, fixed = data["language"], data["weak"], data["fixed"]
    assert (packet["n"], packet["a"], packet["sites"]) == (29, 27, [29 * x // 27 for x in range(27)])
    assert not packet["names"] and not packet["moves"]
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert tuple(sum(x is not None for x in line) for line in packet["crib"]) == CUTS
    assert len(fixed) == 9 and fixed[weak] == packet["crib"][weak]
    hits, counts = output.with_suffix(".hits"), output.with_suffix(".counts")
    case, model = model_for(packet, language, assets)
    text = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
    if text is None:
        seed_evidence, baseline, baseline_rule = None, [], "abstain"
    else:
        seed = key | dict(plaintext=text)
        assert constraints(packet, text, weak) == fixed
        assert replay(packet, seed, "W4") == legal_witness(packet, seed) == 9
        seed_evidence = body_evidence(model, text, language)
        baseline = [score(model, seed)]
        _, baseline_rule = choose(case, baseline)

    before_sweep = awake()
    # This is the unchanged native exhaustive sweep. It checks every required
    # emission and unreadable position, and emits the first legal witness per
    # distinct text in encounter order.
    sweep = native_sweep(packet, key, fixed, weak, WORK / "sweep.dylib", hits, counts, deadline)
    after_sweep = awake()
    assert sweep["seed_legal"] == (text is not None)

    def result(status, rule, entries=(), picked=None):
        return dict(status=status, rule=rule, sweep=sweep,
                    seed_score=pool_receipt(baseline), seed_bodies=seed_evidence,
                    seed_rule=baseline_rule, pool=pool_receipt([
                        {k: v for k, v in entry.items() if k != "native"} for entry in entries
                    ]),
                    selected=picked["witness"] if picked else None,
                    selected_text_sha256=picked["text_sha256"] if picked else None,
                    sweep_awake_s=after_sweep-before_sweep, elapsed_at_sweep_s=after_sweep-start,
                    awake_seconds=awake()-start, worker_cpu_seconds=process_time()-cpu)

    write(output, result("TIME_CAP", "abstain"))
    if not sweep["complete"] or awake() >= deadline:
        return
    cached = CachedScores(model, fixed, weak)
    entries, seen = [], set()
    key_rows = Counter()
    for native in native_records(hits, packet["n"]):
        if awake() >= deadline:
            return
        entry = cached.entry(native)
        assert entry["flat"] not in seen
        seen.add(entry["flat"])
        key_rows[native[0]] += 1
        entries.append(entry)
    assert len(entries) == sweep["distinct_texts"]
    ordered = rank(entries)
    first, rule = final_selection(case, packet, key, fixed, weak, ordered)
    decision = result("COMPLETE", rule, ordered[:20], first)
    decision.update(distinct_text_first_rows=dict(sorted(key_rows.items())),
                    finalist_replays=min(20, len(ordered)), replay_scoring_awake_s=awake()-after_sweep)
    if awake() < deadline:
        write(output, decision)
    if awake() > deadline:
        write(output, result("TIME_CAP", "abstain"))


if __name__ == "__main__":
    request, output, assets = map(Path, sys.argv[1:4])
    deadline = float(sys.argv[4])
    restrict([request, output, output.with_suffix(".json.tmp"), output.with_suffix(".hits"),
              output.with_suffix(".counts"), WORK / "sweep.dylib", c1.GUARDS,
              *(assets / name for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin"))])
    worker(request, output, assets, deadline)
