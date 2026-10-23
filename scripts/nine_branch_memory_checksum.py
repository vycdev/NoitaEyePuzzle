"""One declared rolling-sum mask construction and a separate checksum wrapper.

No key fit, Eye decryption, private fixture, game process or external service.
Controls precede the equality-profile and endpoint phases. Results refuse overwrite.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/nine_branch_memory_checksum_20261023"
GEN = OUT / "generated"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3",
         "east4", "west4", "east5"]
PROFILE = ROOT / "results/divergence_text_hunt_20261023/PROFILES.json"
LEXICON = ROOT / "results/altar_latin_and_magick_20261023/generated/english.txt"
DATA = ROOT / "data/derived/messages.json"
CAP = datetime(2026, 10, 23, 20, 14, 24, tzinfo=timezone.utc)
# A public, deliberately ordinary vocabulary; not selected from Eye outputs.
WORDS = """
A I AN AS AT BE BY DO GO HE IF IN IS IT ME MY NO OF ON OR SO TO UP US WE
ACT ADD AGE AGO AIR ALL AND ANT ANY APE ARE ARM ART ASH ASK ATE AWE BAD BAG
BAR BAT BAY BED BEE BEG BET BIG BIN BIT BOW BOX BOY BUD BUG BUS BUT BUY CAB
CAN CAP CAR CAT COW CRY CUP CUT DAD DAY DEN DID DIE DIG DIM DIP DOG DOT DRY
DUE DUG DYE EAR EAT EEL EGG ELF ELM END ERA EVE EWE EYE FAR FAT FEE FED FEW
FIG FIN FIR FIT FIX FLY FOG FOR FOX FUN FUR GAP GAS GATE GEM GET GOD GOT GUM
GUN GUY HAD HAM HAS HAT HAY HEN HER HID HIM HIP HIS HIT HOG HOT HOW HUG HUT
ICE INK INN ION ITS IVY JAR JAW JET JOB JOY JUG KEY KID KIT LAD LAG LAP LAW
LAY LED LEG LET LID LIE LIP LIT LOG LOT LOW MAD MAN MAP MAT MAY MEN MET MIX
MOB MUD MUG NAG NAP NET NEW NOD NOR NOT NOW NUN NUT OAK OAR OAT ODD OFF OLD
ONE OPT ORB ORE OUR OUT OWL OWN PAD PAN PAR PAT PAW PAY PEA PEG PEN PET PIE
PIG PIN PIT POD POP POT PRY PUB PUP PUT RAG RAM RAN RAP RAT RAW RAY RED RIB
RID RIG RIM RIP ROB ROD ROT ROW RUB RUG RUN RYE SAD SAG SAP SAT SAW SAY SEA
SEE SET SEW SHE SHY SIN SIP SIR SIT SIX SKI SKY SLY SOB SON SOW SPA SPY SUB
SUE SUM SUN SUP TAB TAG TAN TAP TAR TAX TEA TEN THE THY TIE TIN TIP TOE TON
TOO TOP TOW TOY TRY TUB TUG TWO USE VAN VAT VET VIA VIE VOW WAR WAS WAX WAY
WEB WED WET WHO WHY WIG WIN WIT WOE WON WOW YES YET YOU ZAP ZIP ZOO
ABLE ALSO AREA AWAY BACK BALL BAND BANK BARE BARK BARN BASE BATH BEAM BEAR
BEAT BEEN BELL BELT BEND BEST BIRD BITE BLOW BLUE BOAT BODY BOLD BONE BOOK
BOTH BOWL BURN BUSH BUSY CAGE CAKE CALL CALM CAME CAMP CARE CASE CASH CAVE
CELL CHEF CITY CLAY CLUB COAL COAT COLD COME COOK COOL COPY CORE COST COVE
DARK DATA DAWN DAYS DEAD DEAR DEEP DEER DESK DICE DIRT DISH DOES DONE DOOR
DOWN DRAW DREAM DROP DRUM DUST EACH EAST EASY EDGE ELSE EVEN EVER FACE FACT
FADE FAIL FAIR FALL FARM FAST FATE FEAR FEED FEEL FEET FELL FELT FILE FILL
FIND FINE FIRE FIRM FISH FIVE FLAT FLOW FOOD FOOT FORM FOUR FREE FROG FROM
FULL GAME GAVE GAZE GIFT GIRL GIVE GLAD GLOW GOAL GOLD GONE GOOD GRAY GREW
GROW HAIR HALF HALL HAND HANG HARD HARM HATE HAVE HEAD HEAL HEAR HEAT HELD
HELP HERE HIDE HIGH HILL HOLD HOLE HOME HOPE HORN HOUR HUGE HUNT HURT IDEA
INTO IRON ISLE ITEM JOIN JUMP JUST KEEP KEPT KIND KING KITE KNEE KNEW KNOW
LAKE LAMB LAND LANE LAST LATE LEAD LEAF LEFT LEND LESS LIFE LIFT LIKE LINE
LION LIST LIVE LOAD LOCK LONE LONG LOOK LORD LOSE LOST LOVE LUCK MADE MAIN
MAKE MANY MARK MASK MEAN MEET MILD MILE MILK MILL MIND MINE MOON MORE MOST
MOVE MUCH MUST NAME NEAR NEAT NECK NEED NEST NEWS NEXT NICE NINE NODE NONE
NOON NOTE ONCE ONLY OPEN OVER PACE PACK PAGE PAID PAIN PAIR PALE PARK PART
PASS PAST PATH PEAK PEER PICK PINE PINK PIPE PLAN PLAY POEM POET POOL POOR
PORT POST PURE PUSH QUIT RACE RAIN RANK RARE READ REAL REST RICE RICH RIDE
RING RISE ROAD ROCK ROLL ROOF ROOM ROOT ROPE ROSE RULE RUSH SAFE SAID SAIL
SALT SAME SAND SANE SAVE SEAL SEAT SEED SEEK SEEM SEEN SELF SELL SEND SENT
SHED SHIP SHOE SHOP SHOW SHUT SICK SIDE SIGN SILK SING SINK SITE SIZE SKIN
SLOW SNOW SOFT SOIL SOLD SOME SONG SOON SOUL SPIN STAR STAY STEM STEP STOP
SUCH SURE SWIM TAIL TAKE TALE TALK TALL TAME TASK TEAM TELL TEND TENT TERM
TEST TEXT THAN THAT THEM THEN THEY THIN THIS THUS TIDE TILL TIME TINY TOLD
TONE TOOK TOOL TORN TOWN TRAP TREE TRIM TRIP TRUE TURN TWIN TYPE UNIT UNTO
UPON USED USER VAIN VARY VAST VEIL VERY VIEW VINE VOTE WAGE WAIT WAKE WALK
WALL WANT WARM WARN WASH WAVE WEAK WEAR WEEK WELL WENT WERE WEST WHAT WHEN
WHOM WIDE WIFE WILD WILL WIND WINE WING WIRE WISE WISH WITH WOLF WOOD WORD
WORE WORK WORM WORN WRAP YARD YEAR YOUR ZERO
ABOUT ABOVE AFTER AGAIN ALONE ALONG AMONG ANOTHER AROUND BEFORE BELOW BLACK
BRING BROKE BROWN BUILD CARRY CHILD CLEAR CLOSE CLOUD COULD COUNT CROSS DEATH
EARTH EIGHT EMPTY EVERY FIELD FIRST FLOOR FOUND FRONT FRUIT GLASS GREEN GROUP
GROWN GUARD HANDS HAPPY HEART HEAVY HORSE HOUSE HUMAN INNER KNIFE KNOWN LARGE
LATER LAUGH LEARN LEAST LEAVE LIGHT LITTLE LIVES LOCAL LOWER MAGIC MAJOR MAYBE
METAL MIGHT MONEY MONTH MORNING MOTHER MOUTH MUSIC NEVER NIGHT NORTH OCEAN
OFTEN ORDER OTHER OUTER PAPER PEOPLE PLACE PLAIN PLANT POINT POWER PRESS PRICE
QUICK QUIET QUITE RAISE REACH READY RIGHT RIVER ROUND SEVEN SHALL SHAPE SHARE
SHORT SHOULD SHOWN SILENT SINCE SLEEP SMALL SOLID SOUND SOUTH SPACE SPEAK SPELL
STAND START STILL STONE STOOD STORY TABLE TAKEN THEIR THERE THESE THING THINK
THIRD THOSE THREE THROUGH TIMES TODAY TOGETHER TOTAL TOUCH TOWER TRACE TRAIN
TRUTH TWICE UNDER UNTIL UPPER VALUE VISIT VOICE WATCH WATER WHERE WHICH WHILE
WHITE WHOLE WHOSE WOMAN WOMEN WORLD WOULD WRITE WRONG YOUNG
""".split()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("x", encoding="utf8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=True)
        f.write("\n")


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf8"))


def check_cap():
    if datetime.now(timezone.utc) >= CAP:
        raise RuntimeError("Research cap reached; document and stop")


def solver_api():
    sys.path.insert(0, str(GEN / "deps"))
    from ortools.sat.python import cp_model
    return cp_model


def encode(text, key=None):
    p = [ALPHABET.index(c) for c in text]
    return [(sum(p[max(0, t - 3):t + 1]) + (key[t] if key else 0)) % 83
            for t in range(len(p))]


def decode(code, key=None):
    p = []
    for t, c in enumerate(code):
        v = (c - (key[t] if key else 0) - sum(p[-3:])) % 83
        if not 0 <= v < 27:
            raise ValueError("Not an available plaintext symbol")
        p.append(v)
    return "".join(ALPHABET[v] for v in p)


def pair_masks(code):
    names = list(code)
    return {(a, b): [int(x == y) for x, y in zip(code[a], code[b])]
            for a, b in itertools.combinations(names, 2)}


def mask_key(masks):
    return tuple(tuple(masks[pair]) for pair in sorted(masks))


def trie_word_dfa(words):
    """Minimize the acyclic letter trie by identical suffix languages.

    A terminal state's SPACE transition returns to the root. The root is never
    accepting, so there are no empty words, doubled spaces or terminal padding.
    """
    tree = [{}, False]
    for word in sorted(set(words)):
        node = tree
        for letter in word:
            node = node[0].setdefault(ALPHABET.index(letter), [{}, False])
        node[1] = True
    cache = {}
    rows = []
    terminals = []

    def visit(node):
        edges = tuple((letter, visit(child)) for letter, child in sorted(node[0].items()))
        signature = (node[1], edges)
        if signature not in cache:
            idx = len(cache)
            cache[signature] = idx
            if node[1]:
                terminals.append(idx)
            rows.extend((idx, letter, child) for letter, child in edges)
        return cache[signature]

    root = visit(tree)
    rows.extend((state, 26, root) for state in terminals)
    return root, terminals, rows


def make_model(lengths, masks, alphabet_size=27, words=None, two_edits=False):
    cp = solver_api()
    model = cp.CpModel()
    p, q = {}, {}
    for name, length in lengths.items():
        p[name] = [model.new_int_var(0, alphabet_size - 1, f"p_{name}_{t}")
                   for t in range(length)]
        q[name] = [model.new_int_var(0, 82, f"q_{name}_{t}") for t in range(length)]
        for t in range(length):
            total = model.new_int_var(0, 4 * (alphabet_size - 1), f"sum_{name}_{t}")
            model.add(total == sum(p[name][max(0, t - 3):t + 1]))
            model.add_modulo_equality(q[name][t], total, 83)
    for (a, b), mask in masks.items():
        assert len(mask) == min(lengths[a], lengths[b])
        for t, equal in enumerate(mask):
            if equal:
                model.add(q[a][t] == q[b][t])
            else:
                model.add(q[a][t] != q[b][t])
    if two_edits:
        for t in range(49):
            if t in (24, 32):
                model.add(p["east1"][t] != p["west1"][t])
            else:
                model.add(p["east1"][t] == p["west1"][t])
    dfa_info = None
    if words is not None:
        start, finals, transitions = trie_word_dfa(words)
        for name in lengths:
            model.add_automaton(p[name], start, finals, transitions)
        dfa_info = {"words": len(set(words)), "states": max(t[0] for t in transitions) + 1,
                    "transitions": len(transitions)}
    assert not model.validate(), model.validate()
    return model, p, q, dfa_info


def solve_model(lengths, masks, seconds, alphabet_size=27, words=None, two_edits=False):
    cp = solver_api()
    started = time.perf_counter()
    model, p, q, dfa = make_model(lengths, masks, alphabet_size, words, two_edits)
    solver = cp.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 8 if words is not None else 1
    solver.parameters.random_seed = 20261023
    status = solver.solve(model)
    answer = {"status": solver.status_name(status), "wall_seconds": time.perf_counter() - started,
              "solver_wall_seconds": solver.wall_time, "conflicts": solver.num_conflicts,
              "branches": solver.num_branches, "dfa": dfa, "two_early_edits_required": two_edits,
              "workers": solver.parameters.num_search_workers}
    if status in (cp.OPTIMAL, cp.FEASIBLE):
        answer["texts"] = {name: "".join(ALPHABET[solver.value(v)] for v in p[name]) for name in lengths}
    return answer


def controls():
    cp = solver_api()
    import ortools
    # Tiny complete oracle: 3 binary plaintext streams, 3 positions, width four.
    seqs = list(itertools.product(range(2), repeat=3))
    actual = set()
    for streams in itertools.product(seqs, repeat=3):
        code = {str(i): [sum(p[:t + 1]) for t in range(3)] for i, p in enumerate(streams)}
        actual.add(mask_key(pair_masks(code)))
    partitions = [(1, 1, 1), (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)]
    tested = 0
    rejected = 0
    contradiction = None
    for columns in itertools.product(partitions, repeat=3):
        masks = {pair: [col[j] for col in columns]
                 for j, pair in enumerate(itertools.combinations(["0", "1", "2"], 2))}
        result = solve_model({str(i): 3 for i in range(3)}, masks, 3, alphabet_size=2)
        possible = mask_key(masks) in actual
        assert (result["status"] in ("OPTIMAL", "FEASIBLE")) == possible, (columns, result)
        assert result["status"] != "UNKNOWN"
        tested += 1
        if not possible:
            rejected += 1
            if contradiction is None:
                contradiction = {"columns": columns, "status": result["status"]}
    bad = {("0", "1"): [1], ("0", "2"): [0], ("1", "2"): [1]}
    invalid = solve_model({str(i): 1 for i in range(3)}, bad, 3)
    assert invalid["status"] == "INFEASIBLE"
    # Truth-known real words, one common nonzero stream, all nine branches.
    texts = dict(zip(NAMES, ["THE CAT SAT IN THE SUN", "THE BAT SAT IN THE SUN",
                            "THE CAT SAT ON THE MAT", "THIS IS A SMALL HOUSE",
                            "THIS IS THE OLD HOUSE", "THIS WAS A SMALL HOUSE",
                            "THIS IS THE OLD ROAD", "THIS IS THE OLD TREE",
                            "THIS IS THE OLD GATE"]))
    key = [(t * 7 + 3) % 83 for t in range(max(map(len, texts.values())))]
    codes = {name: encode(text, key) for name, text in texts.items()}
    assert all(decode(codes[name], key) == text for name, text in texts.items())
    positive = solve_model({name: len(t) for name, t in texts.items()}, pair_masks(codes), 15,
                           words=set(" ".join(texts.values()).split()))
    assert positive["status"] in ("OPTIMAL", "FEASIBLE"), positive
    recovered = {name: encode(t) for name, t in positive["texts"].items()}
    assert pair_masks(recovered) == pair_masks(codes)
    # A checksum-neutral overlap: two opposite changes cancel in the windows.
    a = "AAAAAAAAAAAA"
    b = "ABBAAAAAAAAA"
    c = "ABAAAAAAAAAA"
    # Current-letter inverse and cancellation are checked without the solver.
    x = [13] * 12
    y = x.copy()
    y[2] += 1
    y[3] -= 1
    enc = lambda v: [sum(v[max(0, t - 3):t + 1]) % 83 for t in range(len(v))]
    changed = [i for i, (u, v) in enumerate(zip(enc(x), enc(y))) if u != v]
    assert changed == [2, 6], changed
    save("MEMORY_CONTROLS.json", {"status": "PASS", "ortools_version": ortools.__version__,
         "truth_known_nine_word_streams": texts, "positive_status": positive["status"],
         "complete_binary_oracle": {"plaintext_triples": len(seqs) ** 3,
              "transitive_mask_sequences": tested, "realizable": tested - rejected,
              "rejected": rejected, "one_planted_contradiction": contradiction},
         "nontransitive_mask_status": invalid["status"], "opposite_edit_outputs": changed,
         "scope": "Public synthetic capability and nonvacuity controls, no key recovery or gate credit."})
    print("PASS: memory controls", tested, "oracle decisions", flush=True)


def read_profiles():
    raw = PROFILE.read_bytes()
    profile = json.loads(raw)
    masks = {(p["a"], p["b"]): [int(c) for c in p["equality_mask_full"] if c in "01"]
             for p in profile["pairs"]}
    return profile["lengths"], masks, sha(raw)


def verify_memory(texts, masks, words=None, two_edits=False):
    # Separate streaming/deque implementation, not the solver's sum constraints.
    codes = {}
    for name, text in texts.items():
        last = deque([0, 0, 0], maxlen=4)
        codes[name] = []
        for char in text:
            last.append(ALPHABET.index(char))
            codes[name].append(sum(last) % 83)
        assert decode(codes[name]) == text
        if words is not None:
            assert text and text[0] != " " and text[-1] != " " and "  " not in text
            assert all(w in words for w in text.split(" "))
    replay = pair_masks(codes)
    assert replay == masks
    relationships = []
    for a, b in masks:
        edits = [t for t, (x, y) in enumerate(zip(texts[a], texts[b])) if x != y]
        first = next((t for t in range(min(len(texts[a]), len(texts[b])))
                      if texts[a][t] != texts[b][t]), min(len(texts[a]), len(texts[b])))
        relationships.append({"a": a, "b": b, "length_compared": len(masks[a, b]),
                              "plaintext_common_prefix": first, "edit_positions": edits,
                              "edits": len(edits)})
    if two_edits:
        assert [t for t in range(49) if texts["east1"][t] != texts["west1"][t]] == [24, 32]
    triangle_checks = 0
    for a, b, c in itertools.combinations(NAMES, 3):
        for t in range(min(map(len, [codes[a], codes[b], codes[c]]))):
            ab = (codes[a][t] - codes[b][t]) % 83
            bc = (codes[b][t] - codes[c][t]) % 83
            ac = (codes[a][t] - codes[c][t]) % 83
            assert (ab + bc) % 83 == ac
            triangle_checks += 1
    return {"status": "PASS", "pair_constraints": sum(map(len, masks.values())),
            "pairs": len(masks), "triangle_positions": triangle_checks,
            "relationships": relationships,
            "synthetic_output_adjacent_doubles": {n: sum(a == b for a, b in zip(v, v[1:])) for n, v in codes.items()},
            "synthetic_output_support": len(set(itertools.chain.from_iterable(codes.values())))}


def memory():
    check_cap()
    assert load("MEMORY_CONTROLS.json")["status"] == "PASS"
    lengths, masks, pin = read_profiles()
    attempts = []
    vocabularies = [("ordinary", set(WORDS), True, 600)]
    raw = LEXICON.read_bytes()
    cached = {w.upper() for w in raw.decode("utf8").splitlines()
              if w.isascii() and w.isalpha() and (2 <= len(w) <= 8 or w in ("a", "i"))}
    vocabularies.extend([("cached", cached, True, 600), ("cached", cached, False, 600),
                         ("ranks_only", None, False, 120)])
    for name, words, two_edits, seconds in vocabularies:
        check_cap()
        print("Memory stage", name, "two_edits", two_edits, "words", len(words) if words else None, flush=True)
        result = solve_model(lengths, masks, seconds, words=words, two_edits=two_edits)
        print("Memory result", result["status"], result["wall_seconds"], flush=True)
        if "texts" in result:
            replay = verify_memory(result["texts"], masks, words, two_edits)
            save("MEMORY_WITNESS.json", {"status": "SYNTHETIC_WORD_WITNESS" if words else "RANK_WITNESS_ONLY",
                  "profile_sha256": pin, "lexicon_sha256": sha(raw), "vocabulary": name,
                  "source_sha256": sha(Path(__file__).read_bytes()), "attempts": attempts,
                  "solver": result, "verification": replay,
                  "limits": "Constructed equality masks only, not Eye numeric ciphertext or recovered plaintext/key. Natural-language quality requires inspection."})
            if words:
                return
            break
        attempts.append({"vocabulary": name, **result})
    save("MEMORY_STATUS.json", {"attempts": attempts,
          "status": "NO_WORD_WITNESS_WITHIN_DECLARED_BUDGET",
          "limits": "Lexical failure is not a rank-family exclusion; UNKNOWN is not UNSAT."})


def trie(records):
    nodes = [{}]
    incoming = [None]
    multiplicities = Counter()
    for row in records:
        node = 0
        for value in row[1:]:
            if value not in nodes[node]:
                nodes[node][value] = len(nodes)
                nodes.append({})
                incoming.append(value)
            node = nodes[node][value]
            multiplicities[node] += 1
    total = sum(v for v in incoming[1:])
    excess = sum((multiplicities[n] - 1) * incoming[n] for n in range(1, len(nodes)))
    markers = sum(row[0] for row in records)
    assert total == sum(map(sum, records)) - markers - excess
    return {"edges": len(nodes) - 1, "sum": total, "residue": total % 101,
            "shared_excess": excess, "shared_excess_mod101": excess % 101,
            "marker_sum": markers, "marker_sum_mod101": markers % 101}


def completion(last, residue):
    for x in range(83):
        if x == last:
            continue
        y = (residue - x) % 101
        if y < 83 and y != x:
            return [x, y]
    raise AssertionError("Two-symbol completion theorem failed")


def wrap(record, target=0):
    assert len(record) >= 2 and all(0 <= c < 83 for c in record)
    assert all(a != b for a, b in zip(record, record[1:]))
    return record + completion(record[-1], (target - sum(record)) % 101)


def unwrap(record, target=0):
    if len(record) < 4 or any(not 0 <= c < 83 for c in record):
        raise ValueError("Invalid record")
    if any(a == b for a, b in zip(record, record[1:])):
        raise ValueError("Adjacent repeat")
    prefix = record[:-2]
    if wrap(prefix, target) != record:
        raise ValueError("Not the canonical checksum completion")
    return prefix


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def synthetic_carrier():
    lengths, masks, _ = read_profiles()
    # Recreate the known opening tree, not the later masks or real labels.
    prefixes = {(a, b): next((i for i, bit in enumerate(mask) if not bit), len(mask))
                for (a, b), mask in masks.items()}
    rng = random.Random(20261023)
    rows = {n: [] for n in NAMES}
    for t in range(max(lengths.values()) - 2):
        active = [n for n in NAMES if t < lengths[n] - 2]
        groups = []
        for n in active:
            group = next((g for g in groups if (prefixes.get((g[0], n), prefixes.get((n, g[0]), -1)) > t)), None)
            if group is None:
                groups.append([n])
            else:
                group.append(n)
        sibling_values = {}
        for g in groups:
            parent = tuple(rows[g[0]])
            forbidden = sibling_values.setdefault(parent, set())
            last = rows[g[0]][-1] if t else None
            allowed = [v for v in range(83) if v != last and v not in forbidden]
            value = rng.choice(allowed)
            forbidden.add(value)
            for n in g:
                rows[n].append(value)
    records = [[40 + i, *rows[n]] for i, n in enumerate(NAMES)]
    for (a, b), depth in prefixes.items():
        assert lcp(rows[a], rows[b]) == depth
    assert all(all(a != b for a, b in zip(r, r[1:])) for r in records)
    return records, prefixes


def wrapper_controls():
    check_cap()
    counts = []
    max_first = -1
    digest = hashlib.sha256()
    # Independent full ordered-pair enumeration, not completion()'s formula.
    for previous in range(83):
        pools = [[] for _ in range(101)]
        for x in range(83):
            for y in range(83):
                if x != previous and x != y:
                    pools[(x + y) % 101].append([x, y])
        for residue, pool in enumerate(pools):
            assert pool
            chosen = completion(previous, residue)
            assert chosen == min(pool)
            assert chosen[0] <= 20
            max_first = max(max_first, chosen[0])
            counts.append(len(pool))
            digest.update(bytes([previous, residue, *chosen]))
    rng = random.Random(10120261023)
    roundtrips = 0
    for _ in range(500):
        row = [rng.randrange(83)]
        for __ in range(rng.randrange(1, 140)):
            row.append(rng.choice([x for x in range(83) if x != row[-1]]))
        target = rng.randrange(101)
        assert unwrap(wrap(row, target), target) == row
        roundtrips += 1
    carriers, openings = synthetic_carrier()
    before = trie(carriers)
    wrapped = [wrap(row) for row in carriers]
    after = trie(wrapped)
    assert all(sum(r) % 101 == 0 for r in wrapped)
    assert after["residue"] == (-before["marker_sum"] - before["shared_excess"]) % 101
    assert after["shared_excess"] == before["shared_excess"]
    assert all(lcp(wrapped[NAMES.index(a)][1:], wrapped[NAMES.index(b)][1:]) == depth
               for (a, b), depth in openings.items())
    assert all(unwrap(row) == core for row, core in zip(wrapped, carriers))
    # Deliberately engineered compatible positive: adjust only CONTROL metadata,
    # not the tested wrapper or any real record, so M+D=0. No Eye inference.
    positive = [r.copy() for r in carriers]
    found = False
    for a in range(83):
        for b in range(83):
            if a == positive[-2][1] or b == positive[-1][1]:
                continue
            positive[-2][0], positive[-1][0] = a, b
            if (sum(r[0] for r in positive) + before["shared_excess"]) % 101 == 0:
                found = True
                break
        if found:
            break
    assert found
    positive_wrapped = [wrap(r) for r in positive]
    positive_stats = trie(positive_wrapped)
    assert positive_stats["residue"] == 0
    assert all(sum(r) % 101 == 0 for r in positive_wrapped)
    # An incompatible positive has zero individual checks but nonzero trie sum.
    incompatible = [r.copy() for r in positive]
    incompatible[-1][0] = (incompatible[-1][0] + 1) % 83
    if incompatible[-1][0] == incompatible[-1][1]:
        incompatible[-1][0] = (incompatible[-1][0] + 1) % 83
    negative_wrapped = [wrap(r) for r in incompatible]
    negative_stats = trie(negative_wrapped)
    assert negative_stats["residue"] != 0
    assert all(sum(r) % 101 == 0 for r in negative_wrapped)
    save("WRAPPER_CONTROLS.json", {"status": "PASS", "all_previous_residue_cases": len(counts),
          "minimum_legal_pairs": min(counts), "maximum_legal_pairs": max(counts),
          "maximum_canonical_first_label": max_first, "canonical_table_sha256": digest.hexdigest(),
          "random_roundtrips": roundtrips, "carrier_openings": {f"{a}/{b}": d for (a, b), d in openings.items()},
          "carrier_before": before, "carrier_after": after,
          "joint_compatible_positive": positive_stats, "joint_incompatible_control": negative_stats,
          "length_cost_per_record": 2, "length_cost_nine_records": 18,
          "synthetic_markers_engineered_only_for_control": [r[0] for r in positive]})
    print("PASS: wrapper controls", len(counts), "complete cases", flush=True)


def endings():
    check_cap()
    assert load("WRAPPER_CONTROLS.json")["status"] == "PASS"
    raw = DATA.read_bytes()
    packet = json.loads(raw)["messages"]
    records = [packet[n]["values"] for n in NAMES]
    rows = []
    for name, record in zip(NAMES, records):
        expected = wrap(record[:-2])
        rows.append({"name": name, "length_including_marker": len(record),
                     "fixed_last_core_label": record[-3], "actual_last_two": record[-2:],
                     "actual_last_five": record[-5:], "canonical_zero_target_last_two": expected[-2:],
                     "canonical_match": record[-2:] == expected[-2:],
                     "penultimate_at_most20": record[-2] <= 20,
                     "full_sum": sum(record), "full_residue": sum(record) % 101,
                     "core_sum_including_marker": sum(record[:-2]),
                     "required_completion_residue": -sum(record[:-2]) % 101})
    full = trie(records)
    cores = trie([r[:-2] for r in records])
    assert full["shared_excess"] == cores["shared_excess"]
    all_wrapped = [wrap(r[:-2]) for r in records]
    wrapped_stats = trie(all_wrapped)
    assert wrapped_stats["residue"] == (-full["marker_sum"] - full["shared_excess"]) % 101
    existing = json.loads((ROOT / "results/construction.json").read_bytes())["checksums"]
    assert full["edges"] == existing["marker_stripped_prefix_trie_edges"] == 918
    assert full["sum"] == existing["trie_label_sum"] == 37774
    assert all(sum(r) == existing["message_sums"][n] for n, r in zip(NAMES, records))
    # Selected three is explicitly a retrospective diagnostic, never an encoder rule.
    selected_three = [wrap(r[:-2]) if sum(r) % 101 == 0 else r for r in records]
    selected_stats = trie(selected_three)
    assert selected_stats["residue"] == full["residue"]
    save("REAL_ENDINGS.json", {"status": "DECLARED_WRAPPER_REJECTED",
          "input_sha256": sha(raw), "rows": rows, "full_trie": full, "core_trie": cores,
          "canonical_matches": sum(r["canonical_match"] for r in rows),
          "penultimate_bound_passes": sum(r["penultimate_at_most20"] for r in rows),
          "zero_sums": [r["name"] for r in rows if r["full_residue"] == 0],
          "sum_full_residues_mod101": sum(r["full_residue"] for r in rows) % 101,
          "predicted_trie_after_all_zero_completion": wrapped_stats,
          "selected_three_retrospective_diagnostic": selected_stats,
          "limits": "Fixed endpoints, no target/length/key fitting. Canonical completion and uniform-zero rule rejected; arbitrary other boundary encodings are not excluded. All nine were previously exposed."})
    print("Endings:", sum(r["canonical_match"] for r in rows), "canonical matches; trie all-zero target residue", wrapped_stats["residue"], flush=True)


def manifest():
    import subprocess
    # Explicit outputs only: no recursive results/raw/truth/scratch walk.
    names = ["PROTOCOL.json", "MEMORY_CONTROLS.json", "MEMORY_WITNESS.json",
             "MEMORY_STATUS.json", "WRAPPER_CONTROLS.json", "REAL_ENDINGS.json",
             "IMPLEMENTATION_CORRECTION.json", "DEPENDENCIES.json", "REPLAY.json"]
    inputs = [ROOT / "scripts/nine_branch_memory_checksum.py", PROFILE, LEXICON, DATA,
              ROOT / "results/construction.json", GEN / "control_source_v1.py",
              GEN / "executed_source_v2.py", GEN / "DEPENDENCY_FILES.jsonl"]
    files = []
    for p in [*inputs, *(OUT / n for n in names if (OUT / n).exists())]:
        raw = p.read_bytes()
        rel = p.relative_to(ROOT).as_posix()
        row = {"path": rel, "bytes": len(raw), "sha256": sha(raw)}
        probe = subprocess.run(["git", "cat-file", "-e", ":" + rel], cwd=ROOT,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if probe.returncode == 0:
            canonical = subprocess.check_output(["git", "show", ":" + rel], cwd=ROOT)
            assert canonical == raw or canonical == raw.replace(b"\r\n", b"\n"), rel
            row.update(git_blob_bytes=len(canonical), git_blob_sha256=sha(canonical),
                       working_vs_git="identical" if raw == canonical else "CRLF working copy, LF git blob")
        files.append(row)
    pins = " ".join(p["name"] + "==" + p["version"] for p in load("DEPENDENCIES.json")["packages"])
    safe_reproduction = ('python -c "import sys; sys.path.insert(0,\'scripts\'); '
          'import nine_branch_memory_checksum as n; sys.path.insert(0,str(n.GEN/\'deps\')); '
          'n.OUT=n.GEN/\'reproduction\'; n.GEN=n.OUT/\'generated\'; '
          'n.GEN.mkdir(parents=True,exist_ok=False); '
          '[getattr(n,p)() for p in [\'controls\',\'memory\',\'wrapper_controls\',\'endings\']]; '
          'w=n.load(\'MEMORY_WITNESS.json\'); _,m,_=n.read_profiles(); '
          'print(n.verify_memory(w[\'solver\'][\'texts\'],m,set(n.WORDS),True)[\'status\'])"')
    save("MANIFEST.json", {"files": files, "python": sys.version,
          "hash_convention": "bytes/sha256 describe exact acquired working-copy bytes. git_blob_bytes/git_blob_sha256 describe the canonical staged bytes when tracked; differences are verified to be CRLF-to-LF only. Historical inputs are not modified.",
          "original_phase_commands": ["python -m pip install --target results/nine_branch_memory_checksum_20261023/generated/deps ortools==9.14.6206 --disable-pip-version-check",
                       *[f"python scripts/nine_branch_memory_checksum.py {p}" for p in
                         ["controls", "memory", "wrapper_controls", "endings", "verify", "dependencies", "manifest"]]],
          "install_exact_dependency_versions": "python -m pip install --target results/nine_branch_memory_checksum_20261023/generated/deps " + pins + " --disable-pip-version-check",
          "safe_reproduction_command": safe_reproduction,
          "seeds": [20261023, 10120261023],
          "dependencies": "OR-Tools 9.14.6206, ignored generated/deps; see DEPENDENCIES.json for exact distribution file hashes.",
          "limits": "Original phase commands record this run and refuse existing outputs. The safe reproduction command instead writes a fresh ignored generated/reproduction directory, using the exact installed deps; it must not be invoked as new research without owner direction. Eight-worker feasibility search can find a different valid witness. The committed witness supports independent streaming verification without rerunning the search."})


def dependencies():
    """Hash only public installed files named by RECORDs in the exact deps root."""
    from importlib import metadata
    root = (GEN / "deps").resolve()
    packages = []
    bulk_path = GEN / "DEPENDENCY_FILES.jsonl"
    with bulk_path.open("x", encoding="utf8", newline="\n") as bulk:
        for dist in sorted(metadata.distributions(path=[str(root)]), key=lambda d: d.metadata["Name"]):
            digest = hashlib.sha256()
            count = size = 0
            absent = []
            outside = []
            for entry in sorted(dist.files or [], key=str):
                path = Path(dist.locate_file(entry)).resolve()
                if not path.is_relative_to(root):
                    outside.append(str(entry))
                    continue
                if not path.is_file():
                    absent.append(str(entry))
                    continue
                raw = path.read_bytes()
                row = {"distribution": dist.metadata["Name"], "path": path.relative_to(root).as_posix(),
                       "bytes": len(raw), "sha256": sha(raw)}
                line = json.dumps(row, separators=(",", ":")) + "\n"
                bulk.write(line)
                digest.update(line.encode())
                count += 1
                size += len(raw)
            packages.append({"name": dist.metadata["Name"], "version": dist.version,
                             "files": count, "bytes": size, "file_rows_sha256": digest.hexdigest(),
                             "absent_record_paths": absent, "outside_root_not_read": outside})
    save("DEPENDENCIES.json", {"packages": packages,
          "files": sum(p["files"] for p in packages), "bytes": sum(p["bytes"] for p in packages),
          "file_manifest": bulk_path.relative_to(ROOT).as_posix(),
          "file_manifest_sha256": sha(bulk_path.read_bytes()), "file_manifest_bytes": bulk_path.stat().st_size,
          "regeneration": "python scripts/nine_branch_memory_checksum.py dependencies",
          "source_revision": "Successful scientific execution is preserved as generated/executed_source_v2.py; final source adds only manifests and concise replay output."})
    print("Manifested public dependency files:", sum(p["files"] for p in packages), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["controls", "memory", "wrapper_controls", "endings", "manifest", "verify", "dependencies"])
    args = parser.parse_args()
    if args.phase == "verify":
        witness = load("MEMORY_WITNESS.json")
        _, masks, _ = read_profiles()
        texts = witness["solver"]["texts"]
        vocab = set(WORDS) if witness["vocabulary"] == "ordinary" else None
        result = verify_memory(texts, masks, vocab, witness["solver"]["two_early_edits_required"])
        result.pop("relationships")
        result["source_sha256"] = sha(Path(__file__).read_bytes())
        result["witness_sha256"] = sha((OUT / "MEMORY_WITNESS.json").read_bytes())
        save("REPLAY.json", result)
        print(json.dumps(result, indent=2))
    else:
        globals()[args.phase]()


if __name__ == "__main__":
    main()
