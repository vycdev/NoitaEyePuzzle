"""One literal first-occurrence Kalevala running key; no source/offset search.

Fixture and source preparation precede any Eye numerical input access. Numeric
wire roundtrips retain q=0 UNKNOWN events. The first observed label is metadata,
not plaintext. No fetched code, model fitting, language scoring or nulls.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import unicodedata

FAMILY = 'Kalevala-first-whole-word-running-key/nonzero82-cyclic83'
PUNCT = '.,:;!?\'-"()/='
P = ''.join(sorted(set(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö' + PUNCT)))
assert len(P) == 82 and len(set(P)) == 82
PIN_HELPER = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PIN_PACKET = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
BOOKS = [
    ('FI7000', 'data/reference_texts/kalevala_finnish_pg7000.txt', 658382, '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
    ('EN5186', 'data/reference_texts/kalevala_english_pg5186.txt', 870311, 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
]
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json', 'notes/DEV_STATEMENTS.md']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path, relative=None):
    data = path.read_bytes()
    return dict(path=relative or str(path), bytes=len(data), sha256=sha(data))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def normalized_source(raw):
    upper = unicodedata.normalize('NFC', raw).upper()
    unsupported = {}
    chars = []
    for ch in upper:
        if ch in P:
            chars.append(ch)
        else:
            unsupported[f'U+{ord(ch):04X}'] = unsupported.get(f'U+{ord(ch):04X}', 0) + 1
            chars.append(' ')
    before_collapse = ''.join(chars)
    result = re.sub(r'\s+', ' ', before_collapse).strip()
    return result, dict(nfc_upper_characters=len(upper), unsupported_characters=sum(unsupported.values()),
                        unsupported_by_codepoint=unsupported,
                        pre_collapse_characters=len(before_collapse), normalized_characters=len(result),
                        collapsed_or_stripped_characters=len(before_collapse)-len(result),
                        normalized_utf8_bytes=len(result.encode('utf-8')), normalized_sha256=sha(result.encode('utf-8')))


def gutenberg_body(text):
    # Exactly one literal START/END line pair. Internal titles/prefaces remain.
    def marks(kind):
        return list(re.finditer(r'^\*\*\* ' + kind + r' OF (?:THE|THIS) PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    starts, ends = marks('START'), marks('END')
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError('Expected exactly one ordered Gutenberg START/END marker pair')
    body = text[starts[0].end():ends[0].start()]
    return body, dict(start_marker=starts[0].group(), end_marker=ends[0].group(),
                      start_marker_count=1, end_marker_count=1,
                      raw_body_character_range=[starts[0].end(), ends[0].start()], raw_body_characters=len(body),
                      raw_body_utf8_sha256=sha(body.encode('utf-8')))


def first_anchor(book, word):
    m = re.search(r'(?<!\w)' + re.escape(word) + r'(?!\w)', book)
    return None if m is None else m.start()


def load_helpers(root):
    path = root / 'scripts/tier1_keyword_autokey.py'
    assert sha(path.read_bytes()) == PIN_HELPER
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('alphabet', 'invert')]
    assert {n.name for n in nodes} == {'alphabet', 'invert'} and all(not n.decorator_list for n in nodes)
    ns = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path) + ':guarded-two-functions', 'exec'), ns)
    return ns['alphabet'], ns['invert']


def encode(indices, sigma, rank, seed, key_indices):
    prev = seed
    out = []
    for p, k in zip(indices, key_indices, strict=True):
        q = 0 if p is None else 1 + ((p + k) % 82)
        prev = sigma[(rank[prev] + q) % 83]
        out.append(prev)
    return out


def decode(cipher, rank, key_indices):
    assert len(key_indices) == max(0, len(cipher)-1)
    if not cipher:
        return [], []
    prev = cipher[0]
    plain, steps = [], []
    for c, k in zip(cipher[1:], key_indices, strict=True):
        q = (rank[c] - rank[prev]) % 83
        plain.append(None if q == 0 else ((q - 1 - k) % 82))
        steps.append(q)
        prev = c
    return plain, steps


def render(indices):
    # This marker cannot be confused with the literal printable question mark.
    return ''.join('[UNKNOWN:q0]' if p is None else P[p] for p in indices)


def fixtures(alphabet, invert):
    assert len(PUNCT) == 13
    example = 'prefix\n*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\nTitle\nNOITAAN NOITA/noita KÄÄRME\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***\nsuffix'
    body, marker = gutenberg_body(example)
    text, norm = normalized_source(body)
    assert text == 'TITLE NOITAAN NOITA/NOITA KÄÄRME'
    assert first_anchor(text, 'NOITA') == 14
    assert first_anchor(text, 'NOIT') is None
    assert text[first_anchor(text, 'NOITA'):].startswith('NOITA/')
    assert first_anchor('ÖNOITA NOITA_ NOITA NOITA', 'NOITA') == 14
    try:
        gutenberg_body(example.replace('Title', '*** START OF THE PROJECT GUTENBERG EBOOK OTHER ***'))
        raise AssertionError('Multiple marker pair not rejected')
    except ValueError:
        pass
    sigma = alphabet('LUMIKKI', 'numeric_mixed')
    rank = invert(sigma)
    exhaustive = 0
    for old in range(83):
        for p in range(82):
            k = (old*11 + p*7) % 82
            wire = encode([p], sigma, rank, old, [k])
            assert wire[0] != old
            plain, q = decode([old] + wire, rank, [k])
            # Independent literal candidate enumeration, using list.index.
            choices = [x for x in range(82) if sigma[(sigma.index(old) + 1 + ((x+k) % 82)) % 83] == wire[0]]
            assert choices == [p] and plain == [p] and 1 <= q[0] <= 82
            exhaustive += 1
    message = 'HEADER STATE123KALEVALA ON KAUNIS. Noita! ÅÄÖ 123'
    idx = [P.index(ch) for ch in message]
    book, _ = normalized_source('LOUHI KALEVALA SAMPO TARINA ' * 4)
    off = first_anchor(book, 'KALEVALA')
    ks = [P.index(ch) for ch in book[off:off+len(idx)]]
    wire = [sigma[7]] + encode(idx, sigma, rank, sigma[7], ks)
    decoded, _ = decode(wire, rank, ks)
    assert decoded == idx
    assert wire == [sigma[7]] + encode(decoded, sigma, rank, wire[0], ks)
    assert encode(decoded[15:], sigma, rank, wire[15], ks[15:]) == wire[16:]
    assert render(decoded[15:]) == message[15:]
    assert wire == [sigma[7]] + encode(idx, sigma, rank, sigma[7], ks)  # same reset
    unknown, _ = decode([sigma[7], sigma[7], wire[1]], rank, ks[:2])
    assert unknown[0] is None and len(unknown) == 2
    assert [sigma[7]] + encode(unknown, sigma, rank, sigma[7], ks[:2]) == [sigma[7], sigma[7], wire[1]]
    assert decode([], rank, []) == ([], [])
    assert decode([sigma[7]], rank, []) == ([], [])
    assert len(book[-2:]) < len(idx)  # no wrap when insufficient capacity
    return dict(status='PASS', before_eye_access=True, exhaustive_single_step_cases=exhaustive,
                independent_oracle='Enumerate all82 plaintext values using sigma.index; exactly one candidate.',
                checks=['single ordered marker pair', 'retained internal title', 'NFC uppercase unsupported SPACE/collapse',
                        'Unicode whole-word first anchor including word', '82 distinct inventory',
                        'known supplied-key roundtrip', 'no adjacent repeat', 'shared reset',
                        'carried header clock/body equality', 'full and suffix numeric reencryption',
                        'q0 UNKNOWN slot/wire preservation', 'empty/singleton', 'short suffix has no wrap'],
                known_plaintext=message, known_seed=wire[0], known_full_cipher=wire,
                normalized_source_fixture=text, normalized_fixture_sha256=norm['normalized_sha256'])


def prepare(root, out, alphabet, invert):
    proof = fixtures(alphabet, invert)
    write_json(out/'generated/FIXTURES.json', proof)
    manifest_path = root/'data/reference_texts/kalevala_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    packet_path = root/'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
    assert sha(packet_path.read_bytes()) == PIN_PACKET
    packet = json.loads(packet_path.read_text(encoding='utf-8-sig'))
    starters = [row for row in packet['keys'] if any(o.get('kind') == 'explicit_user_starter' for o in row['origins'])]
    starters.sort(key=lambda r: min(o['ordinal'] for o in r['origins'] if o.get('kind') == 'explicit_user_starter'))
    assert len(starters) == 8
    books, sources, anchors = {}, [], []
    for edition, rel, size, pin in BOOKS:
        path = root/rel
        data = path.read_bytes()
        assert len(data) == size and sha(data) == pin
        body, marker = gutenberg_body(data.decode('utf-8-sig'))
        book, normalization = normalized_source(body)
        books[edition] = book
        entry = next(x for x in manifest if x['path'] == rel)
        assert entry['sha256'] == pin and entry['size_bytes'] == size
        sources.append(dict(edition=edition, input=receipt(path, rel), source_url=entry['url'],
                            author_selected_source_established=False, markers=marker, normalization=normalization))
        for key in starters:
            word = key['normalized']
            assert word == unicodedata.normalize('NFC', word).upper()
            offset = first_anchor(book, word)
            anchors.append(dict(case_id=f'{edition}:{key["id"]}', edition=edition,
                                old_key_id=key['id'], literal_keyword=key['literal'], normalized_keyword=word,
                                offset=offset, suffix_characters=0 if offset is None else len(book)-offset,
                                anchor_context=None if offset is None else book[max(0, offset-35):offset+75],
                                prefix_160=None if offset is None else book[offset:offset+160]))
    write_json(out/'generated/SOURCE_ANCHORS.json', dict(books=sources, anchors=anchors))
    docs = [receipt(root/x, x) for x in DOCS]
    docs_text = (root/'notes/IDEAS.md').read_text(encoding='utf-8-sig')
    duplicate = [dict(line=i, text=line) for i, line in enumerate(docs_text.splitlines(), 1)
                 if ('running key' in line.lower() or 'running-key' in line.lower() or '| A58 |' in line)]
    inputs = dict(family=FAMILY, tier=1, date='2026-10-10', independent_keys=2,
                  independent_key_explanation='One literal word plus a fixed book edition; not a rank1 key derivation.',
                  input_allowlist=DOCS+['scripts/tier1_keyword_autokey.py','data/derived/messages.json',
                                       'results/tier1_keyword_autokey_20261010/generated/KEYS.json',
                                       'data/reference_texts/kalevala_manifest.json']+[x[1] for x in BOOKS],
                  docs=docs, guarded_helper=receipt(root/'scripts/tier1_keyword_autokey.py','scripts/tier1_keyword_autokey.py'),
                  helper_functions=['alphabet','invert'], key_packet=receipt(packet_path,'results/tier1_keyword_autokey_20261010/generated/KEYS.json'),
                  source_manifest=receipt(manifest_path,'data/reference_texts/kalevala_manifest.json'), books=sources,
                  inventory=P, inventory_order='increasing Unicode codepoint', inventory_sha256=sha(P.encode('utf-8')),
                  rule=dict(label_alphabet="alphabet(normalized_keyword,'numeric_mixed') only", source='one Gutenberg START/END pair; retain internal title/preface',
                            normalization='NFC then uppercase; unsupported characters become SPACE; collapse whitespace and strip',
                            anchor='first Unicode (?<!\\w)keyword(?!\\w), including keyword; no spelling/offset/occurrence/edition alternatives or wrap',
                            first_label='c0 seed metadata, not plaintext; t=0 belongs c1',
                            inverse='q=(R(c)-R(previous)) mod83; q0 UNKNOWN; p=(q-1-k_t) mod82',
                            forward='c=sigma[(R(previous)+1+((p+k_t) mod82)) mod83]',
                            source_clock='reset same anchor each original message; decode c1..c15 header, render c16 onward; body starts source offset+15',
                            unknown='q0 explicit UNKNOWN; wire event leaves state unchanged; not repaired or deleted'),
                  menu=dict(words=8, editions=2, candidates=16, label_orders=1, frames='full forward with carried body16',
                            source_capacity='missing whole-word anchor or suffix shorter than max message transitions => unexecuted UNCLEAR',
                            inspection='ALL executed full nine-message body sets; no scoring, null, p-value, optimization or selection'),
                  duplicate_evidence=duplicate, distinction='A58 straight F83 key addition differs from nonzero 1+((p+k) mod82) accumulated mod83; stationary plaintext-window matching is not running-key decryption.',
                  implementation_fixtures=proof,
                  compatibility=dict(no_adjacent_repeats='every ordinary step1..82 modulo83',
                                     isomorphism='Requires identical source clock/phase and plaintext index book; varying word/edition is not automatic isomorphism.',
                                     limits='No automatic explanation of all observed Eye isomorphs, flatness or mod101; source corpus not established as author selected.'),
                  privacy='No private fixture, other raw/results/scratch/truth, source/game execution, run_all.py or network. Public all-nine inputs already known; not blind.')
    write_json(out/'INPUTS.json', inputs)
    return books, starters, anchors, inputs


def generated_manifest(out):
    names=['FIXTURES.json','SOURCE_ANCHORS.json','KEY_PREFIXES.json','CASE_COUNTS.json','TRANSCRIPTS.json','TRANSCRIPTS.txt']
    if (out/'generated/INSPECTION.json').exists():
        names.append('INSPECTION.json')
    return [receipt(out/'generated'/n, 'generated/'+n) for n in names if (out/'generated'/n).exists()]


def write_rows(out, result):
    lines=['# Kalevala first-occurrence running-key literal rows', '',
           'One supplied word plus one fixed edition: rank2. Each executed row has one numeric-mixed alphabet and one carried-header framing.', '',
           '| Family / key | Edition | Anchor | Executed | Frames / valid | Inspected bodies | Status / exact scope |',
           '| --- | --- | ---: | --- | --- | ---: | --- |']
    for r in result['rows']:
        anchor='missing' if r['source_offset'] is None else str(r['source_offset'])
        lines.append('| running-key / '+r['normalized_keyword']+' ('+r['old_key_id']+') | '+r['edition']+' | '+anchor+
                     ' | '+str(r['executed'])+' | '+str(r['message_frames'])+' / '+str(r['all_valid_frames'])+
                     ' | '+str(r['inspected_bodies'])+' | '+r['status']+': '+r['reason']+' |')
    lines += ['', 'No source offsets/spellings were searched after decoding. Missing anchors are source-capacity UNCLEAR rows, not cipher failures.',
              'Numeric seed metadata and every invalid/reserved slot remain explicit. Complete82 validity is expected; readable passages are the criterion.']
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def finalize(out, verdict, expected_hash, root):
    assert verdict == 'NOTHING' and expected_hash
    path=out/'generated/TRANSCRIPTS.txt'
    assert sha(path.read_bytes()) == expected_hash, 'Manual inspection can only be restored for the exact inspected bytes'
    result=json.loads((out/'RESULT.json').read_text(encoding='utf-8'))
    result['status']='NOTHING' if result['unexecuted_pairs']==0 else 'NOTHING executed / UNCLEAR source-capacity rows'
    result['reason']='All executed body outputs read literally; no substantive coherent Finnish or English.'
    result['inspection_bodies']=result['executed_message_frames']
    result['coherent_passages']=0
    for r in result['rows']:
        if r['executed']:
            r['status']='NOTHING'
            r['inspected_bodies']=r['message_frames']
            r['reason']='all9 body outputs inspected; no coherent passage under fixed rule'
    inspection=dict(status='NOTHING', method='Literal human inspection of ALL executed body strings; no scoring or selection.',
                    transcript=receipt(path,'generated/TRANSCRIPTS.txt'), bodies_read=result['inspection_bodies'],
                    executed_pairs=result['executed_pairs'], coherent_passages=0,
                    punctuation_case_unknowns='exact transcript text preserved; no dropping positions or guessed boundaries',
                    regeneration='Manual verdict restored only after an exact inspected-transcript SHA match; not an automatic readability classifier.')
    write_json(out/'generated/INSPECTION.json',inspection)
    write_json(out/'generated/CASE_COUNTS.json',result['rows'])
    write_rows(out,result)
    inputs=json.loads((out/'INPUTS.json').read_text(encoding='utf-8'))
    inputs['script']=receipt(Path(__file__).resolve(),'scripts/tier1_kalevala_running_key.py')
    inputs['generated_manifest']=generated_manifest(out)
    inputs['regenerate']='python scripts/tier1_kalevala_running_key.py --root . --out results/tier1_kalevala_running_key_20261010 --readability-result NOTHING --expected-transcript-sha '+expected_hash
    result['generated_manifest']=inputs['generated_manifest']
    result['script']=inputs['script']
    result['regenerate']=inputs['regenerate']
    result['inspection']=inspection
    write_json(out/'INPUTS.json',inputs)
    write_json(out/'RESULT.json',result)
    print(json.dumps(dict(final_status=result['status'],executed_pairs=result['executed_pairs'],unexecuted_pairs=result['unexecuted_pairs'],bodies_read=result['inspection_bodies'],coherent_passages=0)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parents[1]/'results/tier1_kalevala_running_key_20261010')
    parser.add_argument('--prepare-only', action='store_true')
    parser.add_argument('--readability-result', choices=['NOTHING'])
    parser.add_argument('--expected-transcript-sha')
    parser.add_argument('--finalize-inspection', action='store_true')
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    if args.finalize_inspection:
        finalize(out, args.readability_result, args.expected_transcript_sha, root)
        return
    alphabet, invert = load_helpers(root)
    books, starters, anchors, inputs = prepare(root, out, alphabet, invert)
    if args.prepare_only:
        print(json.dumps(dict(fixtures='PASS', prepared_candidate_rows=16, present_anchors=sum(x['offset'] is not None for x in anchors), eye_access=False)))
        return
    # The source and oracle fixtures above finish before this first Eye file read.
    messages_path = root/'data/derived/messages.json'
    payload = json.loads(messages_path.read_text(encoding='utf-8-sig'))
    assert isinstance(payload, dict) and isinstance(payload['messages'], dict)
    messages = {name: item['values'] for name, item in payload['messages'].items()}
    assert len(messages) == 9 and all(all(type(c) is int for c in x) for x in messages.values())
    assert sorted({c for x in messages.values() for c in x}) == list(range(83))
    assert all(len(x) >= 16 for x in messages.values())
    assert all(all(a != b for a, b in zip(x, x[1:])) for x in messages.values())
    lengths = {name: len(x) for name, x in messages.items()}
    required = max(lengths.values()) - 1
    rows, transcripts, prefixes = [], [], []
    text_lines = ['ALL EXECUTED BODY OUTPUTS - original case, punctuation and UNKNOWN slots retained',
                  'c0 is seed metadata; c1..c15 consumed; c16 onward rendered with source t>=15.']
    full_pass = body_pass = unknown_total = slots = 0
    for anchor in anchors:
        row = dict(case_id=anchor['case_id'], family=FAMILY, old_key_id=anchor['old_key_id'],
                   edition=anchor['edition'], literal_keyword=anchor['literal_keyword'],
                   normalized_keyword=anchor['normalized_keyword'], independent_keys=2,
                   source_offset=anchor['offset'], source_suffix_characters=anchor['suffix_characters'],
                   source_required_characters=required, executed=False, message_frames=0,
                   all_valid_frames=0, q0_unknown_slots=0, body_slots=0,
                   full_numeric_reencryptions=0, carried_body_numeric_reencryptions=0,
                   inspected_bodies=0, status='UNCLEAR')
        if anchor['offset'] is None:
            row['reason'] = 'first whole-word keyword occurrence missing in fixed normalized edition'
            rows.append(row)
            continue
        if anchor['suffix_characters'] < required:
            row['reason'] = 'fixed source suffix too short; no wrap or alternate occurrence'
            rows.append(row)
            continue
        word, edition = anchor['normalized_keyword'], anchor['edition']
        prefix = books[edition][anchor['offset']:anchor['offset']+required]
        ks = [P.index(ch) for ch in prefix]
        sigma = alphabet(word, 'numeric_mixed')
        rank = invert(sigma)
        prefixes.append(dict(case_id=row['case_id'], normalized_source_offset=anchor['offset'],
                             prefix=prefix, index_book=ks, prefix_sha256=sha(prefix.encode('utf-8')),
                             sigma=sigma, source_clock='t0=>c1; same anchor each message; body source offset+15'))
        row.update(executed=True, reason='candidate decoded; every body awaits literal human inspection')
        case = dict(case_id=row['case_id'], edition=edition, normalized_keyword=word,
                    normalized_source_offset=anchor['offset'], messages=[])
        text_lines.append('')
        text_lines.append('CASE ' + row['case_id'] + ' | ' + word + ' | first offset ' + str(anchor['offset']))
        for name, wire in messages.items():
            key = ks[:len(wire)-1]
            plain, steps = decode(wire, rank, key)
            regenerated = [wire[0]] + encode(plain, sigma, rank, wire[0], key)
            body_regenerated = encode(plain[15:], sigma, rank, wire[15], key[15:])
            assert regenerated == wire
            assert body_regenerated == wire[16:]
            full_pass += 1
            body_pass += 1
            body = plain[15:]
            body_unknown = sum(p is None for p in body)
            count_unknown = sum(p is None for p in plain)
            slots += len(body)
            unknown_total += count_unknown
            row['message_frames'] += 1
            row['all_valid_frames'] += count_unknown == 0
            row['q0_unknown_slots'] += count_unknown
            row['body_slots'] += len(body)
            row['full_numeric_reencryptions'] += 1
            row['carried_body_numeric_reencryptions'] += 1
            case['messages'].append(dict(name=name, seed_metadata=wire[0], full_cipher_length=len(wire),
                                         decoded_transition_slots=len(plain), header_transition_slots=15,
                                         body_slots=len(body), full_q0_unknown_slots=count_unknown,
                                         body_q0_unknown_slots=body_unknown, header=render(plain[:15]), body=render(body),
                                         full_plain_indices=plain, full_steps=steps,
                                         full_numeric_reencryption=True, body_numeric_reencryption=True))
            text_lines.append(name + ' [' + str(len(body)) + ' slots]: ' + render(body))
        transcripts.append(case)
        rows.append(row)
    write_json(out/'generated/KEY_PREFIXES.json', prefixes)
    write_json(out/'generated/CASE_COUNTS.json', rows)
    write_json(out/'generated/TRANSCRIPTS.json', transcripts)
    (out/'generated/TRANSCRIPTS.txt').write_text('\n'.join(text_lines)+'\n', encoding='utf-8')
    inputs['script'] = receipt(Path(__file__).resolve(), 'scripts/tier1_kalevala_running_key.py')
    inputs['actual_input'] = receipt(messages_path, 'data/derived/messages.json')
    assert inputs['actual_input']['sha256'].startswith('b91075cf')
    inputs['actual_label_convention'] = 'values directly; identity support exactly0..82 asserted; no recoding'
    inputs['message_lengths'] = lengths
    inputs['generated_manifest'] = generated_manifest(out)
    inputs['dependencies'] = 'Python3 standard library only; guarded root helper alphabet/invert; no random seeds'
    inputs['regenerate'] = 'python scripts/tier1_kalevala_running_key.py --root . --out results/tier1_kalevala_running_key_20261010'
    write_json(out/'INPUTS.json', inputs)
    result = dict(family=FAMILY, tier=1, date='2026-10-10', status='UNCLEAR',
                  reason='numerical pass complete; literal body inspection pending',
                  candidate_words=8, candidate_editions=2, candidate_pairs=16,
                  executed_pairs=sum(x['executed'] for x in rows),
                  unexecuted_pairs=sum(not x['executed'] for x in rows),
                  source_missing_pairs=sum(x['source_offset'] is None for x in rows),
                  source_short_pairs=sum(x['source_offset'] is not None and not x['executed'] for x in rows),
                  executed_message_frames=full_pass, all_valid_frames=sum(x['all_valid_frames'] for x in rows),
                  q0_unknown_slots=unknown_total, body_slots=slots,
                  full_numeric_reencryptions=full_pass, carried_body_numeric_reencryptions=body_pass,
                  inspection_bodies=0, coherent_passages=None, rows=rows,
                  limitations=['Literal8 words and two fixed book editions only; missing/short rows are untested.',
                               'No p-value, null, language scoring or unknown-key recovery.',
                               'All-valid output expected for the complete82 inventory and not evidence.',
                               'c0 is seed metadata, not decoded plaintext;15 header transitions are consumed.',
                               'No automatic universal Eye-isomorphism, flatness or mod101 explanation.',
                               'No author-selected source/key derivation established; word+edition cost two assumptions.'])
    write_json(out/'RESULT.json', result)
    write_rows(out, result)
    if args.readability_result:
        finalize(out, args.readability_result, args.expected_transcript_sha, root)
    print(json.dumps({k:result[k] for k in ('candidate_pairs','executed_pairs','unexecuted_pairs','executed_message_frames','q0_unknown_slots','body_slots','full_numeric_reencryptions','carried_body_numeric_reencryptions')}))

if __name__ == '__main__':
    main()