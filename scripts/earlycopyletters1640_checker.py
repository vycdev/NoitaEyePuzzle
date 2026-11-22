"""Independent card walk, exhaustive small practice puzzles and output grading."""

from itertools import permutations, product
from random import Random

from cl1466_engine import LayoutCase
from earlycopyletters1640_rules import CopyRules, at
from earlycopyletters1640_worker import key_stream
from fm1577_common import draw_row, encrypt
from fm1577_toys import key_signature


def walks(packet, q, rows, plaintext=None):
    """Push cards by their destinations. Decode by site, or encode supplied text."""
    n, readers = packet["n"], packet["sites"]
    assert len(readers) == len(rows) == packet["a"] == len(set(readers))
    assert sorted(q) == list(range(n))
    assert all(q[j] == glyph for j, glyph in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    pushes = []
    for row in rows:
        assert sorted(row) == list(range(n))
        assert sum(j != item for j, item in enumerate(row)) <= 4
        pushes.append(dict(((old+1) % n, new) for new, old in enumerate(row)))
    read_at = {site: letter for letter, site in enumerate(readers)}
    result = []
    for line in packet["ciphertext"] if plaintext is None else plaintext:
        positions = {glyph: site for site, glyph in enumerate(q)}
        body = []
        for symbol in line:
            if plaintext is None:
                letter = read_at.get(positions[symbol])
                if letter is None:
                    return None
                body.append(letter)
            else:
                letter = symbol
                body.append(next(g for g in positions if positions[g] == readers[letter]))
            positions = {g: pushes[letter][site] for g, site in positions.items()}
        result.append(body)
    return result


def crib_matches(packet, text):
    return all(known is None or known == x
               for row, crib in zip(text, packet["crib"], strict=True)
               for x, known in zip(row, crib, strict=True))


def copy_matches(spans, text):
    return all(text[i][s:s+length] == text[j][t:t+length] for _, i, s, j, t, length in spans)


def witness_check(packet, spans, key):
    text, q, rows = (key[field] for field in ("plaintext", "q", "T"))
    cipher = packet["ciphertext"]
    assert tuple(map(len, text)) == tuple(map(len, cipher))
    assert crib_matches(packet, text) and copy_matches(spans, text)
    assert walks(packet, q, rows, plaintext=text) == cipher
    assert walks(packet, q, rows) == text
    return len(cipher)


def tiny_fixture(n):
    rng = Random(164000+n)
    readers = [n*x//3 for x in range(3)]
    q = rng.sample(range(n), n)
    for trial in range(1, 501):
        rows = [draw_row(rng, n, "W4") for _ in readers]
        word = rng.choices(range(3), k=3)
        leading = [rng.choices(range(3), k=2+m) for m in range(3)]
        terminal = tuple((m, len(prefix)+len(word)) for m, prefix in enumerate(leading))
        geometry = [
            ("copy:01", 0, 2, 1, 3, 3),
            ("copy:12", 1, 3, 2, 4, 3),
            ("copy:spare", 3, 2, 4, 2, 3),
        ]
        for base, alt in permutations(range(3), 2):
            texts = {
                name: [prefix + word + [tail, (i+base) % 3]
                       for i, (prefix, tail) in enumerate(zip(leading, tails, strict=True))]
                for name, tails in (("match", (base, base, base)),
                                    ("image", (base, base, alt)),
                                    ("preimage", (alt, base, base)))
            }
            for text in texts.values():
                text.extend([texts["match"][0][:], texts["match"][0][:]])
            targets = {}
            for name, text in texts.items():
                cipher = encrypt(text, q, rows, readers)
                rules = CopyRules(cipher, geometry)
                found = {p["direction"]: (rule, p) for rule, p in rules.projected.items()
                         if (rule.left, rule.right) == (terminal[0], terminal[2])}
                if name not in found:
                    break
                targets[name] = found[name]
            if len(targets) == 3:
                break
        else:
            continue
        # A falsely asserted source cell can produce a wrong terminal
        # conclusion. Select the first such physical one-letter edit.
        for index in range(2, 5):
            for edit in range(3):
                original = texts["match"]
                if original[0][index] == edit:
                    continue
                changed = [list(line) for line in original]
                changed[0][index] = edit
                altered = CopyRules(encrypt(changed, q, rows, readers), geometry)
                false_proofs = [rule for rule in altered.projected
                                if not rule.holds(at(changed)) and rule.guards == {"copy:01", "copy:12"}
                                and (rule.left, rule.right) == (terminal[0], terminal[2])]
                if false_proofs:
                    assert any(rule.guards == {"copy:spare"} for rule in altered.projected)
                    texts["edited"] = changed
                    return readers, q, rows, geometry, texts, targets, trial, index
    raise AssertionError(f"No tiny fixture on {n} cards")


def physical_oracle(packet, spans):
    n = packet["n"]
    pins = dict(packet["moves"])
    banks = [([tuple(pins[x])] if x in pins else
              [row for row in permutations(range(n)) if sum(j != v for j, v in enumerate(row)) <= 4])
             for x in range(packet["a"])]
    tested, expected = 0, set()
    for q in permutations(range(n)):
        if any(q[j] != x for j, x in packet["names"]):
            continue
        for rows in product(*banks):
            tested += 1
            reset, moves = list(q), list(map(list, rows))
            text = walks(packet, reset, moves)
            if text is not None and crib_matches(packet, text) and copy_matches(spans, text):
                expected.add(key_signature(dict(q=reset, T=moves, plaintext=text)))
    return expected, tested


def precheck():
    rows, covered = [], set()
    for n in (5, 6, 7):
        readers, q, moves, spans, texts, targets, trial, edited_clock = tiny_fixture(n)
        original_rules = CopyRules(encrypt(texts["match"], q, moves, readers), spans)
        for label, source in texts.items():
            packet = dict(n=n, a=3, sites=readers, names=[[j, q[j]] for j in range(n-2)],
                          moves=[[x, moves[x]] for x in (0, 2)], lm="-", source_model="-",
                          ciphertext=encrypt(source, q, moves, readers),
                          crib=[[line[0]] + [None]*(len(line)-1) for line in source])
            case = LayoutCase(**(packet | {"names": dict(packet["names"]), "moves": dict(packet["moves"])}))
            rules = CopyRules(case.ciphertext, spans)
            known = dict(q=q, T=moves, plaintext=source)
            settings = ("all", "retracted") if label == "edited" else ("all",)
            for setting in settings:
                active = [span for span in spans if setting == "all" or span[0] != "copy:01"]
                enabled = {span[0] for span in active}
                expected, tried = physical_oracle(packet, active)
                known_legal = label != "edited" or setting == "retracted"
                assert (key_signature(known) in expected) == known_legal
                proved = [rule for rule in rules.projected if rule.guards <= enabled]
                if known_legal:
                    assert witness_check(packet, active, known) == 5
                    assert all(rule.holds(at(source)) for rule in proved)
                if label == "edited":
                    rebuilt = CopyRules(case.ciphertext, active)
                    false = [rule for rule in rules.projected if not rule.holds(at(source))]
                    assert false and all("copy:01" in rule.guards for rule in false)
                    if setting == "retracted":
                        assert all(rule.guards <= enabled for rule in rebuilt.projected)
                        assert all(rule.holds(at(source)) for rule in rebuilt.projected)
                        assert any(rule.guards == {"copy:spare"} for rule in proved)
                        assert any(rule.guards == {"copy:spare"} for rule in original_rules.projected)
                        assert all((rule.left, rule.right, rule.equal) not in
                                   {(r.left, r.right, r.equal) for r in rebuilt.projected} for rule in false)
                arms = {}
                for arm in ("lazy", "early"):
                    arms[arm] = {}
                    for projection in ("key", "text"):
                        counters = {}
                        seen = [key_signature(key) for key in key_stream(
                            packet, case, rules, arm, counters, projection=projection, enabled=enabled)]
                        target = expected if projection == "key" else {row[2] for row in expected}
                        data = seen if projection == "key" else [row[2] for row in seen]
                        assert len(data) == len(set(data)) and set(data) == target, (n, label, arm, projection)
                        assert all(row in expected for row in seen)
                        arms[arm][projection] = counters
                proof = None
                if label in targets:
                    chosen, proof = targets[label]
                    assert chosen.guards == {"copy:01", "copy:12"}
                    assert all(len(path) == 2 for path in proof["paths"])
                    covered.add(label)
                rows.append(dict(n=n, label=label, setting=setting, fixture_attempt=trial,
                                 edit_clock=edited_clock if label == "edited" else None,
                                 independent_keys_tested=tried, legal_keys=len(expected),
                                 legal_texts=len({row[2] for row in expected}), arms=arms,
                                 terminal_proof=proof, planted_key_restored=known_legal))
    assert covered == {"match", "image", "preimage"}
    assert any(row["arms"]["lazy"]["key"]["terminal_rejections"] for row in rows)
    return rows
