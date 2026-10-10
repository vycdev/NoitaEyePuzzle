"""Cheap Kantele-motif screen. Static October source, no game/Lua execution."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import argparse
import hashlib
import json
import random
import re
import time
from tier1_game_codebooks import DEFAULT_WAK, WAK_SHA, wak_index


def streams(messages, relabel):
    physical, canonical = [], []
    for m in messages.values():
        rows = [[None] * len(row) for row in m['rows']]
        flat = []
        for j, t in enumerate(m['trigrams']):
            v = relabel[t['value']]
            digits = [v // 25, (v // 5) % 5, v % 5]
            if j >= 16:
                flat.extend(digits)
                for (r, c), d in zip(t['coordinates'], digits):
                    rows[r][c] = d
        canonical.append(''.join(map(str, flat)))
        for row in rows:
            # Suppressed header cells break a row; no new cross-gap adjacency.
            physical.extend(s for s in ''.join(' ' if d is None else str(d)
                                              for d in row).split() if s)
    return {'physical_rows': physical, 'canonical_digits': canonical}


def score(messages, relabel, songs, notes):
    best = None
    for framing, seqs in streams(messages, relabel).items():
        for reverse in [False, True]:
            counts = {n: Counter(s[i:i+n] for s in seqs
                                 for i in range(len(s)-n+1)) for n in [4, 5]}
            for assignment in permutations('01234'):
                lookup = dict(zip(notes, assignment))
                motifs = {k: ''.join(lookup[x] for x in v) for k, v in songs.items()}
                if reverse:
                    motifs = {k: v[::-1] for k, v in motifs.items()}
                hits = {k: counts[len(v)][v] for k, v in motifs.items()}
                total = sum(hits.values())
                if best is None or total > best['score']:
                    best = dict(score=total, framing=framing, reverse=reverse,
                                note_to_orientation=lookup, motif_hits=hits)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wak', default=DEFAULT_WAK)
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=2026101018)
    args = ap.parse_args()
    start = time.monotonic()
    root = Path(__file__).resolve().parents[1]
    source = Path(args.wak).read_bytes()
    assert hashlib.sha256(source).hexdigest() == WAK_SHA
    path = 'data/scripts/magic/kantele.lua'
    offset, size = wak_index(source)[path]
    lua = source[offset:offset+size]
    text = lua.decode('utf8')
    songs = {}
    for name in ['portal', 'bomb', 'worm']:
        match = re.search(r'\b' + name + r'\s*=\s*\{([^}]+)\}', text)
        songs[name] = re.findall(r'"([a-z0-9]+)"', match.group(1))
    notes = sorted({n for song in songs.values() for n in song})
    assert len(notes) == 5 and sorted(map(len, songs.values())) == [4, 4, 5]
    message_path = root / 'data/derived/messages.json'
    messages = json.loads(message_path.read_text(encoding='utf8'))['messages']
    actual = score(messages, list(range(83)), songs, notes)
    rng, null = random.Random(args.seed), []
    for j in range(args.nulls):
        relabel = list(range(83)); rng.shuffle(relabel)
        null.append(score(messages, relabel, songs, notes)['score'])
        if (j+1) % 50 == 0:
            print(f'null {j+1}/{args.nulls}', flush=True)
    exceed = sum(n >= actual['score'] for n in null)
    p = (exceed+1)/(len(null)+1)
    result = dict(tier=1, idea='A02', result='SIGNAL' if p <= .01 else 'NOTHING',
                  actual=actual, nulls=len(null), exceedances=exceed, p_add_one=p,
                  null_mean=sum(null)/len(null), null_max=max(null),
                  seed=args.seed, menu=120*2*2, songs=songs,
                  elapsed_seconds=time.monotonic()-start,
                  inputs={'messages_sha256': hashlib.sha256(message_path.read_bytes()).hexdigest(),
                          'wak_sha256': WAK_SHA, 'asset': path,
                          'asset_sha256': hashlib.sha256(lua).hexdigest()},
                  limits=['Short literal motifs and finite 480-setting menu only.',
                          'All-nine exposed inputs; first16 canonical labels removed.',
                          'Common label permutation preserves alphabet/equality/headers/lengths.',
                          'Alchemy uses other notes/alt_notes and is not tested.',
                          'A match alone does not specify a playable sequence or decode.'],
                  regenerate='python scripts/tier1_music.py --nulls 199 --seed 2026101018')
    destination = root / 'results/tier1_music_20261010/RESULT.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('x', encoding='utf8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False); f.write('\n')
    print(json.dumps({k: result[k] for k in ['idea','result','p_add_one','exceedances','elapsed_seconds']}))


if __name__ == '__main__':
    main()
