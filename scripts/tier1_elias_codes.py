"""Tier 1 A64: explicit Elias gamma/delta/omega glyph-bit interpretation.

Experimental grammar conventions; no original Elias table authentication claim.
--self-test is synthetic only; --run evaluates all-nine-known Eyes and matched nulls.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import time
import unicodedata

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = ROOT / 'results/tier1_elias_codes_20261010'
HEADER = 16
SEED = 2026101064
GRAMMARS = ('gamma', 'delta', 'omega')
CORPORA = dict(english='data/reference_texts/kalevala_english_pg5186.txt',
               finnish='data/reference_texts/kalevala_finnish_pg7000.txt')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=digest(data))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n',
                    encoding='utf-8', newline='\n')


def definition(path, name, namespace):
    source = path.read_text('utf-8')
    tree = ast.parse(source)
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(nodes) == 1
    node = nodes[0]
    subset = ast.Module(body=[node], type_ignores=[])
    exec(compile(subset, str(path), 'exec'), namespace)
    lines = source.splitlines(keepends=True)
    data = ''.join(lines[node.lineno-1:node.end_lineno]).encode('utf-8')
    return namespace[name], receipt(path) | dict(definition=name,
        definition_sha256=digest(data), use='AST-extracted function only; module main/import side effects not executed.')


def menu():
    return [dict(one_mask=mask, one_orientations=[d for d in range(5) if mask & (1 << d)],
                 framing=frame, reading=reading, grammar=grammar)
            for mask in range(1, 31)
            for frame in ('canonical_body', 'physical_rows')
            for reading in ('forward', 'reverse')
            for grammar in GRAMMARS]


def protocol(nulls=199):
    return dict(id='A64', tier=1, date='2026-10-10',
        hypothesis='A nonconstant fixed partition of five absolute glyph orientations gives a concatenation of positive-integer Elias codewords, directly interpreted as letters.',
        expected='The exact letter output has more English/Finnish joint-bigram structure than the same complete menu on common83-label permutations.',
        grammar_authentication='Explicit experimental implementations of these conventional grammars. Original Elias paper inaccessible in source preflight; no original table verification claim.',
        gamma='For n>=1, L=bit_length(n): encode 0 repeated L-1 followed by binary(n). Decoder counts leading zeros z and consumes z+1 binary value bits including first1.',
        delta='For n>=1, L=bit_length(n): encode gamma(L) followed by binary(n) without its leading1. Decode gamma length L, then consume L-1 payload bits.',
        omega='Encode by starting suffix0, repeatedly prepending binary(n) and replacing n by bit_length(n)-1 while n>1. Decoder starts N=1; next0 is consumed terminator yielding N; next1 begins a component of N+1 bits, read its integer into N and repeat.',
        orientation_one_masks=list(range(1, 31)),
        frames=['canonical_body', 'physical_rows'], directions=['forward', 'reverse'],
        grammars=list(GRAMMARS), decoder_count=360, corpora=2, cases=720,
        letter_rule='Positive integers1..26 map to A..Z only. All other complete values are retained INVALID slots. No offsets, spaces, modulo, codebooks, phases or resynchronization.',
        frames_rule='Remove the physical cells of canonical trigrams0..15. Canonical bodies concatenate remaining base5 digits; physical rows split at every removed-cell gap. Reverse each complete frame for reverse reading. Context resets at every frame; no bridging physical rows/gaps.',
        integer_bound='Every required component length is checked against available frame bits before shift/allocation. Exact Python integers are bounded by bits actually present; no tuned cap.',
        incomplete_rule='Incomplete code from its start to frame end is one retained UNKNOWN slot, and parsing stops. Every unfinished bit gets a corpus floor unit: its touching edge, or singleton-frame floor, supplies one; tail_bits-1 additional floor units are added. No incomplete bits discarded or resumed.',
        primary='Maximum mean unchanged S07 joint-bigram log score over720 cases. Adjacent INVALID/UNKNOWN-touching pairs receive that corpus floor. Empty/singleton frames add one floor unit. Added unfinished-bit units use the same floor. Denominator counts these pairs and floor units.',
        eligibility='At least2 output slots (complete or UNKNOWN) per original message, summed across its frames, and at least2 distinct valid letters globally. Ineligible cases get their corpus floor, retaining all diagnostic counts.',
        models='Guarded root tier1_themes.model unchanged: NFC uppercase corpus; alphabet space,A..Z,\u00c5\u00c4\u00d6; other characters become spaces; collapse corpus whitespace; add-one smoothed joint bigram. A64 output remains A..Z only.',
        null='199 shared uniform bijections of labels0..82. Each replicate reconstructs all trigrams as three base5 glyph digits at original coordinates; same headers excluded, entire360-decoder x2-corpus menu rerun.',
        preserved='Label equality/multiplicity, canonical no-adjacent-repeat structure, lengths, shared starts/headers and physical geometry. Glyph and bit marginals may change.',
        nulls=nulls, seed=SEED,
        p_rule='(1 + count(null whole-menu maximum >= observed maximum))/(1+nulls)',
        decision='SIGNAL iff primary p<=0.01; otherwise NOTHING for this finite declared interpretation.',
        source_preflight=[dict(title='Peter Elias, Universal codeword sets and representations of the integers (1975)',
            url='https://doi.org/10.1109/TIT.1975.1055349',
            access='DOI tool inaccessible; IEEE document1055349 returned browser verification; staging PDF inaccessible.'),
            dict(title='Allison, Konagurthu and Schmidt, On Universal Codes for Integers (2019)',
            url='https://arxiv.org/html/1906.05004v1',
            access='Author paper read; explicitly presents a different omega bit convention, so its table is not used to authenticate the implemented omega.')],
        prior_check='Exact root IDEAS/map read before evaluation. A33 Fibonacci480 maps uses consumed11 terminators and directASCII origins/offsets; A24 uses fixed binary single-run/nibble readings. Neither parses these three grammars.',
        limits=['Finite literal glyph partition/frame/grammar/1..26 mapping, not an exclusion of universal-code cipher families.',
                'All nine messages already known; no held-out or blinded validation.',
                'Corpus joint bigrams are a crude language ranking; imposed grammar validity is not independent evidence.',
                'Floor accounting mixes token edges and unfinished-bit units; this is a fixed ranking heuristic, not a bitstream likelihood.',
                'Physical frame boundaries are experimental; incomplete frame-edge codes remain UNKNOWN.',
                'Common-label null can change orientation marginals; no conditional marginal null is claimed.',
                'No unary/Golomb family exclusion, key recovery, arbitrary alphabet, fitted phase or source recovery.'],
        dependencies='Python3.12 standard library only',
        regenerate='python scripts/tier1_elias_codes.py --run --nulls ' + str(nulls))


def gamma_at(bits, pos):
    start = pos
    end = len(bits)
    while pos < end and bits[pos] == '0':
        pos += 1
    if pos == end:
        return None
    width = pos - start + 1
    if width > end - pos:
        return None
    return int(bits[pos:pos+width], 2), pos + width


def delta_at(bits, pos):
    length = gamma_at(bits, pos)
    if length is None:
        return None
    width, pos = length
    payload = width - 1
    if payload > len(bits) - pos:
        return None
    value = (1 << payload) + (int(bits[pos:pos+payload], 2) if payload else 0)
    return value, pos + payload


def omega_at(bits, pos):
    value = 1
    while pos < len(bits):
        if bits[pos] == '0':
            return value, pos + 1
        width = value + 1
        if width > len(bits) - pos:
            return None
        value = int(bits[pos:pos+width], 2)
        pos += width
    return None


PARSERS = dict(gamma=gamma_at, delta=delta_at, omega=omega_at)


def decode(bits, grammar):
    values = []
    pos = 0
    while pos < len(bits):
        result = PARSERS[grammar](bits, pos)
        if result is None:
            return values, pos
        value, next_pos = result
        assert value >= 1 and pos < next_pos <= len(bits)
        values.append((value, pos, next_pos))
        pos = next_pos
    return values, None


def encode(value, grammar):
    assert value >= 1
    binary = bin(value)[2:]
    if grammar == 'gamma':
        return '0' * (len(binary)-1) + binary
    if grammar == 'delta':
        return encode(len(binary), 'gamma') + binary[1:]
    code = '0'
    while value > 1:
        binary = bin(value)[2:]
        code = binary + code
        value = len(binary) - 1
    return code


def synthetic_checks():
    known = dict(
        gamma={1:'1', 2:'010', 3:'011', 4:'00100', 26:'000011010', 27:'000011011'},
        delta={1:'1', 2:'0100', 3:'0101', 4:'01100', 26:'001011010', 27:'001011011'},
        omega={1:'0', 2:'100', 3:'110', 4:'101000', 26:'10100110100', 27:'10100110110'})
    partials = 0
    for grammar, table in known.items():
        for value, bits in table.items():
            assert encode(value, grammar) == bits
            assert decode(bits, grammar) == ([(value, 0, len(bits))], None)
            for stop in range(1, len(bits)):
                assert decode(bits[:stop], grammar) == ([], 0)
                partials += 1
        values = list(range(1, 1001))
        bits = ''.join(encode(v, grammar) for v in values)
        recovered, tail = decode(bits, grammar)
        assert tail is None and [v for v, _, _ in recovered] == values
        assert sum(b-a for _, a, b in recovered) == len(bits)
        for stop in range(1, len(encode(27, grammar))):
            prefix = encode(2, grammar)
            assert decode(prefix + encode(27, grammar)[:stop], grammar) == ([(2,0,len(prefix))],len(prefix))
        assert decode('', grammar) == ([], None)
    assert decode('0'*10000, 'gamma') == ([],0)
    assert decode('0'*10000, 'delta') == ([],0)
    assert decode(encode(1 << 100, 'gamma'), 'delta') == ([],0)
    assert decode('1'*10000, 'omega') == ([],0)
    fake_models = dict(test=({('A','B'):-2., ('B','A'):-3.}, -20.))
    frames = [dict(message='m', digits='1', index=0)]
    stats = decoded_stats([([],0)], frames)
    assert stats['score_units'] == 1 and stats['unknown_tail_bits'] == 1
    assert score_stats(stats, fake_models['test'])[0] == -20.
    frames[0]['digits'] = '00'
    stats = decoded_stats([([],0)], frames)
    assert stats['score_units'] == 2 and stats['extra_tail_floor_units'] == 1
    stats = decoded_stats([([(1,0,1),(2,1,2),(27,2,3)],None)],
                          [dict(message='m',digits='111',index=0)])
    assert stats['floor_pairs'] == 1 and stats['score_units'] == 2
    assert score_stats(stats, fake_models['test'])[0] == -11.
    return dict(result='PASS', literal_tables=known, concatenated_positive_roundtrips=3000,
                partial_literal_checks=partials, unbounded_component_checks=4,
                penalty_and_context_checks='UNKNOWN every-bit, INVALID touching pair, singleton fixtures pass')


def framed_messages(messages, relabel, stream_fn):
    framed = dict(canonical_body=[], physical_rows=[])
    for name, message in messages.items():
        occupied = set()
        for index, t in enumerate(message['trigrams']):
            assert t['index'] == index and t['value'] == message['values'][index]
            assert t['digits'] == [t['value']//25, t['value']//5%5, t['value']%5]
            for coord, digit in zip(t['coordinates'], t['digits']):
                r, c = coord
                assert (r,c) not in occupied and int(message['rows'][r][c]) == digit
                occupied.add((r,c))
        assert len(occupied) == sum(map(len,message['rows']))
        current = stream_fn({name:message}, relabel)
        for target, source in [('canonical_body','canonical_digits'), ('physical_rows','physical_rows')]:
            framed[target].extend(dict(message=name, index=index, digits=digits)
                                  for index, digits in enumerate(current[source]))
    return framed


def decoded_stats(decoded, frames):
    pair_counts = Counter()
    slots_per_message = Counter()
    valid_letters = set()
    stats = Counter()
    for (values, tail_start), frame in zip(decoded,frames):
        chars = []
        stats['complete_codes'] += len(values)
        for value, start, end in values:
            stats['maximum_code_bits'] = max(stats['maximum_code_bits'],end-start)
            stats['complete_code_bits'] += end-start
            if value <= 26:
                char = chr(64+value)
                valid_letters.add(char)
                stats['valid_letters'] += 1
                chars.append(char)
            else:
                stats['invalid_complete_slots'] += 1
                chars.append(None)
        if tail_start is not None:
            tail_bits = len(frame['digits']) - tail_start
            assert tail_bits > 0
            chars.append(None)
            stats['unknown_tail_slots'] += 1
            stats['unknown_tail_bits'] += tail_bits
            stats['extra_tail_floor_units'] += tail_bits-1
        slots_per_message[frame['message']] += len(chars)
        if len(chars) <= 1:
            stats['empty_or_singleton_frame_floor_units'] += 1
            stats['empty_frames'] += len(chars) == 0
            stats['singleton_frames'] += len(chars) == 1
        for a,b in zip(chars,chars[1:]):
            if a is None or b is None:
                stats['floor_pairs'] += 1
            else:
                pair_counts[a,b] += 1
    assert stats['complete_code_bits'] + stats['unknown_tail_bits'] == sum(len(f['digits']) for f in frames)
    stats['valid_pairs'] = sum(pair_counts.values())
    stats['score_units'] = (stats['valid_pairs'] + stats['floor_pairs'] +
                           stats['empty_or_singleton_frame_floor_units'] + stats['extra_tail_floor_units'])
    stats['output_slots'] = stats['complete_codes'] + stats['unknown_tail_slots']
    return dict(stats) | dict(pair_counts=pair_counts, slots_per_message=dict(slots_per_message),
                             distinct_valid_letters=len(valid_letters),
                             eligible=min(slots_per_message.values(),default=0)>=2 and len(valid_letters)>=2)


def score_stats(stats, model):
    scores, floor = model
    loss_units = stats.get('floor_pairs',0) + stats.get('empty_or_singleton_frame_floor_units',0) + stats.get('extra_tail_floor_units',0)
    total = sum(count*scores.get(pair,floor) for pair,count in stats['pair_counts'].items()) + loss_units*floor
    value = total/stats['score_units'] if stats['eligible'] and stats['score_units'] else floor
    return value, floor


def evaluate(framed, models, keep=False):
    winner = None
    rows = []
    for mask in range(1,31):
        trans = str.maketrans({str(d):str((mask>>d)&1) for d in range(5)})
        for framing, frames in framed.items():
            projected = [f['digits'].translate(trans) for f in frames]
            for reading in ('forward','reverse'):
                bits = projected if reading=='forward' else [s[::-1] for s in projected]
                for grammar in GRAMMARS:
                    decoded = [decode(s,grammar) for s in bits]
                    stats = decoded_stats(decoded,frames)
                    for corpus, model in models.items():
                        value, floor = score_stats(stats,model)
                        detail = dict(one_mask=mask, framing=framing, reading=reading, grammar=grammar,
                                      corpus=corpus, score=value, corpus_floor=floor)
                        if keep:
                            rows.append(detail | {k:v for k,v in stats.items() if k!='pair_counts'})
                        if winner is None or value>winner['score']:
                            winner = detail | {k:v for k,v in stats.items() if k!='pair_counts'}
    assert winner is not None
    return winner, rows


def winner_trace(framed, winner):
    frames = framed[winner['framing']]
    trans = str.maketrans({str(d):str((winner['one_mask']>>d)&1) for d in range(5)})
    output = []
    for frame in frames:
        bits = frame['digits'].translate(trans)
        if winner['reading']=='reverse':
            bits = bits[::-1]
        values, tail = decode(bits,winner['grammar'])
        tokens = [dict(value=v, start_bit=a, end_bit=b,
                       output=chr(64+v) if v<=26 else 'INVALID') for v,a,b in values]
        if tail is not None:
            tokens.append(dict(output='UNKNOWN',start_bit=tail,end_bit=len(bits),unfinished_bits=len(bits)-tail))
        output.append(frame | dict(bits=bits,tokens=tokens,
                                  text=''.join(chr(64+v) if v<=26 else '?' for v,_,_ in values)+('?' if tail is not None else '')))
    return output


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--nulls', type=int, default=199)
    args = ap.parse_args()
    if args.self_test:
        print(json.dumps(synthetic_checks(),ensure_ascii=True))
        return
    if not args.run:
        print(json.dumps(protocol(args.nulls),indent=2,ensure_ascii=True))
        return
    assert args.nulls >= 199
    start = time.monotonic()
    checks = synthetic_checks()
    stream_fn, stream_receipt = definition(REPOSITORY/'scripts/tier1_music.py','streams',{})
    model_fn, model_receipt = definition(REPOSITORY/'scripts/tier1_themes.py','model',
                                        dict(Counter=Counter,math=math,unicodedata=unicodedata))
    prior_paths = [REPOSITORY/'notes/IDEAS.md',REPOSITORY/'data/research-map.json',
                   REPOSITORY/'scripts/tier1_fibonacci.py',
                   REPOSITORY/'results/tier1_fibonacci_20261010/INPUTS.json',
                   REPOSITORY/'results/tier1_fibonacci_20261010/RESULT.json']
    assert all(p.is_file() for p in prior_paths)
    ledger = prior_paths[0].read_text('utf-8')
    assert 'tier1_fibonacci_20261010/RESULT.json' in ledger and 'A64' in ledger
    prior_result = json.loads(prior_paths[-1].read_text('utf-8'))
    models = {name:model_fn(ROOT/path) for name,path in CORPORA.items()}
    message_path = ROOT/'data/derived/messages.json'
    packet = json.loads(message_path.read_text('utf-8'))
    messages = packet['messages']
    actual_frames = framed_messages(messages,list(range(83)),stream_fn)
    for framing, frames in actual_frames.items():
        assert sum(len(f['digits']) for f in frames) == 2676
    actual, cases = evaluate(actual_frames,models,keep=True)
    assert len(cases)==720
    rng = random.Random(SEED)
    maxima = []
    for trial in range(args.nulls):
        relabel = list(range(83))
        rng.shuffle(relabel)
        null_frames = framed_messages(messages,relabel,stream_fn)
        null_winner, _ = evaluate(null_frames,models)
        maxima.append(null_winner['score'])
        if (trial+1)%25==0:
            print(f'null {trial+1}/{args.nulls}',flush=True)
    exceed = sum(value>=actual['score'] for value in maxima)
    p = (exceed+1)/(args.nulls+1)
    trace = winner_trace(actual_frames,actual)
    generated = OUT/'generated'
    files = dict(declared_menu=menu(),case_scores=cases,null_maxima=maxima,winner_trace=trace)
    manifest = {}
    for name,value in files.items():
        path = generated/(name+'.json')
        write_json(path,value)
        manifest[str(path.relative_to(OUT)).replace('\\','/')] = receipt(path)
    numeric = 'A64 '+('SIGNAL' if p<=.01 else 'NOTHING')+f': 360 decoders x2 corpora=720 cases; score={actual["score"]:.9f}; p={p:.3f} ({exceed}/{args.nulls} exceed); {actual["complete_codes"]} complete codes, {actual.get("invalid_complete_slots",0)} INVALID, {actual.get("unknown_tail_slots",0)} UNKNOWN/{actual.get("unknown_tail_bits",0)} unfinished bits.'
    inputs = dict(screen='A64',input_scope='Exact allowlisted derived packet, two named corpora, ledger/map, A33 receipts/script and AST-extracted guarded music/theming definitions only.',
        messages=receipt(message_path)|dict(names=list(messages),all_nine_previously_exposed=True),
        corpora={name:receipt(ROOT/path)|dict(floor=models[name][1]) for name,path in CORPORA.items()},
        priors={str(path):receipt(path) for path in prior_paths},
        prior_scope=dict(A33_result=prior_result['status'],A33_menu=480,A33_grammar='Fibonacci consumed11 terminator; directASCII offsets/origins'),
        helpers=dict(streams=stream_receipt,model=model_receipt),script=receipt(Path(__file__)),
        protocol=protocol(args.nulls),synthetic_checks=checks,generated_manifest=manifest,
        generated_policy='Ignored generated/*.json; exact manifest kept in this compact receipt. No archives/executables/source bulk.',
        regenerate=protocol(args.nulls)['regenerate'],dependencies='Python3.12 standard library only')
    result = dict(id='A64',tier=1,date='2026-10-10',status='SIGNAL' if p<=.01 else 'NOTHING',
        numeric_line=numeric,primary_maximum=actual['score'],primary_max_null_p=p,
        exceedances=exceed,nulls=args.nulls,seed=SEED,decoders=360,cases=720,
        primary_winner=actual,eligible_actual_cases=sum(c['eligible'] for c in cases),
        null_summary=dict(minimum=min(maxima),maximum=max(maxima),mean=sum(maxima)/len(maxima)),
        source_access_gap=protocol()['grammar_authentication'],
        framing_counts={name:dict(frames=len(frames),bits=sum(len(f['digits']) for f in frames)) for name,frames in actual_frames.items()},
        actual_complete_value_pattern='Valid A..Z by construction is not evidence; language score is assessed against whole-menu matched controls.',
        samples=[dict(message=f['message'],frame=f['index'],text=f['text'][:120]) for f in trace[:9]],
        synthetic_checks=checks,seconds=time.monotonic()-start,limits=protocol()['limits'],
        regenerate=protocol(args.nulls)['regenerate'],generated_manifest=manifest)
    write_json(OUT/'INPUTS.json',inputs)
    write_json(OUT/'RESULT.json',result)
    print(json.dumps(dict(status=result['status'],score=actual['score'],p=p,exceedances=exceed,
                         seconds=result['seconds'],numeric_line=numeric),ensure_ascii=True),flush=True)


if __name__=='__main__':
    main()
