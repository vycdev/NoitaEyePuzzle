"""Finite supplied-menu literal trials. No unknown-key fitting. Python stdlib."""
from __future__ import annotations
import argparse
import atexit
import ast
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import time
import unicodedata

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
BASE_OUT = ROOT / 'results/anchor_site_literal_sweep_20261027'
OUT = BASE_OUT / 'v2'
GEN = OUT / 'generated'
MAIN = Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
for p in [GEN / 'tmp', GEN / 'pip-cache']:
    p.mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(GEN / 'tmp'), TMP=str(GEN / 'tmp'),
                  PIP_CACHE_DIR=str(GEN / 'pip-cache'), PYTHONDONTWRITEBYTECODE='1',
                  OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
BASE = {'en': AZ + ' ', 'fi': AZ + '\u00c5\u00c4\u00d6 '}
KEYS = ['LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
        'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI',
        'ABADMAGICCARDTRICK', 'ABDIGQUCKM', 'ABDIGQUMKC']
ALTARS = ['ABDMGICRTKEFHJLNOPQSUVWXYZ', 'ABDMGICKTSEFHJLNOPQRUVWXYZ']
STEPS = [-3, -2, -1, 1, 2, 3]
CONSTANTS = [0, 1, 26, 27, 29, 30, 41, 42, 81, 82]
SHIFTS = [-42, -41, -30, -29, -27, -26, -3, -2, -1, 0,
          1, 2, 3, 26, 27, 29, 30, 41, 42]
TIMINGS = ['emit_advance_swap', 'emit_swap_advance', 'advance_emit_swap']
FRAMES = ['c1_reset', 'c0_text', 'c0_left_cut']
SEED = 202610273039
EYE = ROOT / 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LONG = 20

def utc(): return datetime.now(timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_bytes())
def put(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=True, separators=(',', ':'))
        f.write('\n')
def pin(p):
    p = Path(p); b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=sha(b))
def awake():
    v = ctypes.c_ulonglong()
    assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v))
    return v.value / 1e7
def clock(stage):
    first = json.loads((BASE_OUT / 'CLOCK.jsonl').read_text().splitlines()[0])
    a = awake(); used = first['initial_seconds'] + a - first['awake']
    row = dict(stage=stage, utc=utc(), awake=a, used_seconds=used,
               remaining_seconds=12600-used)
    with (BASE_OUT / 'CLOCK.jsonl').open('a', encoding='utf8') as f:
        f.write(json.dumps(row) + '\n')
    assert used < 12600, '3.5-hour measured awake cap'
    print(json.dumps(row), flush=True)
    return row
def wake():
    assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    atexit.register(lambda: ctypes.windll.kernel32.SetThreadExecutionState(0x80000000))
def command(args, log):
    with Path(log).open('x', encoding='utf8') as f:
        r = subprocess.run(args, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    assert r.returncode == 0, (args, r.returncode, str(log))

def mixed(key, chars):
    head = ''.join(dict.fromkeys(c for c in key if c in chars))
    return head + ''.join(c for c in chars if c not in head)

def deck_material():
    raw = [('ascending', list(range(83))), ('descending', list(range(82, -1, -1)))]
    for key in KEYS:
        head = list(dict.fromkeys(ord(c) % 83 for c in key))
        raw += [(key + '/numericmix', head + [c for c in range(83) if c not in head]),
                (key + '/columnar', sorted(range(83), key=lambda i: (key[i % len(key)], i)))]
    # Exact affine slot conjugacy. C[(g*i+t)%83] == D[i], for every slot i.
    classes = {}; aliases = []
    for name, D in raw:
        at = D.index(0)
        C, stride = min((tuple(D[(at + u*i) % 83] for i in range(83)), u)
                        for u in range(1, 83))
        g = pow(stride, -1, 83); t = (-g*at) % 83
        assert all(C[(g*i+t) % 83] == D[i] for i in range(83))
        if C not in classes: classes[C] = dict(id=len(classes), cards=list(C), members=[])
        member = dict(name=name, cards=D, g=g, t=t)
        classes[C]['members'].append(member)
        aliases.append(dict(name=name, deck_class=classes[C]['id'], g=g, t=t))
    return list(classes.values()), aliases

def alphabets():
    out = {}
    for lang, base in BASE.items():
        tail = base[26:-1]
        seeds = [('alphabetical', AZ + tail)]
        seeds += [(k, mixed(k, AZ + tail)) for k in KEYS]
        seeds += [(f'altar{i+1}', a + tail) for i, a in enumerate(ALTARS)]
        seen = {}
        for name, order in seeds:
            for side in ['first', 'last']:
                chars = ' ' + order if side == 'first' else order + ' '
                seen.setdefault(chars, []).append(name + '/space_' + side)
        out[lang] = [dict(id=i, chars=s, aliases=names) for i, (s, names) in enumerate(seen.items())]
    return out

def destinations(d, extension=False):
    if not extension:
        return ([(0, z, f'constant_{z}') for z in CONSTANTS]
                + [(d, k % 83, f'read_plus_{k}') for k in SHIFTS]
                + [(1, 0, 'letter_index0'), (1, 1, 'letter_index1'),
                   (-1, 82, 'count_down_from82'), (-1, 81, 'count_down_from81')])
    raise ValueError('Extension has to be separately declared')

def variants(deck, dcan, scan):
    seen = defaultdict(set)
    for member in deck['members']:
        g, t = member['g'], member['t']; gi = pow(g, -1, 83)
        d = dcan*gi % 83; s = scan*gi % 83
        if s not in [x % 83 for x in STEPS]: continue
        for o in range(83):
            for a, b, _ in destinations(d):
                for mode in range(3):
                    h = s if mode == 2 else 0
                    zshift = s if mode else 0
                    # Normalize the first read site to zero after the affine conjugacy.
                    phase = (g*(h-o)-t) % 83
                    aa = g*a % 83; bb = g*(b + zshift-o) % 83
                    seen[(phase, aa, bb)].add(g)
    rows = []
    for (phase, a, b), scales in sorted(seen.items()):
        for i, scale in enumerate(sorted(scales)):
            # Frames 0/1 ignore cut scale. Frame2 must preserve its literal units.
            rows.append((phase, a, b, scale, 7 if i == 0 else 4))
    return rows

def pure_old_overlap():
    # Execute only existing pure material constructors, never their old runners/loaders.
    sys.path.insert(0, str(ROOT / 'scripts'))
    import magician_procedures_20261024 as M
    import elmsley_and_classic_20261024 as E
    E.guard = lambda: None  # Pure constructors only; this task's awake cap governs.
    oldbanks, _, _, _ = M.material()
    # E.material additionally filters exact old aliases; inspect all new banks too.
    ebanks, _, _, _ = E.material()
    counts = Counter(); matches = []
    for bank in oldbanks + ebanks:
        qs = bank['qs']; m = len(bank['chars'])
        for s in STEPS:
            # Every anchored action is a ring translation followed by <= one swap.
            # Gather rotation is j -> j-s. Compare full action arrays, not names.
            possible = True
            for q in qs:
                delta = [j for j in range(83) if q[j] != (j-s) % 83]
                if len(delta) not in (0, 2): possible = False; break
                if len(delta) == 2:
                    x, y = delta
                    if q[x] != (y-s) % 83 or q[y] != (x-s) % 83:
                        possible = False; break
            if possible: matches.append(dict(bank=bank['id'], m=m, step=s,
                                              recipe=bank['recipe'], map=bank['map']))
        counts['banks'] += 1
    return dict(checked_banks=counts['banks'], action_relaxation_matches=matches,
                result='No matching full action bank' if not matches else 'Needs exact followup',
                limitation='Bounded exact audit of 20261024 magician/classic banks. Fixed-read BEFORE banks also fail distinct emissions. Older keyword XGAK uses a held card/tail shuffle; insertion changes all intervening sites. These are not rerun. No literal count-down note was found by the tracked notes/scripts phrase search; letter-index/count-down choices are explicitly included here.')

def prepare():
    clock('Before finite menu declaration'); wake()
    D, aliases = deck_material(); A = alphabets()
    inputs = ['AGENTS.md', 'notes/FAMILY_DISCRIMINATION_20261027.md',
              'notes/IDEAS.md', 'data/research-map.json',
              'notes/MAGICIAN_PROCEDURES_20261024.md', 'notes/ELMSLEY_AND_CLASSIC_PRINCIPLES_20261024.md',
              'notes/PURHO_CARD_MAGIC_20261023.md', 'notes/CARD_TRICK_KEY_SWEEP_20261023.md',
              'notes/KEYWORD_INVERSE_DECK_PLAN_20261013.md', 'notes/PUBLISHED_DECK_RULES_20261016.md',
              'scripts/tier1_keyword_deck.py', 'scripts/tier1_keyword_autokey.py',
              'scripts/magician_procedures_20261024.py', 'scripts/elmsley_and_classic_20261024.py']
    put(OUT / 'SCOPE.json', dict(created_utc=utc(), start_utc='2026-10-27T20:39:00+00:00',
        cap_awake_seconds=12600, branch='side/anchorlit', baseline=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        owned=['scripts/anchor_site_literal_20261027.py', 'scripts/anchor_site_literal_20261027.cpp',
               'notes/ANCHOR_SITE_LITERAL_SWEEP_20261027.md', 'notes/pending/anchorlit_IDEAS_ROWS.md', str(OUT.relative_to(ROOT))],
        inputs=[pin(ROOT / p) for p in inputs], eye_input=dict(path=str(EYE), expected_sha256=EYE_SHA, opened=False),
        corpora=[str(MAIN / f'results/near_class_replication_20261025/generated/CORPUS_{l}.json') for l in BASE],
        restrictions='Own-worktree writes only, all temp/cache local, four native single-thread workers. No private fixture/historical answers/game/saves/login/install/download/contact/external research post/other-process intervention/settings/power or event logs. Shared map, brief, AGENTS and IDEAS untouched. No fitted key or gate credit.',
        discovery_correction='Initial filename-only discovery included results too broadly. No private fixture or historical-answer content opened/hashed; all subsequent result/corpus access exact-path allowlisted.'))
    put(OUT / 'PROTOCOL.json', dict(created_utc=utc(), seed=SEED, steps=STEPS,
        spacings=list(range(1, 83)), offsets=list(range(83)), constants=CONSTANTS, read_plus=SHIFTS,
        letter_destinations=['j', 'j+1', '82-j', '81-j'], timings=TIMINGS, frames=FRAMES,
        raw_decks=aliases, canonical_decks=D, alphabets=A, plaintext='Uppercase NFC EN27/FI30; SPACE first/last; each keyword-mixed order enumerated literally, no inferred naming.',
        rule='83-card physical ring: advancing +s moves the card at i to i+s mod83. EAS emits D[r_j], advances, then SWAPS the emitted card with the occupant at z_j. ESA swaps before advancing. AES advances, emits at fixed r_j, swaps. Moving means a transposition, not stable insertion.',
        inverse='First missing read site halts. Unique read sites; no repair, projection, substring restarts or score-based continuation. Same initial deck reset per message; c0 cut is a literal left cut by the observed label, not its deck rank. Headers consume events; no second reset at c16.',
        naming_rank='Validity length first, then mean conditional character trigram log-likelihood over the entire valid text under the matching EN/FI public model; then canonical tuple. All exact aliases share a rank by score. Read every complete or >=20-character physical prefix under EVERY declared naming order; also inspect top20 physical prefixes under every naming order.',
        controls='Eight fresh seeded independent settings, four EN/four FI; corpus windows 1027 characters chosen from index>=300000, model trained on first200000. Full same-menu sweep; exact planted text must be rank1, allowing key aliases only if their top text is identical. This validates a literal implementation, not unknown-key recovery; no blinding or recovery-gate credit.',
        stage_seconds=3300, long_threshold=LONG, eye='All nine historically exposed; no held-out prediction. Sweep every body separately; no all-nine early stop obscures per-message longest prefixes.',
        structural='Execute full menu. Flag the recommended restricted subset Q(R) disjoint R, z outside R, z != Q(r). Also flag universal no doubles (all z outside R) separately; failed guarantees are diagnostics, not repaired.',
        extension='At most one further family, separately declared only after base exhaustion.'))
    overlap = pure_old_overlap()
    assert not overlap['action_relaxation_matches'], overlap
    put(OUT / 'OVERLAP.json', overlap)
    clock('Menu declaration and old-bank overlap checkpoint')
    counts = Counter(); groups = []; idx = 0
    # Binary rows: group header deck,d,s,count; each canonical variant phase,a,b.
    for shard in range(4):
        (GEN / f'menu_{shard}.bin').write_bytes(b'')
    handles = [(GEN / f'menu_{i}.bin').open('ab') for i in range(4)]
    try:
        for deck in D:
            scans = sorted({g['g']*s % 83 for g in deck['members'] for s in STEPS})
            for d in range(1, 83):
                for s in scans:
                    vv = variants(deck, d, s)
                    if not vv: continue
                    h = handles[idx % 4]
                    h.write(struct.pack('<4i', deck['id'], d, s, len(vv)))
                    h.write(bytes(x for row in vv for x in row))
                    counts['canonical_geometry'] += len(vv)
                    counts['geometry_frame_pairs'] += sum(v[-1].bit_count() for v in vv)
                    groups.append(dict(group=idx, deck=deck['id'], d=d, s=s, count=len(vv), shard=idx % 4))
                    idx += 1
            print(json.dumps(dict(stage='menu_build', deck=deck['id'], groups=idx,
                                  geometry=counts['canonical_geometry'])), flush=True)
            clock(f'Deck class {deck["id"]} menu checkpoint')
    finally:
        for h in handles: h.close()
    nominal = len(aliases)*82*83*len(STEPS)*33*3*len(FRAMES)*sum(map(len, A.values()))
    named = counts['geometry_frame_pairs']*sum(map(len, A.values()))
    put(GEN / 'GROUPS.json', groups)
    put(OUT / 'MENU.json', dict(created_utc=utc(), nominal_named_settings=nominal,
        canonical_named_settings=named, internal_aliases_skipped=nominal-named,
        canonical_geometry=counts['canonical_geometry'], geometry_frame_pairs=counts['geometry_frame_pairs'], numeric_settings=counts['geometry_frame_pairs']*2,
        raw_decks=len(aliases), deck_classes=len(D), naming_orders={l:len(v) for l,v in A.items()},
        groups=idx, files=[pin(GEN / f'menu_{i}.bin') for i in range(4)],
        exact_old_settings_skipped=0, exact_old_action_banks=overlap['checked_banks']))
    put(OUT / 'FREEZE.json', dict(created_utc=utc(), files=[pin(OUT / p) for p in ['PROTOCOL.json', 'MENU.json', 'OVERLAP.json']] +
        [pin(ROOT / 'scripts' / ('anchor_site_literal_20261027.'+e)) for e in ['py','cpp']], eye_opened=False,
        plants_already_generated=(GEN/'PLANT_GENERATION.json').exists() or (OUT/'PLANT_GENERATION.json').exists(),
        checkpoint=clock('Finite menu tables and source frozen before sweeps and Eye input')))

def train_and_plants():
    clock('Before source models and random literal plants'); wake()
    rng = random.Random(SEED); p = read(OUT/'PROTOCOL.json'); decks = p['canonical_decks']
    corpora = {}; models = {}; sources = []
    for lang, base in BASE.items():
        path = MAIN/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json'
        obj = read(path); raw = obj['text']
        text = raw if isinstance(raw, str) else ''.join(obj['alphabet'][i] for i in raw)
        assert set(text) <= set(base)
        corpora[lang] = text; sources.append(pin(path))
        counts = Counter(text[i-2:i+1] for i in range(2, min(200000, len(text))))
        totals = Counter({a+b:sum(counts[a+b+c] for c in base) for a in base for b in base})
        uni = Counter(text[:200000]); nu = sum(uni.values())
        models[lang] = {a+b+c: math.log((counts[a+b+c]+.1)/(totals[a+b]+.1*len(base)))
                        if totals[a+b] >= 4 else math.log((uni[c]+.1)/(nu+.1*len(base)))
                        for a in base for b in base for c in base}
    put(GEN/'MODELS.json', models)
    put(OUT/'SOURCES.json', dict(corpora=sources, train='first200000 characters only',
                               model=pin(GEN/'MODELS.json'), commands='stdlib only, no downloads/install'))
    cases = []; answers = []
    for i in range(8):
        lang = 'en' if i % 2 == 0 else 'fi'; m = len(BASE[lang]); deck = rng.choice(decks)
        mem = rng.choice(deck['members']); d = rng.randrange(1,83); o = rng.randrange(83)
        step = rng.choice(STEPS); mode = rng.randrange(3); frame = rng.randrange(3)
        dest = rng.choice(destinations(d)); an = rng.choice(p['alphabets'][lang]); start = rng.randrange(300000, len(corpora[lang])-1100)
        text = corpora[lang][start:start+1027]; marker = rng.randrange(83)
        key = dict(deck=mem['cards'], d=d, o=o, step=step, mode=mode,
                   a=dest[0] % 83, b=dest[1] % 83, frame=frame, chars=an['chars'])
        wire = physical_encrypt(key, text, marker)
        cases.append(dict(name=f'plant{i+1}_{lang}', values=wire))
        answers.append(dict(name=cases[-1]['name'], lang=lang, key=key, text=text,
                            corpus_offset=start, literal_deck=mem['name'], alphabet=an))
    put(GEN/'PLANTS.json', cases); put(GEN/'PLANT_ANSWERS.json', answers)
    put(OUT/'PLANT_GENERATION.json', dict(seed=SEED, count=len(cases), characters=8*1027,
        packets=pin(GEN/'PLANTS.json'), answers=pin(GEN/'PLANT_ANSWERS.json'),
        no_blinding_claim=True, checkpoint=clock('Random plants encoded before any Eye read')))
    write_native_input(cases, 'controls')

def physical_encrypt(k, text, marker=0):
    D = k['deck'][:]; out = []
    if k['frame'] == 2: D = D[marker:]+D[:marker]
    if k['frame'] != 1: out.append(marker)
    s = k['step'] % 83
    def advance(d): return d[-s:]+d[:-s]
    for ch in text:
        j = k['chars'].index(ch); r = (k['o']+k['d']*j) % 83
        z = (k['a']*j+k['b']) % 83
        if k['mode'] == 2: D = advance(D)
        card = D[r]; out.append(card)
        if k['mode'] == 0: D = advance(D)
        at = D.index(card); D[at], D[z] = D[z], D[at]
        if k['mode'] == 1: D = advance(D)
    return out

def write_native_input(cases, stage):
    decks = read(OUT/'PROTOCOL.json')['canonical_decks']
    with (GEN/f'{stage}_input.bin').open('xb') as f:
        f.write(struct.pack('<2i',len(decks),len(cases)))
        for d in decks: f.write(struct.pack('<83i', *d['cards']))
        for case in cases:
            f.write(struct.pack('<i', len(case['values'])))
            f.write(struct.pack('<'+'i'*len(case['values']), *case['values']))

def build():
    clock('Before native compile')
    command(['clang++', '-O3', '-std=c++17', '-Wall', '-Wextra',
             str(ROOT/'scripts/anchor_site_literal_20261027.cpp'), '-o', str(GEN/'sweep.exe')], GEN/'build.log')
    put(OUT/'BUILD.json', dict(source=pin(ROOT/'scripts/anchor_site_literal_20261027.cpp'),
        executable=pin(GEN/'sweep.exe'), checkpoint=clock('Native compile checkpoint')))

def run(stage):
    clock(f'Before {stage} sweep'); wake()
    freeze=read(OUT/('SOURCE_FREEZE.json' if (OUT/'SOURCE_FREEZE.json').exists() else 'FREEZE.json'))
    for before in freeze['files']:
        assert pin(before['path'])==before, ('Frozen source/menu changed', before['path'])
    if stage == 'eyes':
        verdict = read(OUT/'CONTROL_VERDICT.json'); assert verdict['status'] == 'PASS'
        raw = EYE.read_bytes(); assert sha(raw) == EYE_SHA
        mm = json.loads(raw)['messages']; cases = [dict(name=n, values=mm[n]['values']) for n in NAMES]
        put(GEN/'EYES.json', cases); write_native_input(cases, stage)
        put(OUT/'EYE_ACCESS.json', dict(utc=utc(), input=pin(EYE), messages=NAMES,
            framing=FRAMES, exposure='All nine historically exposed; no heldout claim', first_actual_input=True))
    until = awake()+3300
    first = json.loads((BASE_OUT/'CLOCK.jsonl').read_text().splitlines()[0])
    until = min(until, first['awake']+12600-first['initial_seconds']-300)
    def worker(i):
        args = [str(GEN/'sweep.exe'), str(GEN/f'menu_{i}.bin'), str(GEN/f'{stage}_input.bin'),
                str(GEN/f'{stage}_{i}'), str(until), str(LONG), 'v2']
        command(args, GEN/f'{stage}_{i}.log')
        return i
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(worker, i) for i in range(4)]
        for job in as_completed(jobs):
            i = job.result(); print(json.dumps(dict(stage=stage, shard=i, status='complete')), flush=True)
    put(OUT/f'{stage.upper()}_SWEEP_CHECKPOINT.json', dict(utc=utc(),
        shards=[pin(GEN/f'{stage}_{i}_summary.json') for i in range(4)],
        checkpoint=clock(f'{stage} sweep completed')))

def score(text, lang, models):
    if len(text) < 3: return -1e9
    return sum(models[lang][text[i-2:i+1]] for i in range(2,len(text)))/(len(text)-2)

def decode(k, values):
    """Independent physical-list decoder of native canonical key, for replay only."""
    p = read(OUT/'PROTOCOL.json'); D = p['canonical_decks'][k['deck']]['cards'][:]
    h = k['phase']; frame = k['frame']; wire = values
    if frame != 1: wire = values[1:]
    if frame == 2: h = (h-k['cut_scale']*values[0]) % 83
    D = D[-h:]+D[:-h] if h else D
    out = []; s = k['s']; di = pow(k['d'], -1, 83)
    for c in wire:
        r = D.index(c); j = r*di % 83
        if j >= k['m']: break
        out.append(j); D = D[-s:]+D[:-s]
        at = D.index(c); z = (k['a']*j+k['b']) % 83
        D[at], D[z] = D[z], D[at]
    return out

def analyze(stage):
    clock(f'Before {stage} results and physical replay'); wake()
    summaries = [read(GEN/f'{stage}_{i}_summary.json') for i in range(4)]
    cases = read(GEN/('PLANTS.json' if stage == 'controls' else 'EYES.json'))
    p = read(OUT/'PROTOCOL.json'); models = read(GEN/'MODELS.json')
    rows = []; unique = set(); lengths = {}; hist = Counter(); totals = Counter(); best = defaultdict(list)
    for i, sm in enumerate(summaries):
        assert sm['status'] == 'COMPLETE'
        totals.update(sm['totals'])
        for item in sm['histogram']: hist[tuple(item[:4])] += item[4]
        for filename in [f'{stage}_{i}_long.jsonl', f'{stage}_{i}_top.jsonl']:
            with (GEN/filename).open(encoding='utf8') as f:
                for line in f:
                    row = json.loads(line); sig = tuple(row[k] for k in ['packet','deck','d','s','phase','a','b','cut_scale','m','frame'])
                    if sig in unique: continue
                    unique.add(sig)
                    lengths[sig] = row['length']
                    tokens = decode(row,cases[row['packet']]['values'])
                    assert tokens == row['tokens'] and len(tokens) == row['length'], row
                    lang = 'en' if row['m']==27 else 'fi'
                    for an in p['alphabets'][lang]:
                        text = ''.join(an['chars'][j] for j in tokens)
                        rec = dict(**row, language=lang, alphabet_id=an['id'], text=text,
                                   score=score(text,lang,models), name=cases[row['packet']]['name'])
                        rows.append(rec); best[row['packet']].append(rec)
    rows.sort(key=lambda r:(r['packet'],-r['length'],-r['score'],r['deck'],r['d'],r['s'],r['phase'],r['a'],r['b'],r['frame'],r['alphabet_id']))
    put(GEN/f'{stage.upper()}_READING.json', rows)
    with (GEN/f'{stage.upper()}_READING.txt').open('x',encoding='utf8') as f:
        for r in rows:
            f.write(json.dumps({k:v for k,v in r.items() if k not in ['tokens','text']},separators=(',',':'))+'\n'+r['text']+'\n\n')
    maxima = []; selected = []
    for j, case in enumerate(cases):
        by = sorted(best[j],key=lambda r:(-r['length'],-r['score']))
        maxima.append(dict(name=case['name'], longest=by[0]['length'],
                           complete_numeric=sum(sm['complete_by_packet'][j] for sm in summaries),
                           best={k:v for k,v in by[0].items() if k!='tokens'}))
        selected += by[:20]
    put(OUT/f'{stage.upper()}_SUMMARY.json', dict(status='COMPLETE', totals=totals,
        histogram=[[*k,v] for k,v in sorted(hist.items())], maxima=maxima,
        inspected_physical_candidates=len(unique), named_reading_items=len(rows),
        long_physical=sum(v>=LONG for v in lengths.values()),
        reading=pin(GEN/f'{stage.upper()}_READING.txt'), physical_replay='Every retained full prefix independently decoded and exact halt checked using physical lists',
        checkpoint=clock(f'{stage} analysis checkpoint')))
    if stage == 'controls':
        answers = read(GEN/'PLANT_ANSWERS.json'); verdict=[]
        for i,a in enumerate(answers):
            by = sorted(best[i],key=lambda r:(-r['length'],-r['score']))
            top = by[0]; exact = [r for r in by if r['text']==a['text']]
            rank = 1+sum(1 for r in by if (r['length'],r['score']) > (len(a['text']),max(x['score'] for x in exact))) if exact else None
            verdict.append(dict(name=a['name'], exact=top['text']==a['text'], rank=rank,
                best_length=top['length'], best_score=top['score'], exact_candidates=len(exact),
                top_distinct_texts=len({r['text'] for r in by if r['length']==top['length'] and abs(r['score']-top['score'])<1e-12})))
        assert all(r['exact'] and r['rank']==1 and r['top_distinct_texts']==1 for r in verdict),verdict
        put(OUT/'CONTROL_VERDICT.json',dict(status='PASS',cases=verdict,controls=8,
            exact_plaintexts=8, rank1=8, gate_credit=0, no_blinding_claim=True))
    print(json.dumps(dict(stage=stage, totals=totals, maxima=[{k:v for k,v in r.items() if k!='best'} for r in maxima],reading_items=len(rows))),flush=True)

def manifest():
    clock('Before preservation and generated manifest')
    before = read(OUT/'SCOPE.json')['inputs']; checks=[]
    for old in before:
        new = pin(old['path']); assert new==old,(old,new); checks.append(new)
    put(OUT/'PRESERVATION.json', dict(status='PASS', inputs=checks))
    files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    put(OUT/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),
        reproduction=['python -X utf8 scripts/anchor_site_literal_20261027.py prepare',
                      'python -X utf8 scripts/anchor_site_literal_20261027.py build',
                      'python -X utf8 scripts/anchor_site_literal_20261027.py plants',
                      'python -X utf8 scripts/anchor_site_literal_20261027.py controls',
                      'python -X utf8 scripts/anchor_site_literal_20261027.py analyze-controls',
                      'python -X utf8 scripts/anchor_site_literal_20261027.py eyes',
                      'python -X utf8 scripts/anchor_site_literal_20261027.py analyze-eyes'],
        requirements='Python3.12 stdlib; existing clang++21; new output directory and current authorization/awake-clock start needed for rerun. Historical outputs never overwritten.'))
    clock('Preservation and manifest checkpoint')

if __name__=='__main__':
    action=sys.argv[1]
    if action=='prepare':prepare()
    elif action=='build':build()
    elif action=='plants':train_and_plants()
    elif action in ['controls','eyes']:run(action)
    elif action.startswith('analyze-'):analyze(action[8:])
    elif action=='manifest':manifest()
    else:raise ValueError(action)
