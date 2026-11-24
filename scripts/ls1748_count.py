"""Count complete DEFERROW key projections and distinct plaintexts."""
from collections import Counter
import ctypes
from functools import cache
from itertools import permutations
from math import log2
from pathlib import Path
from random import Random
import subprocess
from time import process_time

import ls1748_data as ls

NATIVE = ls.ASSETS / "count.dylib"
CPU_CAP, AWAKE_CAP, TEXT_CAP = 45, 54, 50_000


def replace(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after)


def compile_counter():
    """Keep the archived propagation and add exact deduplication at checked leaves."""
    original = ls.ROOT / "scripts/dr43_1747_rows.cpp"
    source = original.read_text()
    source = replace(source, "uint64_t keys = 0;", """uint64_t keys = 0;
    std::set<std::string> texts;
    std::ostream* text_output = nullptr;
    uint64_t text_cap = 0;""")
    source = replace(source, "int offset = 0;", "int offset = 0;\n        std::string text;")
    source = replace(source, """                if (x == packet.a || (letter >= 0 && letter != x)) return false;
                if (next < 0) continue;""", """                if (x == packet.a || (letter >= 0 && letter != x)) return false;
                if (text_output) text.push_back(char(x));
                if (next < 0) continue;""")
    source = replace(source, """        if (enumerate) {
            for (size_t i = 0; i < exact.size(); ++i)""", """        if (text_output) {
            if (texts.insert(text).second) text_output->write(text.data(), text.size());
            if (!*text_output) throw std::runtime_error("Cannot save counted plaintext");
            if (texts.size() >= text_cap) throw Limit{};
        }
        if (enumerate) {
            for (size_t i = 0; i < exact.size(); ++i)""")
    source = replace(source, 'extern "C" int dr43_run(const char* source, const char* result, double cpu, double awake) {',
                     'extern "C" int ls1748_count(const char* source, const char* result, '
                     'const char* texts, double cpu, double awake, uint64_t text_cap) {')
    source = replace(source, "Engine full(packet,budget,false);", """Engine full(packet,budget,false);
        std::ofstream text_stream(texts, std::ios::binary);
        full.text_output = &text_stream;
        full.text_cap = text_cap;""")
    source = replace(source, "<< full.sweeps << ' ' << full.keys << '\\n';",
                     "<< full.sweeps << ' ' << full.keys << ' ' << full.texts.size() << '\\n';")
    path = ls.TMP / "ls1748_count.cpp"
    path.write_text(source)
    obj = path.with_suffix(".o")
    subprocess.run(["clang++", "-std=c++17", "-O3", "-c", path, "-o", obj],
                   check=True, timeout=60)
    subprocess.run(["clang++", "-dynamiclib", obj, "-o", NATIVE], check=True, timeout=45)
    return dict(source=ls.pin(original), generated=ls.pin(path), library=ls.pin(NATIVE))


@cache
def score_model(a):
    from math import floor

    book = ls.book("en")
    train = ls.encode(book[:len(book)//6], a)
    valid = ls.encode(book[len(book)//6:len(book)//4], a)
    triples = Counter(zip(train, train[1:], train[2:]))
    pairs = Counter(zip(train[:-1], train[1:-1]))
    logs = tuple(log2((triples[i,j,k]+0.5)/(pairs[i,j]+a*0.5))
                 for i in range(a) for j in range(a) for k in range(a))
    means = [score(valid[i:i+1027], a, logs) for i in range(0, len(valid)-1027, 1027)]
    threshold = sorted(means)[floor(.05*(len(means)-1))] - .25
    return logs, threshold, len(means)


def score(values, a, logs):
    return sum(logs[(i*a+j)*a+k] for i, j, k in zip(values, values[1:], values[2:]))/(len(values)-2)


def count(packet, directory, cpu=CPU_CAP, awake=AWAKE_CAP, text_cap=TEXT_CAP):
    from dr43_1747_filter import save_model

    directory.mkdir(exist_ok=True)
    n, a = packet["n"], packet["a"]
    model, output, texts = (directory / name for name in ("input", "native", "text.bin"))
    # Complete open-row enumeration. The supplied hint is a legal, seed-only ordering,
    # independent of the planted key, plaintext and whether this is a shuffle.
    from lf1458_family import make_context

    hint, _ = make_context(packet["sites"])["keygen"](ls.seed_for(f"count-hint/{n}"), n, a)
    opened = sorted(set(range(1, a)) - dict(packet["moves"]).keys())
    for x, row in packet["moves"]:
        hint["T"][x] = row
    save_model(model, packet, hint, opened, 1)
    entry = ctypes.CDLL(str(NATIVE)).ls1748_count
    entry.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
                      ctypes.c_double, ctypes.c_double, ctypes.c_uint64)
    entry.restype = ctypes.c_int
    started = process_time()
    status = entry(bytes(model), bytes(output), bytes(texts), cpu, awake, text_cap)
    seconds = process_time()-started
    if status == 2:
        return dict(status="CATALOGUE_CAP", native_cpu_s=seconds)
    if status != 0:
        raise RuntimeError((directory / "native.error").read_text())
    lines = output.read_text().splitlines()
    rows = list(map(int, lines[0].split()[1:]))
    filtered = [int(line.split()[1]) for line in lines[2:2+len(rows)]]
    _, verdict, nodes, rejects, sweeps, keys, distinct = lines[2+len(rows)].split()
    length = sum(map(len, packet["ciphertext"]))
    assert texts.stat().st_size == length * int(distinct)
    logs, threshold, _ = score_model(a)
    lookup = read_counted_texts(texts, length)
    readable = sum(score(text, a, logs) >= threshold for text in lookup)
    return dict(status=verdict, native_cpu_s=seconds, nodes=int(nodes), rejects=int(rejects),
                sweeps=int(sweeps), keys=int(keys), distinct_plaintexts=int(distinct),
                readable_plaintexts=readable, initial_rows=rows, root_rows=filtered,
                text_limit=text_cap, text_commitment=ls.pin(texts))


def read_counted_texts(path, length):
    with path.open("rb") as stream:
        while row := stream.read(length):
            assert len(row) == length
            yield row


def controls():
    """Compare key counts and actual plaintext sets against literal small-key replay."""
    from itertools import product
    from fm1577_common import decrypt, encrypt, legal

    rng = Random(17480043)
    reports = []
    # Three open-reset examples with two variable rows and only two free names.
    # The alphabet and the read geometry are identical to this step's 7-card count.
    n, a = 7, ls.alphabet(7)
    sites = ls.readers(n)
    banks = [[list(row) for row in permutations(range(n)) if legal(row, x, sites, "L1249", n)]
             for x in range(a)]
    for i in range(5):
        q = rng.sample(range(n), n)
        rows = [rng.choice(bank) for bank in banks]
        text = [[rng.randrange(a) for _ in range(k)] for k in (5, 6, 7)]
        cipher = encrypt(text, q, rows, sites)
        if i == 4:
            cipher[0][0] = q[-1]
        free_rows = (2, 4)
        fixed = [[x, row] for x, row in enumerate(rows) if x not in free_rows]
        free_slots = tuple(sorted(rng.sample(range(n), 2)))
        names = [[x, g] for x, g in enumerate(q) if x not in free_slots]
        crib = [body[:i] + [None]*(len(body)-i) for body in text]
        packet = dict(n=n, a=a, sites=sites, names=names, moves=fixed, crib=crib,
                      ciphertext=cipher)
        found, expected, tried = 0, set(), 0
        for deck in (q, swap(q, *free_slots)):
            for left, right in product(*(banks[x] for x in free_rows)):
                moves = rows[:]
                moves[2], moves[4] = left, right
                tried += 1
                decoded = decrypt(cipher, deck, moves, sites)
                if decoded is None or any(x is not None and x != y
                                          for ks, ys in zip(crib, decoded, strict=True)
                                          for x, y in zip(ks, ys, strict=True)):
                    continue
                found += 1
                expected.add(bytes(x for body in decoded for x in body))
        target = ls.TMP / f"count-two-hole-control-{i}"
        result = count(packet, target, cpu=5, awake=8)
        assert result["status"] in ("COMPLETE", "EMPTY") and result["keys"] == found
        assert set(read_counted_texts(target / "text.bin", 18)) == expected
        reports.append(dict(keys=found, distinct_texts=len(expected), tuples=tried))
    return reports


def swap(q, i, j):
    result = q[:]
    result[i], result[j] = result[j], result[i]
    return result


def run(end):
    reports = {}
    for n in (7, 9, 11):
        source = f"two-hole-count-{n}-en"
        full, key, draw = ls.plant(n, "en", source, ls.seed_for(source))
        entry = dict(draw=draw, cards=n, alphabet=ls.alphabet(n), runs={})
        reports[str(n)] = entry
        planted = bytes(x for body in key["plaintext"] for x in body)
        logs, threshold, _ = score_model(ls.alphabet(n))
        entry.update(planted_bits_per_token=score(planted, ls.alphabet(n), logs),
                     readability_floor=threshold)
        for rung in ls.COUNT_RUNGS:
            packet = ls.masked(full, rung)
            null, shuffle = ls.matched(packet, ls.seed_for(f"{source}/{rung}/shuffle"))
            for arm, data in (("plant", packet), ("shuffle", null)):
                if ls.awake() + AWAKE_CAP + 5 >= end:
                    ls.record("STAGE1", status="TIME_LIMIT", counts=reports)
                    return reports
                tag = f"{source}-{rung}-{arm}"
                target = ls.TMP / tag
                result = count(data, target)
                if "distinct_plaintexts" in result and arm == "plant":
                    found = planted in read_counted_texts(target / "text.bin", ls.TOTAL)
                    result["planted_text_enumerated"] = found
                    if result["status"] in ("COMPLETE", "EMPTY"):
                        assert found, result
                result["packet_sha256"] = packet_hash(data)
                result["shuffle_changed"] = sum(row["changed"] for row in shuffle) if arm == "shuffle" else None
                entry["runs"][f"{rung}-{arm}"] = result
                print(tag, result["status"], result.get("keys"), result.get("distinct_plaintexts"),
                      round(result["native_cpu_s"], 2), flush=True)
                ls.record("STAGE1_PROGRESS", status="RUNNING", counts=reports)
    ls.record("STAGE1", status="COMPLETE_WITH_REPORTED_CAPS", counts=reports)
    return reports


def packet_hash(packet):
    import hashlib
    import json

    return hashlib.sha256(json.dumps(packet, sort_keys=True).encode()).hexdigest()
