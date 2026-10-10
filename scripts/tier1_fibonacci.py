"""Tier 1 A33: standard Fibonacci coding of fixed eye-orientation partitions.

Preparation prints the protocol; --run executes the all-nine-known screen.
No phase, resynchronization, arbitrary scaling, prefix fitting or cipher tuning.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED = 2026101033
HEADER = 16
INVALID_LOG = math.log(1e-6)
ALPHABET = ' abcdefghijklmnopqrstuvwxyz'
SOURCE_URL = 'https://edaa.inf.udec.cl/Encoding/Intermezzo/fibonacci-coding/'
MUSIC_HELPER = REPOSITORY / 'scripts/tier1_music.py'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n',
                    encoding='utf-8', newline='\n')


def menu():
    return [dict(one_orientations=[d for d in range(5) if mask & (1 << d)],
                 zero_orientations=[d for d in range(5) if not mask & (1 << d)],
                 one_mask=mask, framing=framing, reading=reading,
                 value_origin=origin, ascii_offset=offset)
            for mask in range(1,31)
            for framing in ['physical_rows','canonical_body']
            for reading in ['forward','reverse']
            for origin in [0,-1]
            for offset in [0,32]]


def protocol(nulls=199):
    return dict(
        id='A33', tier=1,
        hypothesis='A fixed binary partition of absolute eye orientations is a standard Fibonacci variable-length code whose positive integers give direct ASCII text.',
        expected='A single fixed partition/framing/reading/value interpretation gives readable English or Finnish structure and byte validity beyond a full-menu common-label null.',
        one_masks=list(range(1,31)),
        framing=['physical_rows','canonical_body'], reading=['forward','reverse'],
        value_origin=[0,-1], ascii_offset=[0,32],
        mapping_settings=len(menu()), corpus_settings=2,
        ascii_rule='byte = recovered_positive_integer + value_origin + ascii_offset; no modulo, scaling, sorting, substitution or optimized phase.',
        code_definition='Zeckendorf weights 1,2,3,5,... least weight first. Parse from frame bit0 to the first adjacent 11; first 1 contributes its weight, second 1 is the consumed terminator. Reset immediately after the terminator. No skip or resynchronization.',
        source=dict(title='Universidad de Concepcion: Codificacion de Fibonacci', url=SOURCE_URL,
                    accessed='2026-10-10', use='Definition only, source code not executed or downloaded.'),
        excluded_prefix_canonical_labels=HEADER,
        prefix_rule='Suppress physical cells belonging to canonical trigrams0..15. Canonical body concatenates subsequent trigrams digits in their listed order. Physical frames keep each original row and split at every suppressed-cell gap, matching the exact root music streams definition.',
        reversal='Reverse each complete nonempty physical fragment or canonical body before partition/decoding.',
        long_code_rule='Weights use exact Python integers through the complete frame; no code length cap.',
        incomplete_rule='Keep an incomplete final fragment as UNKNOWN with its bit length. Every leftover bit contributes fixed log(1e-6) and one denominator unit; the fragment is never dropped, displayed as plaintext, or resumed elsewhere.',
        invalid_rule='Complete code mapped outside a-z/space (including nonbyte values, control bytes and punctuation) receives fixed log(1e-6) and one denominator unit, resetting language context. Printable ASCII punctuation is counted only in a separate diagnostic.',
        primary='Maximum mean conditional log likelihood over the entire480-mapping x2-corpus menu. Starts use unigram; subsequent a-z/space uses conditional bigram. Denominator is complete decoded tokens plus incomplete-tail bits. Any mapping with zero alphabetic output is assigned log(1e-6), so blank-only output cannot win.',
        language_model='Named Kalevala corpora: NFKD ASCII folding, lowercase a-z; all other characters become spaces; collapse corpus whitespace. Alphabet a-z plus space; unigram/conditional bigram add0.5 smoothing. Decoded spaces are retained and not collapsed, so repeated blanks are penalized.',
        printable_diagnostic='Maximum printable32..126 count / (complete tokens + incomplete-tail bits), with whole480-mapping null; not a separate SIGNAL gate. Tails count as invalid.',
        null='199 uniform permutations of canonical labels0..82, one common permutation per replicate for all nine messages and all settings. Reconstruct permuted labels as three base5 digits at original coordinates; suppress the same header cells and rerun the entire menu.',
        preserved='Label equality/multiplicity, shared header labels, canonical lengths/no adjacent repeats, physical geometry. Orientation marginals and bit frequencies need not be preserved.',
        null_replicates=nulls, seed=SEED,
        p_rule='(1 + number of null whole-menu maxima >= observed maximum) / (1 + nulls)',
        decision='SIGNAL only if primary whole-menu p <=0.01; otherwise NOTHING for this bounded menu.',
        prior_check='Exact root IDEAS and worktree research map contain the planned A33 but no completed Fibonacci/Zeckendorf screen. Bacon and ITA2 fixed-width bit menus do not parse variable11-terminated codes.',
        limits=[
            'Finite partition/frame/direct-ASCII menu; no exclusion of Fibonacci-based cipher families.',
            'All nine messages already known; no blind or held-out evidence.',
            'Corpus ranking is a cheap language heuristic, including ASCII-folded Finnish.',
            'No arbitrary phase, header, prefix, substitution, scale, punctuation alphabet, or resynchronization search.',
            'An incomplete framing-edge fragment remains UNKNOWN even if the main score is negative.',
            'Tail penalty mixes completed-token and leftover-bit units; a long complete invalid code costs once. This is a ranking heuristic, not a bitstream likelihood.',
            'Common-label null changes digit and bit marginals; tests the stated null only.'],
        dependency='Python3.12 standard library only',
        command='python scripts/tier1_fibonacci.py --run --nulls ' + str(nulls),
        actual_execution='Requires --run; --self-test uses synthetic streams only.')


def streams(packet, relabel, trim=HEADER):
    """Standalone exact music framing, with source geometry validation."""
    physical, canonical = [], []
    for message in packet['messages'].values():
        rows = [[None] * len(row) for row in message['rows']]
        flat, occupied = [], set()
        for index, trigram in enumerate(message['trigrams']):
            assert index == trigram['index']
            assert trigram['value'] == message['values'][index]
            assert trigram['digits'] == [trigram['value']//25,
                                         trigram['value']//5%5,trigram['value']%5]
            value = relabel[trigram['value']]
            digits = [value//25,value//5%5,value%5]
            assert len(trigram['coordinates']) == 3
            for (row,column),digit in zip(trigram['coordinates'],digits):
                assert (row,column) not in occupied
                occupied.add((row,column))
                if index >= trim:
                    rows[row][column] = digit
            if index >= trim:
                flat.extend(digits)
        assert len(occupied) == sum(map(len,message['rows']))
        canonical.append(flat)
        for row in rows:
            fragment=[]
            for digit in row:
                if digit is None:
                    if fragment:
                        physical.append(fragment)
                        fragment=[]
                else:
                    fragment.append(digit)
            if fragment:
                physical.append(fragment)
    return dict(physical_rows=physical,canonical_body=canonical)


def fibonacci_decode(bits):
    """Return complete (positive value, codeword bits) plus retained tail bits."""
    values=[]
    start=0
    total=0
    previous=0
    weight,next_weight=1,2
    for index,bit in enumerate(bits):
        assert bit in (0,1)
        if bit and previous:
            # The current second1 is delimiter only; previous1 was data.
            assert total > 0
            values.append((total,index-start+1))
            start=index+1
            total=0
            previous=0
            weight,next_weight=1,2
        else:
            if bit:
                total+=weight
            previous=bit
            weight,next_weight=next_weight,weight+next_weight
    return values,len(bits)-start


def fibonacci_encode(value):
    """Synthetic checks only; standard greedy Zeckendorf representation."""
    assert value > 0
    weights=[1,2]
    while weights[-1] <= value:
        weights.append(sum(weights[-2:]))
    while weights[-1] > value:
        weights.pop()
    bits=[0]*len(weights)
    for index in range(len(weights)-1,-1,-1):
        if weights[index] <= value:
            bits[index]=1
            value-=weights[index]
    assert value == 0
    return bits+[1]


def language_model(text):
    folded=unicodedata.normalize('NFKD',text.lower())
    clean=' '.join(''.join(c if 'a' <= c <= 'z' else ' ' for c in folded).split())
    counts=Counter(clean)
    pairs=Counter(zip(clean,clean[1:]))
    outgoing=Counter(clean[:-1])
    half=.5*len(ALPHABET)
    unigram={c:math.log((counts[c]+.5)/(len(clean)+half)) for c in ALPHABET}
    bigram={(a,b):math.log((pairs[a,b]+.5)/(outgoing[a]+half))
            for a in ALPHABET for b in ALPHABET}
    return unigram,bigram,dict(characters=len(clean),alphabet=ALPHABET,
                              normalized_sha256=sha(clean.encode()),
                              minimum_model_log_probability=min([*unigram.values(),*bigram.values()]))


def score_decoded(decoded,origin,offset,model):
    unigram,bigram,_=model
    complete=tail_bits=printable=letters=spaces=valid=invalid=0
    total=0.
    incomplete_frames=0
    maximum_code_bits=0
    for values,tail in decoded:
        previous=None
        for value,code_bits in values:
            complete+=1
            maximum_code_bits=max(maximum_code_bits,code_bits)
            byte=value+origin+offset
            printable+=32 <= byte <= 126
            char=chr(byte).lower() if 0 <= byte <= 127 else '?'
            if char in ALPHABET:
                valid+=1
                letters+=char != ' '
                spaces+=char == ' '
                total+=unigram[char] if previous is None else bigram[previous,char]
                previous=char
            else:
                invalid+=1
                total+=INVALID_LOG
                previous=None
        if tail:
            incomplete_frames+=1
            tail_bits+=tail
            total+=tail*INVALID_LOG
    denominator=complete+tail_bits
    result=dict(tokens=complete,unknown_tail_bits=tail_bits,
                incomplete_frames=incomplete_frames,denominator=denominator,
                language_valid_tokens=valid,alphabetic_tokens=letters,
                space_tokens=spaces,invalid_complete_tokens=invalid,
                printable_tokens=printable,
                printable_fraction=printable/denominator if denominator else 0.,
                maximum_complete_code_bits=maximum_code_bits)
    score=total/denominator if denominator and letters else INVALID_LOG
    return score,result


def preview(decoded,origin,offset,maximum=8):
    out=[]
    for values,tail in decoded[:maximum]:
        text=''
        for value,_ in values:
            byte=value+origin+offset
            text+=chr(byte) if 32 <= byte <= 126 else '<INVALID>'
        if tail:
            text+='<UNKNOWN:%dbits>' % tail
        out.append(text)
    return out


def evaluate(framed,models,keep=False):
    winner=(-float('inf'),None)
    syntax=(-float('inf'),None)
    settings=[]
    for mask in range(1,31):
        for framing in ['physical_rows','canonical_body']:
            for reading in ['forward','reverse']:
                seqs=framed[framing]
                decoded=[fibonacci_decode([(mask >> d)&1 for d in
                         (reversed(frame) if reading=='reverse' else frame)])
                         for frame in seqs]
                for origin in [0,-1]:
                    for offset in [0,32]:
                        detail=dict(one_mask=mask,one_orientations=[d for d in range(5) if mask&(1<<d)],
                                    framing=framing,reading=reading,
                                    value_origin=origin,ascii_offset=offset)
                        for language,model in models.items():
                            score,stats=score_decoded(decoded,origin,offset,model)
                            item=detail | stats | dict(corpus=language,score=score)
                            if score>winner[0]:
                                winner=(score,item | dict(preview_frames=preview(decoded,origin,offset)))
                            if stats['printable_fraction']>syntax[0]:
                                syntax=(stats['printable_fraction'],item)
                            if keep:
                                settings.append(item)
    return winner,syntax,settings


def self_test():
    known={1:'11',2:'011',3:'0011',4:'1011',5:'00011',6:'10011',7:'01011',8:'000011',9:'100011'}
    for value,code in known.items():
        bits=list(map(int,code))
        assert fibonacci_encode(value)==bits
        assert fibonacci_decode(bits)==([(value,len(bits))],0)
    values=list(range(1,1001))
    bitstream=[bit for value in values for bit in fibonacci_encode(value)]
    decoded,tail=fibonacci_decode(bitstream)
    assert [value for value,_ in decoded]==values and tail==0
    assert sum(length for _,length in decoded)==len(bitstream)
    assert fibonacci_decode([1,1,1,1])==([(1,2),(1,2)],0)
    assert fibonacci_decode([0,1,1,1,1])==([(2,3),(1,2)],0)
    assert fibonacci_decode([0]*300)==([],300)
    assert fibonacci_decode([1,0,1,0,1])==([],5)
    assert fibonacci_decode([1,1,0,1])==([(1,2)],2)
    model=language_model('a bee sees a bee')
    score,stats=score_decoded([([],300)],0,32,model)
    assert score==INVALID_LOG and stats['unknown_tail_bits']==300 and stats['denominator']==300
    blank,stats=score_decoded([([(1,2)]*10,0)],-1,32,model)
    assert blank==INVALID_LOG and stats['space_tokens']==10
    a,stats=score_decoded([([(65,10)],4)],0,0,model)
    expected=(model[0]['a']+4*INVALID_LOG)/5
    assert abs(a-expected)<1e-12 and stats['denominator']==5
    assert len(menu())==480
    assert len({(s['one_mask'],s['framing'],s['reading'],s['value_origin'],s['ascii_offset']) for s in menu()})==480
    return dict(known_codes=9,roundtrip_values=1000,consumed_terminator=True,
                unknown_tail_retained=True,blank_score_penalty=True,tail_denominator=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--nulls',type=int,default=199)
    parser.add_argument('--out',type=Path,default=Path('results/tier1_fibonacci_20261010'))
    args=parser.parse_args()
    if args.self_test:
        print(json.dumps(self_test(),ensure_ascii=True))
        return
    if not args.run:
        print(json.dumps(protocol(args.nulls),indent=2,ensure_ascii=True))
        return
    if args.nulls<199:
        raise ValueError('at least199 matched nulls')
    started=time.monotonic()
    checks=self_test()
    message_path=ROOT/'data/derived/messages.json'
    raw=message_path.read_bytes()
    packet=json.loads(raw)
    assert set(v for m in packet['messages'].values() for v in m['values'])==set(range(83))
    corpus_paths=dict(english=ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
                      finnish=ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt')
    models={name:language_model(path.read_text('utf-8-sig')) for name,path in corpus_paths.items()}
    # An invalid/tail penalty must be no better than any valid language event.
    assert all(INVALID_LOG <= model[2]['minimum_model_log_probability'] for model in models.values())
    identity=list(range(83))
    full=streams(packet,identity,0)
    assert full['physical_rows']==[row for m in packet['messages'].values() for row in m['rows']]
    actual_frames=streams(packet,identity)
    actual,syntax,settings=evaluate(actual_frames,models,True)
    primary_nulls=[]
    syntax_nulls=[]
    rng=random.Random(SEED)
    for trial in range(args.nulls):
        permutation=identity.copy()
        rng.shuffle(permutation)
        null,ns,_=evaluate(streams(packet,permutation),models)
        primary_nulls.append(null[0])
        syntax_nulls.append(ns[0])
        if (trial+1)%25==0:
            print('A33 nulls %d/%d' % (trial+1,args.nulls),flush=True)
    exceed=sum(value>=actual[0] for value in primary_nulls)
    p=(1+exceed)/(1+args.nulls)
    syntax_p=(1+sum(value>=syntax[0] for value in syntax_nulls))/(1+args.nulls)
    result=dict(id='A33',date='2026-10-10',tier=1,status='SIGNAL' if p<=.01 else 'NOTHING',
                primary_maximum=actual[0],primary_max_null_p=p,
                primary_exceedances=exceed,primary_winner=actual[1],
                printable_maximum=syntax[0],printable_max_null_p=syntax_p,
                printable_winner=syntax[1],null_replicates=args.nulls,
                primary_null_mean=sum(primary_nulls)/args.nulls,
                primary_null_maximum=max(primary_nulls),
                mapping_settings=480,corpus_settings=len(models),
                retained_cells=sum(map(len,actual_frames['canonical_body'])),
                physical_fragments=len(actual_frames['physical_rows']),
                canonical_frames=len(actual_frames['canonical_body']),
                elapsed_seconds=time.monotonic()-started,
                self_tests=checks,limits=protocol(args.nulls)['limits'])
    out=ROOT/args.out
    generated=out/'generated'
    write_json(generated/'setting_scores.json',settings)
    write_json(generated/'null_maxima.json',dict(primary=primary_nulls,printable=syntax_nulls))
    manifest=[]
    for path in [generated/'setting_scores.json',generated/'null_maxima.json']:
        data=path.read_bytes()
        manifest.append(dict(path=path.relative_to(out).as_posix(),bytes=len(data),sha256=sha(data)))
    ledger=REPOSITORY/'notes/IDEAS.md'
    research_map=ROOT/'data/research-map.json'
    inputs=dict(
        messages=dict(path='data/derived/messages.json',bytes=len(raw),sha256=sha(raw),
                      names=list(packet['messages']),all_nine_previously_exposed=True),
        corpora={name:dict(path=path.relative_to(ROOT).as_posix(),
                           bytes=len(path.read_bytes()),sha256=sha(path.read_bytes()),
                           model=models[name][2]) for name,path in corpus_paths.items()},
        prior_sources={str(path):dict(bytes=len(path.read_bytes()),sha256=sha(path.read_bytes()))
                       for path in [ledger,research_map]},
        geometry_definition=dict(path=str(MUSIC_HELPER),sha256=sha(MUSIC_HELPER.read_bytes()),
                                 use='Standalone validated implementation of streams, no import or main execution.'),
        script_sha256=sha(Path(__file__).read_bytes()),protocol=protocol(args.nulls),
        generated_manifest=manifest)
    write_json(out/'INPUTS.json',inputs)
    write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':
    main()
