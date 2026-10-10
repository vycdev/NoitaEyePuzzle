"""Tier1 A12 literal six-dot physical Braille; fixed menu, matched-label null.

No contraction, numeric/capital state, arbitrary dot permutation or alphabet fit.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import statistics
import time

CONTEXT_ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
HEADER = 16
SEED = 2026101012
MIN_SCORED_PER_BODY = 10
LETTER_DOTS = {
    'a':'1', 'b':'12', 'c':'14', 'd':'145', 'e':'15', 'f':'124',
    'g':'1245', 'h':'125', 'i':'24', 'j':'245', 'k':'13', 'l':'123',
    'm':'134', 'n':'1345', 'o':'135', 'p':'1234', 'q':'12345', 'r':'1235',
    's':'234', 't':'2345', 'u':'136', 'v':'1236', 'w':'2456',
    'x':'1346', 'y':'13456', 'z':'1356',
}
FINNISH_ADDITIONAL = {'å':'16', 'ä':'345', 'ö':'246'}
PRIMARY_SOURCES = [
    {'title':'World Braille Usage, third edition (2013)',
     'authors':'Perkins, International Council on English Braille, Library of Congress NLS',
     'url':'https://www.govinfo.gov/content/pkg/GOVPUB-LC19-PURL-gpo38772/pdf/GOVPUB-LC19-PURL-gpo38772.pdf',
     'accessed':'2026-10-10',
     'table_locations':{'finnish':'printed p42, zero-based PDF page57',
                        'english':'printed p175, zero-based PDF page190'},
     'supports':'Exact alphabet dot numbers; English alphabet same across English codes; '
                'Finnish uncontracted, standards set by Finnish Braille Authority.'},
    {'title':'Pistekirjoitusmerkistö, Finnish Braille Authority',
     'url':'https://www.pistekirjoitus.fi/pistekirjoitus/pistekirjoitusmerkisto/',
     'accessed':'2026-10-10',
     'supports':'Dots1,2,3 top-to-bottom left; dots4,5,6 top-to-bottom right; six-dot cell.'},
    {'title':'UEB Committee2 report January2004, ICEB, AppendixG',
     'url':'https://iceb.org/c2r0401-html/', 'accessed':'2026-10-10',
     'supports':'No-dot cell is space; letter-only grade1 interpretation distinguished from contraction usage.'},
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def metadata(path, raw):
    normalized = raw.decode('utf8').replace('\r\n','\n').replace('\r','\n').encode('utf8')
    return {'path':str(path), 'bytes':len(raw), 'sha256':sha(raw),
            'normalized_utf8_lf_sha256':sha(normalized)}


def dot_mask(dots):
    return sum(1 << (int(d)-1) for d in dots)


def tables():
    return {lang:{dot_mask(d):letter for letter,d in letters.items()} | {0:' '}
            for lang,letters in [('english',LETTER_DOTS),
                                 ('finnish',LETTER_DOTS | FINNISH_ADDITIONAL)]}


def menu():
    return [{'mirror_columns':mirror, 'clockwise_quarter_turns':turn,
             'row_offset':row, 'column_offset':column, 'dot_polarity':polarity,
             'block_reading':reading}
            for mirror in [False,True] for turn in range(4)
            for row in range(3) for column in range(2)
            for polarity in ['centre_dot','noncentre_dot']
            for reading in ['forward','reverse']]


def reconstruct(packet, permutation, header=HEADER):
    output = []
    for name,m in packet['messages'].items():
        height,width = len(m['rows']),max(map(len,m['rows']))
        grid = [[None]*width for _ in range(height)]
        occupied = set()
        for j,t in enumerate(m['trigrams']):
            assert t['index'] == j and t['value'] == m['values'][j]
            value = permutation[t['value']]
            digits = [value//25,(value//5)%5,value%5]
            original = t['value']
            assert t['digits'] == [original//25,(original//5)%5,original%5]
            for (r,c),d in zip(t['coordinates'],digits):
                assert (r,c) not in occupied
                occupied.add((r,c))
                if j >= header:
                    grid[r][c] = d
        assert len(occupied) == sum(map(len,m['rows']))
        output.append((name,grid))
    return output


def transform(grid, mirror, turns):
    a = [list(reversed(row)) if mirror else row.copy() for row in grid]
    for _ in range(turns):
        a = [list(row) for row in zip(*a[::-1])]
    return a


def block_lines(grid, row_offset, column_offset, polarity):
    height,width = len(grid),len(grid[0])
    out = []
    unknown = 0
    for r in range(row_offset,height-2,3):
        line = []
        for c in range(column_offset,width-1,2):
            dots = [grid[r+dr][c+dc] for dc in range(2) for dr in range(3)]
            if any(d is None for d in dots):
                line.append(None)
                unknown += 1
            else:
                bits = [int(d == 0) for d in dots]
                if polarity == 'noncentre_dot':
                    bits = [1-b for b in bits]
                line.append(sum(bit << j for j,bit in enumerate(bits)))
        if line:
            out.append(line)
    return out,unknown


def decode_stats(lines, alphabet, reverse):
    decoded = []
    counts = Counter({'known_blocks':0, 'letters':0, 'blank_blocks':0, 'invalid_blocks':0})
    for line in lines:
        text = []
        for code in line[::-1] if reverse else line:
            if code is None:
                text.append('|')  # Unscored context break, never a zero cell.
                continue
            counts['known_blocks'] += 1
            letter = alphabet.get(code,'?')
            text.append(letter)
            if letter == '?':counts['invalid_blocks'] += 1
            elif letter == ' ':counts['blank_blocks'] += 1
            else:counts['letters'] += 1
        decoded.append(''.join(text))
    counts['scored_nonblank_blocks'] = counts['letters']+counts['invalid_blocks']
    counts['valid_blocks'] = counts['letters']+counts['blank_blocks']
    return decoded,dict(counts)


def score_body(decoded, unigram, bigram, ascii_letters):
    total,n = 0.0,0
    for line in decoded:
        previous = None
        for char in line:
            if char in ('|',' '):
                previous = None
                continue
            n += 1
            folded = ascii_letters(char)
            if len(folded) != 1:
                total += math.log(1e-6)
                previous = None
            else:
                total += unigram[folded] if previous is None else bigram[(previous,folded)]
                previous = folded
    return total/n if n >= MIN_SCORED_PER_BODY else None


def evaluate(grids, models, model_definitions, alphabets, keep=False):
    transformed = {(mirror,turn):[(name,transform(grid,mirror,turn)) for name,grid in grids]
                   for mirror in [False,True] for turn in range(4)}
    cached = {}
    for mirror in [False,True]:
        for turn in range(4):
            for row in range(3):
                for column in range(2):
                    for polarity in ['centre_dot','noncentre_dot']:
                        cached[(mirror,turn,row,column,polarity)] = [
                            (name,*block_lines(grid,row,column,polarity))
                            for name,grid in transformed[(mirror,turn)]]
    primary = (-float('inf'),None)
    letter_density = (-float('inf'),None)
    valid_density = (-float('inf'),None)
    saved = []
    for setting in menu():
        key = tuple(setting[x] for x in ('mirror_columns','clockwise_quarter_turns',
                                        'row_offset','column_offset','dot_polarity'))
        for lang,alphabet in alphabets.items():
            rows,decoded_texts,body_scores = [],[],[]
            unigram,bigram,_ = models[lang]
            for name,lines,unknown in cached[key]:
                decoded,counts = decode_stats(lines,alphabet,setting['block_reading']=='reverse')
                value = score_body(decoded,unigram,bigram,model_definitions.ascii_letters)
                rows.append({'name':name, **counts, 'unknown_blocks_omitted':unknown,
                             'decoded_block_lines':decoded, 'language_score':value})
                decoded_texts.append(decoded)
                body_scores.append(value)
            total_known = sum(row['known_blocks'] for row in rows)
            total_letters = sum(row['letters'] for row in rows)
            total_valid = sum(row['valid_blocks'] for row in rows)
            # Density diagnostics use equal-body weighting, matching the primary.
            letter_fraction = statistics.fmean(row['letters']/row['known_blocks'] for row in rows)
            valid_fraction = statistics.fmean(row['valid_blocks']/row['known_blocks'] for row in rows)
            value = None if any(v is None for v in body_scores) else statistics.fmean(body_scores)
            detail = setting | {'alphabet_and_corpus':lang, 'known_blocks':total_known,
                                'letters':total_letters, 'valid_blocks':total_valid,
                                'blank_blocks':sum(row['blank_blocks'] for row in rows),
                                'invalid_blocks':sum(row['invalid_blocks'] for row in rows),
                                'scored_nonblank_blocks':sum(row['scored_nonblank_blocks'] for row in rows),
                                'mean_body_letter_fraction':letter_fraction,
                                'mean_body_valid_fraction':valid_fraction,
                                'language_score':value}
            if value is not None and value > primary[0]:
                primary = (value,detail | {'bodies':rows})
            if letter_fraction > letter_density[0]:
                letter_density = (letter_fraction,detail)
            if valid_fraction > valid_density[0]:
                valid_density = (valid_fraction,detail)
            if keep:saved.append(detail)
    return primary,letter_density,valid_density,saved


def sanity(packet, alphabets):
    for lang,alphabet in alphabets.items():
        for mask,char in alphabet.items():
            grid = [[0 if mask & (1 << (r+3*c)) else 1 for c in range(2)] for r in range(3)]
            lines,unknown = block_lines(grid,0,0,'centre_dot')
            assert unknown == 0 and lines == [[mask]]
            assert decode_stats(lines,alphabet,False)[0] == [char]
            assert block_lines(grid,0,0,'noncentre_dot')[0] == [[63-mask]]
    a = [[0,1],[1,1],[1,1]]
    assert block_lines(transform(a,True,0),0,0,'centre_dot')[0] == [[8]]
    assert block_lines(transform(a,True,2),0,0,'centre_dot')[0] == [[4]]
    assert block_lines(transform(a,False,2),0,0,'centre_dot')[0] == [[32]]
    a[0][0] = None
    assert block_lines(a,0,0,'centre_dot') == ([[None]],1)
    unknown_text,stats = decode_stats([[1,None,3]],alphabets['english'],False)
    assert unknown_text == ['a|b'] and stats['known_blocks'] == 2
    for name,grid in reconstruct(packet,list(range(83)),0):
        original = packet['messages'][name]['rows']
        assert [row[:len(before)] for row,before in zip(grid,original)] == original
        assert transform(grid,False,4) == grid
        marker = [list(range(3)),list(range(3,6))]
        assert len({json.dumps(transform(marker,mirror,k)) for mirror in [False,True] for k in range(4)}) == 8
    return {'all_English26_Finnish29_and_blank_roundtrip':True,
            'all_masks_polarity_complement_63_minus_mask':True,
            'single_dot_horizontal_vertical_180_masks':[8,4,32],
            'unknown_block_omits_token_breaks_context':True,
            'identity_all_cells_and_four_rotations':True, 'eight_D4_transforms':True,
            'scope':'parser/geometry controls only; no recovery gate or independent validation'}


def diagnostic(actual, nulls):
    exceed = sum(value >= actual for value in nulls)
    return {'actual':actual, 'null_exceedances':exceed, 'p_add_one':(1+exceed)/(1+len(nulls)),
            'null_mean':statistics.fmean(nulls), 'null_maximum':max(nulls), 'null_maxima':nulls}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',action='store_true')
    ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--seed',type=int,default=SEED)
    ap.add_argument('--context-root',type=Path,default=CONTEXT_ROOT)
    args = ap.parse_args()
    if not args.run:ap.error('actual execution requires --run')
    if args.nulls != 199:ap.error('fixed Tier1 starter uses exactly199 matched nulls')
    start = time.monotonic()
    work = Path(__file__).resolve().parents[1]
    root = args.context_root
    paths = {'messages':work/'data/derived/messages.json',
             'research_map':root/'data/research-map.json', 'ideas':root/'notes/IDEAS.md',
             'A01_language_definitions':root/'scripts/tier1_morse.py',
             'english_corpus':work/'data/reference_texts/kalevala_english_pg5186.txt',
             'finnish_corpus':work/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    raw = {key:path.read_bytes() for key,path in paths.items()}
    packet = json.loads(raw['messages'])
    assert len(packet['messages']) == 9
    assert set(v for m in packet['messages'].values() for v in m['values']) == set(range(83))
    spec = importlib.util.spec_from_file_location('braille_A01_language_definitions',paths['A01_language_definitions'])
    model_definitions = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model_definitions)
    models = {lang:model_definitions.language_model(raw[lang+'_corpus'].decode('utf8'))
              for lang in ('english','finnish')}
    alphabets = tables()
    checks = sanity(packet,alphabets)
    identity = list(range(83))
    primary,letters,valid,settings = evaluate(reconstruct(packet,identity),models,model_definitions,alphabets,True)
    if primary[1] is None:raise ValueError('no primary setting meets fixed per-body scored-token floor')
    null_primary,null_letters,null_valid = [],[],[]
    rng = random.Random(args.seed)
    perm_hash = hashlib.sha256()
    for no in range(args.nulls):
        perm = identity.copy()
        rng.shuffle(perm)
        perm_hash.update(bytes(perm))
        p,l,v,_ = evaluate(reconstruct(packet,perm),models,model_definitions,alphabets)
        if p[1] is None:raise ValueError('null has no eligible primary setting')
        null_primary.append(p[0]);null_letters.append(l[0]);null_valid.append(v[0])
        if (no+1) % 50 == 0:print(f'null {no+1}/{args.nulls}',flush=True)
    primary_result = diagnostic(primary[0],null_primary)
    primary_result['winner'] = primary[1]
    letter_result = diagnostic(letters[0],null_letters)
    letter_result['winner'] = letters[1]
    valid_result = diagnostic(valid[0],null_valid)
    valid_result['winner'] = valid[1]
    status = 'SIGNAL' if primary_result['p_add_one'] <= .01 else 'NOTHING'
    bank = {'geometry_settings':len(menu()), 'alphabet_corpus_pairs':2,
            'language_score_settings':len(menu())*2, 'settings':menu(),
            'block': 'six-dot canonical 2 columns x 3 rows; bit index=r+3c; dots 1,2,3 left and 4,5,6 right',
            'grid_transform': 'mirror original rectangle columns if selected, then0..3 clockwise quarter-turns; '
                              '90/270 degrees include original 3 columns x 2 rows grouping',
            'alignment': 'row offset 0..2 and column offset 0..1 of transformed rectangle; stride 3 rows/2 columns',
            'traversal': 'block rows top-to-bottom, blocks left-to-right; reverse option reverses each block row '
                         'without reversing dot numbering; context resets at every block row',
            'header': 'first 16 canonical physical trigrams/48 cells marked unknown before grid transforms',
            'unknown': 'ragged cells outside original rows and suppressed header cells remain None; any block '
                       'touching one is omitted and breaks context; bounding-edge incomplete blocks omitted; no zero padding',
            'alphabet': {'english':LETTER_DOTS, 'finnish':LETTER_DOTS | FINNISH_ADDITIONAL, 'blank':'no dots'},
            'minimum_scored_nonblank_tokens_per_body':MIN_SCORED_PER_BODY,
            'score': 'A01 unchanged add-0.5 unigram/conditional-bigram model on ASCII-folded a-z from exact named corpora. '
                     'Every complete known nonblank cell scored; invalid cell log(1e-6) and context reset; blank space '
                     'unscored/context reset; Finnish å/ä/ö folded a/a/o; mean log score per message then equal nine-body mean.',
            'primary': 'maximum language score across entire 384-setting menu; same maximum reapplied in every null',
            'density_diagnostics': 'max mean-body letter/known-block fraction and (letter+blank)/known-block fraction '
                                   'over entire 192-geometry x 2-alphabet menu; density alone cannot promote SIGNAL'}
    map_data = json.loads(raw['research_map'])
    nodes = map_data['nodes']
    nodes = list(nodes.values()) if isinstance(nodes,dict) else nodes
    braille_hits = [node['id'] for node in nodes if 'braille' in json.dumps(node).lower()]
    bacon = [{'id':n['id'],'rule':n['rule'],'limits':n.get('limits')} for n in nodes
             if n['id'] in ('bacon-orientation','bacon-common-framing','bacon-independent-framings')]
    inputs = {key:metadata(paths[key],value) for key,value in raw.items()}
    inputs.update({'script':metadata(Path(__file__),Path(__file__).read_bytes()),
                   'primary_table_sources':PRIMARY_SOURCES, 'menu':bank,
                   'seed':args.seed, 'nulls':args.nulls,
                   'null_permutations_concatenated_bytes_sha256':perm_hash.hexdigest(),
                   'allowlist':[str(path) for path in paths.values()]+[str(Path(__file__))],
                   'owned_paths':['scripts/tier1_braille.py','results/tier1_braille_20261010/INPUTS.json',
                                  'results/tier1_braille_20261010/RESULT.json'],
                   'null_rule':'one uniform common permutation 0..82 shared across all nine messages and every setting; '
                               'reconstruct physical trigrams with leading zero retained; then same header unknowns, '
                               'geometry, dot classifier, alphabets, language corpora and full-menu maxima',
                   'decision':'Tier 1 SIGNAL only if primary full-menu empirical add-one p<=.01; otherwise NOTHING '
                              'for literal menu tested; density is diagnostic',
                   'dependency':'Python standard library only', 'generated_manifest':[],
                   'regenerate':f'python scripts/tier1_braille.py --run --nulls 199 --seed {args.seed}'})
    result = {'tier':1,'date':'2026-10-10','idea':'A12','status':status,
              'primary_language':primary_result,'letter_density_diagnostic':letter_result,
              'letter_or_blank_density_diagnostic':valid_result,
              'mapping_settings':len(menu()),'alphabet_corpus_settings':2,
              'body_cells_after_header':sum(sum(d is not None for row in g for d in row) for _,g in reconstruct(packet,identity)),
              'sanity_checks':checks,
              'top_language_settings':sorted([x for x in settings if x['language_score'] is not None],
                                              key=lambda x:x['language_score'],reverse=True)[:12],
              'ineligible_actual_language_settings':sum(x['language_score'] is None for x in settings),
              'duplicate_check':{'root_map_braille_nodes':braille_hits,'Bacon_scope':bacon,
                                  'distinction':'six spatial dot cells in physical 2x3/3x2 blocks and language '
                                                'scoring; no fixed five-bit canonical Bacon membership repeat'},
              'elapsed_seconds':time.monotonic()-start,
              'limitations':[
                  'All nine messages exposed; exploratory, no blind or held-out claim.',
                  'Literal alphabets only; no grade 2 contractions, numeric/capital state, punctuation decoder '
                  'or Braille music notation. Nonletter known cells receive fixed invalid penalty.',
                  'Finnish extra letters verified but scored through existing ASCII-folded corpus model; '
                  'no discrimination of å/ä from a or ö from o in language probabilities.',
                  'Header/ragged unknowns prevent readable blocks; omitted geometry identical in each null. '
                  'No compressed rows, artificial adjacency or zero-padded letters.',
                  'Dot density bias from centre/noncentre and base-5 label 0..82 range can yield many valid '
                  'letters/blanks. The common-label physical reconstruction null preserves the range and frame '
                  'artifact; raw letter density alone is not evidence of language.',
                  'Every setting shared across all nine bodies; minimum 10 scored cells per body. '
                  'Maximum selected across 384 settings also selected in all 199 nulls.',
                  'NOTHING applies only to the finite literal physical-grid menu, not all Braille carriers.',
              ]}
    out = work/'results/tier1_braille_20261010'
    out.mkdir(parents=True,exist_ok=True)
    for filename,data in [('INPUTS.json',inputs),('RESULT.json',result)]:
        (out/filename).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'idea':'A12','status':status,'score':primary[0],
                      'exceedances':primary_result['null_exceedances'],
                      'p_add_one':primary_result['p_add_one'],
                      'letter_density_p':letter_result['p_add_one'],
                      'valid_density_p':valid_result['p_add_one'],
                      'elapsed_seconds':result['elapsed_seconds']}),flush=True)


if __name__ == '__main__':
    main()
