"""Compare pixel-art transcriptions with published puzzle geometry and matched game prose."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import random
import re

from divergence_text_hunt import decode_text, lcp, pair_mask_search, structural_tree
from ra1433_assets import BUILDS, GEN, OUT, ROOT, archive, member, sha
from ra1433_catalog import image_source, letters
from ra1433_scan import binary, check_clock, load, stamp, write

PROFILES = ROOT / 'results/divergence_text_hunt_20261023/PROFILES.json'
GRAND = GEN / 'sources/grand_glyphs.txt'
ORBS = 'data/scripts/biomes/orbrooms/orb_plan.txt'
TEXT_FILES = {'.txt', '.xml', '.csv', '.lua', '.json', '.md', '.frag', '.vert', '.bat'}
# One-based inclusive line ranges containing ordinary English prose in orb_plan.
PROSE_LINES = [(1, 6), (10, 10), (20, 25), (28, 28), (38, 38), (59, 59), (61, 61),
               (72, 74), (84, 90), (100, 104), (115, 115), (125, 131), (141, 141),
               (149, 149), (155, 155), (158, 163), (176, 181), (191, 227)]
NULL_N = 512
SEED = 143320261118


def words(text):
    return tuple(word.replace("'", '').replace('’', '')
                 for word in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", text.upper()))


def tokenize(text, mode):
    return letters(text) if mode == 'letters' else words(text)


def read_mechanical():
    from json import loads
    with (GEN / 'RUNS.jsonl').open() as stream:
        return [loads(row) for row in stream]


def secondary(raw_runs, builds):
    specs = load(OUT / 'SECONDARY_SOURCES.json')
    reference = specs['reference_keys']
    result = []
    for row in specs['inscriptions']:
        row = dict(row, language=row.get('language', 'en'), category='short or documented inscription',
                   placements=[], reference=[reference[k] for k in row['refs']])
        text_pattern = row.get('match')
        if text_pattern:
            key = letters(text_pattern)
            matches = {}
            for run in raw_runs:
                if row.get('source_filter', '') not in run['source']:
                    continue
                raw = re.sub(r'\[\d*([A-Z])\]', r'\1', run['text'])
                if key not in letters(raw):
                    continue
                source = {k:run[k] for k in ('build','source','container','encoded_sha256','box','raster','text')}
                source['evidence'] = 'Exact mask run'
                matches[(run['build'], run['source'], tuple(run['box']))] = source
            row['placements'] += list(matches.values())
        for loc in row.get('local', []):
            source, box = loc[:2]
            baseline = None
            for build, (wak, index, _) in builds.items():
                if source not in index or (len(loc) == 3 and build not in loc[2]):
                    continue
                pixels, src_hash = image_source(wak, index, source)
                x0, y0, x1, y1 = box
                assert 0 <= x0 < x1 <= pixels.shape[1] and 0 <= y0 < y1 <= pixels.shape[0], (source, box)
                digest = sha(pixels[y0:y1, x0:x1].tobytes())
                status = 'Visually registered crop' if baseline is None else (
                    'Identical crop in both builds' if baseline == digest else 'Build variant, crop present')
                row['placements'].append(dict(build=build, source=source, box=box, sha256=src_hash,
                                              crop_sha256=digest, evidence=status))
                if baseline is None:
                    baseline = digest
        result.append(row)
    return result


def inscriptions(builds):
    rows = load(GEN / 'PRIMARY_READS.json')
    for r in rows:
        r['text'] = r['placements'][0]['raw_rune_read']
        # Word boundaries in three short orb joins are confirmed by the visible
        # sequence and Finnish transcription; the local letter forms are kept.
        if r['language'] == 'fi':
            r['text'] = r['text'].replace('LÄNTE EN','LÄNTEEN').replace('ITSEKSE EN','ITSEKSEEN')
    rows.extend(secondary(read_mechanical(), builds))
    for r in rows:
        r['letters'] = len(letters(r['text']))
        r['words'] = len(words(r['text']))
    return rows


def text_file_checks(builds, candidates):
    """Exact successive tokens in decoded static WAK text, with location and counts."""
    rules = {}
    for row in candidates:
        value = ' '.join(words(row['text']))
        # Compound short rune signs also have an attested spaced transcription.
        alternates = {'SEEKTHEEND': 'SEEK THE END'}
        options = {value, alternates.get(value, value)}
        rules[row['id']] = [(v.split()[0], re.compile(r'(?<!\w)' + re.escape(v) + r'(?!\w)'))
                            for v in sorted(options) if v]
    found, sources = defaultdict(list), Counter()
    for build, (wak, index, _) in builds.items():
        for source in index:
            if Path(source).suffix.lower() not in TEXT_FILES:
                continue
            text, encoding = decode_text(member(wak, index, source))
            if not text:
                continue
            sources[build] += 1
            tokens = words(text)
            vocabulary = set(tokens)
            normalized = ' '.join(tokens)
            for tag, patterns in rules.items():
                if any(first in vocabulary and regex.search(normalized) for first, regex in patterns):
                    found[tag].append(dict(build=build, source=source, encoding=encoding))
    return found, sources


def normal_game_text(builds, mode, prose_only):
    texts, paths, seen = [], [], set()
    for build, (wak, index, _) in builds.items():
        game_files = (ORBS,) if prose_only else (ORBS, 'data/credits.txt', 'data/debug_keys.txt')
        for source in game_files:
            content = member(wak, index, source)
            digest = sha(content)
            if digest in seen:
                continue
            seen.add(digest)
            lines = content.decode('utf-8-sig').splitlines()
            ranges = PROSE_LINES if source == ORBS else [(1, len(lines))]
            for start, end in ranges:
                text = tokenize(' '.join(lines[start-1:end]), mode)
                if text and text not in texts:
                    texts.append(text)
                    paths.append(dict(build=build, source=source, sha256=digest,
                                      lines=[start, end], length=len(text)))
    return texts, paths


def score(texts, lengths, mask):
    starts = [dict(prefix=t[:25], remaining=len(t), text_id=i, offset=0, source={'row':i})
              for i,t in enumerate(texts) if len(t) >= min(lengths.values())]
    lookup = dict(enumerate(texts))
    tree = structural_tree(starts, 1, lengths)
    pair_starts = [p for p in starts if p['remaining'] >= lengths['east1']]
    ends = (49, 98)
    pair = [pair_mask_search(pair_starts, lookup, 1, 1, end=end, target_override=mask[:end])
            for end in ends]
    candidates = [p['text_id'] for p in pair_starts]
    valid_pairs = [(a, b) for a, b in combinations(candidates, 2)
                   if max(len(texts[a]), len(texts[b])) >= lengths['west1']]
    best_lcp = max((lcp(texts[a], texts[b]) for a, b in valid_pairs), default=0)
    # A proper E1/W1 pair has a role-qualified longer side. The legacy
    # pair score is reused, then the role rule is checked on the same starts.
    role_scores = []
    for end in ends:
        scores = [
            end - sum((x != y) != target
                      for x, y, target in zip(texts[a][:end], texts[b][:end], mask[:end]))
            for a, b in valid_pairs
            if lcp(texts[a], texts[b]) == 24
        ]
        role_scores.append(dict(eligible_pairs=len(scores), best=max(scores, default=None),
                                exact=scores.count(end)))
    exact_hist = Counter(map(len, texts))
    return dict(
        values=len(texts), role_length_exact={r:exact_hist[n] for r,n in lengths.items()},
        eligible_by_length={name:sum(p['remaining'] >= n for p in starts) for name,n in lengths.items()},
        eligible_starts=len(starts), best_lcp_e1_w1_sized=best_lcp,
        tree={k:v for k,v in tree.items() if type(v) is int},
        pair_legacy=[dict(pairs=r['pairs_examined'], exact=r['exact_early_mask_pairs'],
                          best=r['best'][0]['score_correct_mask_sites'] if r['best'] else None)
                     for r in pair],
        pair_role_qualified_early=role_scores[0], pair_role_qualified_full=role_scores[1],
        # When neither component survives this is a strict joint upper bound.
        joint_upper_bound=min(tree['exact_nine_source_start_assignments'],
                              role_scores[1]['exact']),
    )


def sample(lengths, bank, rng):
    out = []
    choices = {n:[(text, len(text) - n + 1) for text in bank if len(text) >= n] for n in set(lengths)}
    for n in lengths:
        table = choices[n]
        size = sum(count for _, count in table)
        if not size:
            raise ValueError(f'No ordinary English source supports length {n}')
        pick = rng.randrange(size)
        for text, count in table:
            if pick < count:
                out.append(text[pick:pick+n])
                break
            pick -= count
    return out


def plant_for_format(mode, lengths, mask):
    prefixes = dict(east1='ABCD' + 'E'*20 + 'F', west1='ABCD' + 'E'*20 + 'G',
                    east2='ABCD' + 'E'*20 + 'H', west2='ABIJKL', west3='ABIJKM',
                    east3='ABIJKNO P Q X'.replace(' ', ''), east4='ABIJK NOPQ Z'.replace(' ', '') + 'A'*10+'S',
                    west4='ABIJK NOPQ Z'.replace(' ', '') + 'A'*10+'T',
                    east5='ABIJK NOPQ Z'.replace(' ', '') + 'A'*10+'U')
    out = {}
    for role, n in lengths.items():
        template = prefixes[role]
        seq = (template + 'Y'*n)[:n]
        if role in ('east1','west1'):
            seq = seq[:25] + ''.join('Y' if role == 'east1' or not mask[i] else 'Z'
                                    for i in range(25, n) if i < len(mask)) + 'Y'*max(0,n-len(mask))
        out[role] = seq if mode == 'letters' else tuple('WORD'+c for c in seq)
    result = score(list(out.values()), lengths, mask)
    assert result['tree']['exact_nine_source_start_assignments'] > 0, result
    assert result['pair_role_qualified_full']['exact'] > 0, result
    return result


def compare(rows, builds):
    published = load(PROFILES)
    lengths = published['lengths']
    profile = next(r for r in published['pairs'] if (r['a'], r['b']) == ('east1','west1'))
    mask = [c == '0' for c in profile['equality_mask_full'].replace(' ', '')]
    assert len(mask) == 98 and not any(mask[:24]) and mask[24]
    results = []
    for mode in ('letters','words'):
        check_clock()
        seen = {}
        for row in rows:
            value = tokenize(row['text'], mode)
            if value:
                seen.setdefault(value, []).append(row['id'])
        actual = score(list(seen), lengths, mask)
        positive = plant_for_format(mode, lengths, mask)
        matched = []
        base_lengths = [len(text) for text in seen]
        for prose_only in (True, False):
            bank, source = normal_game_text(builds, mode, prose_only)
            rng = random.Random(SEED)
            history = Counter()
            for _ in range(NULL_N):
                control = score(sample(base_lengths, bank, rng), lengths, mask)
                key = (control['tree']['exact_nine_source_start_assignments'], control['best_lcp_e1_w1_sized'],
                       control['pair_role_qualified_full']['best'], control['joint_upper_bound'])
                history[key] += 1
            matched.append(dict(name=('English prose excerpts' if prose_only else
                                      'Prose, credits and debug text excerpts'),
                                count=NULL_N, sources=source, deduplicated_source_passages=len(bank),
                                histogram=[dict(replicates=v, tree_assignments=k[0], best_sized_lcp=k[1],
                                                best_full_mask_score=k[2], joint_upper_bound=k[3])
                                           for k,v in sorted(history.items(),key=lambda kv:str(kv[0]))],
                                lcp_equal_or_higher=sum(v for k,v in history.items()
                                                       if k[1] >= actual['best_lcp_e1_w1_sized'])))
        results.append(dict(mode=mode, art=actual, positive=positive, controls=matched,
                            longest_source=max(map(len,seen)),
                            exact_lengths_found={name:[tags for text,tags in seen.items() if len(text)==n]
                                                 for name,n in lengths.items()},
                            art_length_distribution=sorted(base_lengths)))
    return dict(**stamp(), results=results, profiles=binary(PROFILES), seed=SEED, null_n=NULL_N,
                control_rule='Each independent draw has the same vector of whole-text unit lengths '
                             'as the deduplicated art set. Uniform natural-unit start among all eligible '
                             'contiguous windows within the listed English WAK text ranges.',
                unit_rule='Letters strip punctuation and whitespace, keeping accents. Word tokens '
                          'preserve contractions as one alphabetic token. Lengths and forks are tested as '
                          'unit counts separately in both arms.',
                candidate_sent_to_planner=False)


def main():
    check_clock()
    builds = {build:archive(build) for build in BUILDS}
    rows = inscriptions(builds)
    found, corpus_counts = text_file_checks(builds, rows)
    for r in rows:
        r['ordinary_text_matches'] = found[r['id']]
    write(GEN / 'INSCRIPTIONS_FULL.json', rows)
    compact = []
    for r in rows:
        compact.append(dict(id=r['id'], language=r['language'], category=r['category'],
                            short_reading=r['text'] if r['letters'] < 40 else None,
                            words=r['words'], letters=r['letters'],
                            where=r.get('world_location',r.get('where')),
                            local_rasters=[{k:v for k,v in p.items() if k not in ('raw_rune_read','cells','text')}
                                           for p in r['placements']],
                            stored_text_count=len(r['ordinary_text_matches']),
                            stored_text_examples=r['ordinary_text_matches'][:5],
                            reference=r['reference'], wiki_image=r.get('wiki_image')))
    write(OUT / 'INSCRIPTIONS.json', dict(**stamp(), rows=compact, text_files_checked=dict(corpus_counts),
          local_location_rows=sum(bool(r['placements']) for r in rows), catalogue_entries=len(rows),
          decoded_build_placements=sum(len(r['placements']) for r in rows),
          complete_reads=binary(GEN / 'INSCRIPTIONS_FULL.json'), community_compilation=binary(GRAND)))
    art = [r for r in rows if r['id'] != 'fish']
    report = compare(art, builds)
    translated = [dict(r, text=r.get('wiki_english', r['text'])) for r in art]
    report['wiki_english_orb_sensitivity'] = compare(translated, builds)['results']
    # No promotion on a loose upper bound. A future joint hit needs explicit role replay.
    assert not any(row['art']['joint_upper_bound']
                   for row in report['results'] + report['wiki_english_orb_sensitivity'])
    write(OUT / 'FORMAT.json', report)
    print([(r['mode'], r['art']['tree']['exact_nine_source_start_assignments'],
            r['art']['best_lcp_e1_w1_sized'], r['art']['pair_role_qualified_full'])
           for r in report['results']])


if __name__ == '__main__':
    main()
