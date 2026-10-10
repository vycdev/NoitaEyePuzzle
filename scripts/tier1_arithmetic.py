"""Tier1 A32: fixed static arithmetic-CDF interpretation of finite base5 input.

Exact integer interval decoding; no fitted CDF/key/order or point extrapolation.
--run executes the all-nine-known screen; --self-test uses literal fixtures.
"""
from __future__ import annotations
import argparse
from bisect import bisect_right
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
HEADER=16
SEED=2026101032
ALPHABET=' abcdefghijklmnopqrstuvwxyz\u00e5\u00e4\u00f6'
END='<EOS>'
INVALID_LOG=math.log(1e-9)
POLICIES=['entropy_capacity_length','finite_resolved_prefix','source_line_eos']
SOURCE_URL='https://www.cs.cmu.edu/~15853-f19/slides/compress2.pdf'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',
                    encoding='utf-8',newline='\n')


def protocol(nulls=199):
    return dict(
        id='A32',tier=1,
        hypothesis='Fixed base5 eye streams are arithmetic-coded fractions using a static ordinary-order English/Finnish source CDF.',
        expected='Fixed decoding gives excess bigram structure beyond its imposed unigrams, with determinate length/end handling, above the whole-menu reconstructed-label null.',
        definition_source=dict(title='CMU15-853 arithmetic coding lecture',url=SOURCE_URL,
                               accessed='2026-10-10',use='Half-open symbol intervals and supplied-length interpretation only; no source code downloaded/executed.'),
        alphabet=ALPHABET,optional_end_symbol=END,
        alphabet_order='Space first; ordinary a-z then Finnish alphabet additions \u00e5,\u00e4,\u00f6; EOS last when used. Never optimize order.',
        models='Two exact named Kalevala corpora. NFC lowercase; other characters become spaces, collapse whitespace. Static weights2*count+1 implement add0.5 smoothing. No adaptive/fitted CDF.',
        eos_model='Normalize every source physical line separately; each nonempty normalized line gets one EOS. Static character counts are the sum of those lines, with EOS count=nonempty source lines. This corpus-derived delimiter model is exploratory, not a claimed game convention.',
        framings=['canonical_body','physical_message','physical_rows'],
        readings=['forward','reverse each complete frame'],corpus_models=2,
        policies=POLICIES,whole_menu_cases=3*2*2*3,
        header_rule='Suppress the first16 canonical trigrams per message. Canonical body concatenates remaining trigram digits. Physical message joins remaining physical cells row-major; physical rows split at original row boundaries and suppressed-cell gaps.',
        fraction_rule='For n fixed base5 digits, integerD includes all leading zeros and gives the entire half-open cylinder[D/5^n,(D+1)/5^n). Reverse digits before constructing the fraction in reverse settings.',
        precision='Exact arbitrary-size integer numerators/denominator. Compare whole interval to integer CDF bins; no floating decoder, rounding, clipped point, midpoint choice, or zero-extension. Input precision is exactly n base5 digits.',
        endpoint_rule='Lower endpoint inclusive, upper exclusive. Decode a symbol only if the entire current cylinder is contained in its half-open CDF bin; upper endpoint equality to bin upper edge is allowed. First straddled bin stops with UNKNOWN.',
        capacity_policy='Before decoding, targetL=floor(n*log2(5)/H) from frame digit count and its no-EOS source entropyH. If the exact prefix resolves at leastL characters, use exactlyL and check the shortest input prefix contained in that fixed-length encoded interval. Surplus digits are UNKNOWN tail, charged ceil(extra_digits*log2(5)/H). Otherwise each missing character is UNKNOWN with log(1e-9). L=0 earns one UNKNOWN token. This fixed length hypothesis is not an authored length instruction.',
        prefix_policy='Decode the entire mathematically unambiguous prefix until the cylinder spans bins. Add one UNKNOWN_TERMINATION token; never display extrapolated continuation.',
        eos_policy='Use source-line EOS CDF; stop only on wholly resolved EOS or interval ambiguity. Ambiguous/missing EOS adds one UNKNOWN_TERMINATION token. If EOS resolves, find the shortest input digit prefix whose entire cylinder lies in the final encoded text+EOS interval. Extra digits are UNKNOWN tail; charge ceil(extra_digits*log2(5)/H) units. Only zero extra digits is clean termination.',
        primary='Maximum mean conditional-bigram log-lift over all36 fixed cases. For each decoded character transition use log(P_corpus(next|previous)/P_decoder(next|not_EOS)); starts/unigrams/valid alphabet symbols/EOS occurrence itself earn no language points. UNKNOWN units receive log(1e-9), denominator is transition count plus UNKNOWN units. Require>=2 distinct alphabetic letters across the case; constant/blank output gets the fixed penalty.',
        language_model='Conditional bigrams add0.5 smoothing in the same fixed30-character alphabet. Decoder baseline is its own normalized character CDF, conditional on notEOS in the EOS model. Every frame resets context.',
        termination_diagnostic='Cleanly terminated frame fraction and resolved/UNKNOWN counts are reported; not a separate SIGNAL gate. EOS is a modeled symbol, so mere EOS occurrence is not evidence.',
        lengths_frozen_from_input='Capacity lengths are derived only from packet frame lengths and source entropy before decoding, shared by actual and every null.',
        null='One uniform permutation0..82 common to all nine messages/settings. Reconstruct all permuted leading-zero base5 trigrams at original physical coordinates, suppress identical header cells and rerun the entire fixed menu.',
        null_preserved='Canonical symbol equality/multiplicity, lengths/shared headers/no adjacent repeats and physical geometry. Orientation marginals and arithmetic fractions may change.',
        null_replicates=nulls,seed=SEED,
        p_rule='(1+null full-menu maximum >= observed maximum)/(1+nulls), conservative1e-12 ties.',
        decision='SIGNAL only if primary whole-menu empirical p<=.01; NOTHING otherwise. UNKNOWN fragments remain unresolved even if the score is low.',
        prior_check='Current exact ledger/map has the planned A32 but no completed fixed arithmetic-CDF screen.',
        dependency='Python3.12 standard library only; root music/themed helper definitions read, not executed/imported.',
        command='python scripts/tier1_arithmetic.py --run --nulls '+str(nulls),
        limits=['Finite static-CDF/order/frame/termination menu, not arithmetic-cipher family exclusion.',
                'Entropy-derived length, source-line EOS and minimal-cylinder tail are declared exploratory conventions.',
                'Unknown continuation/termination is penalized, not recovered plaintext.',
                'No adaptive/context CDF, arbitrary symbol order, key fit, output-length search, punctuation model or point extrapolation.',
                'All nine messages known; no blind or held-out validation.',
                'A readable-looking alphabet and unigram distribution are imposed by the decoder and earn no evidence.'])


def frames(packet,relabel):
    canonical,physical_message,physical_rows=[],[],[]
    for message in packet['messages'].values():
        rows=[[None]*len(row) for row in message['rows']]
        flat,occupied=[],set()
        for index,t in enumerate(message['trigrams']):
            assert index==t['index'] and t['value']==message['values'][index]
            assert t['digits']==[t['value']//25,t['value']//5%5,t['value']%5]
            value=relabel[t['value']]
            digits=[value//25,value//5%5,value%5]
            for (row,column),original,digit in zip(t['coordinates'],t['digits'],digits):
                assert message['rows'][row][column]==original
                assert (row,column) not in occupied
                occupied.add((row,column))
                if index>=HEADER:
                    rows[row][column]=digit
            if index>=HEADER:
                flat.extend(digits)
        assert len(occupied)==sum(map(len,message['rows']))
        canonical.append(flat)
        physical_message.append([digit for row in rows for digit in row if digit is not None])
        for row in rows:
            fragment=[]
            for digit in row:
                if digit is None:
                    if fragment:
                        physical_rows.append(fragment)
                        fragment=[]
                else:
                    fragment.append(digit)
            if fragment:
                physical_rows.append(fragment)
    return dict(canonical_body=canonical,physical_message=physical_message,physical_rows=physical_rows)


def normalize(text):
    text=unicodedata.normalize('NFC',text.lower())
    return ' '.join(''.join(c if c in ALPHABET else ' ' for c in text).split())


def cdf(symbols,weights):
    cumulative=[0]
    for weight in weights:
        assert weight>0
        cumulative.append(cumulative[-1]+weight)
    return dict(symbols=list(symbols),weights=weights,cumulative=cumulative,
                total=cumulative[-1])


def source_model(text):
    clean=normalize(text)
    counts=Counter(clean)
    pairs=Counter(zip(clean,clean[1:]))
    outgoing=Counter(clean[:-1])
    bigram={(a,b):(pairs[a,b]+.5)/(outgoing[a]+.5*len(ALPHABET))
            for a in ALPHABET for b in ALPHABET}
    ordinary=cdf(ALPHABET,[2*counts[c]+1 for c in ALPHABET])
    lines=[normalize(line) for line in text.splitlines()]
    lines=[line for line in lines if line]
    line_counts=Counter(''.join(lines))
    ended=cdf(list(ALPHABET)+[END],[2*line_counts[c]+1 for c in ALPHABET]+[2*len(lines)+1])
    probabilities=[weight/ordinary['total'] for weight in ordinary['weights']]
    entropy=-sum(p*math.log2(p) for p in probabilities)
    lift={}
    for name,table in [('ordinary',ordinary),('eos',ended)]:
        char_total=sum(table['weights'][:len(ALPHABET)])
        baseline={c:table['weights'][i]/char_total for i,c in enumerate(ALPHABET)}
        lift[name]={(a,b):math.log(bigram[a,b]/baseline[b]) for a in ALPHABET for b in ALPHABET}
    return dict(ordinary=ordinary,eos=ended,lift=lift,entropy=entropy,
                metadata=dict(characters=len(clean),nonempty_source_lines=len(lines),
                              normalized_sha256=sha(clean.encode()),
                              entropy_bits=entropy,ordinary_weights=ordinary['weights'],
                              eos_weights=ended['weights']))


def finite_interval(digits):
    value=0
    for digit in digits:
        assert 0<=digit<5
        value=value*5+digit
    denominator=5**len(digits)
    return value,value+1,denominator


def decode_interval(digits,table):
    lo,hi,denominator=finite_interval(digits)
    initial_value=lo
    initial_denominator=denominator
    output=[]
    ended=False
    while True:
        # Integer quotient selects the lower-endpoint bin without rounding.
        point=lo*table['total']//denominator
        symbol=bisect_right(table['cumulative'],point)-1
        assert 0<=symbol<len(table['symbols'])
        lower=table['cumulative'][symbol]
        upper=table['cumulative'][symbol+1]
        if hi*table['total']>upper*denominator:
            break
        value=table['symbols'][symbol]
        if value==END:
            ended=True
            break
        output.append(value)
        lo=lo*table['total']-lower*denominator
        hi=hi*table['total']-lower*denominator
        denominator*=table['weights'][symbol]
        assert 0<=lo<hi<=denominator
    return dict(text=''.join(output),ended=ended,ambiguous=not ended,
                input_digits=len(digits),input_value=initial_value,
                input_denominator=initial_denominator)


def encoding_interval(text,table,include_eos=False):
    lower,width,denominator=0,1,1
    indices={symbol:i for i,symbol in enumerate(table['symbols'])}
    symbols=list(text)+([END] if include_eos else [])
    for symbol in symbols:
        index=indices[symbol]
        lower=lower*table['total']+width*table['cumulative'][index]
        width*=table['weights'][index]
        denominator*=table['total']
    return lower,lower+width,denominator


def minimal_prefix_length(decoded,table,include_eos=True):
    if include_eos:
        assert decoded['ended']
    a,b,q=encoding_interval(decoded['text'],table,include_eos)
    count=decoded['input_digits']
    def contained(k):
        denominator=5**k
        value=decoded['input_value']//5**(count-k)
        return value*q>=a*denominator and (value+1)*q<=b*denominator
    assert contained(count)
    low,high=0,count
    while low<high:
        middle=(low+high)//2
        if contained(middle):
            high=middle
        else:
            low=middle+1
    return low


def encode_fixture(text,table,include_eos=False):
    a,b,q=encoding_interval(text,table,include_eos)
    count=0
    denominator=1
    while True:
        value=(a*denominator+q-1)//q
        if (value+1)*q<=b*denominator:
            break
        count+=1
        denominator*=5
    digits=[0]*count
    for i in range(count-1,-1,-1):
        digits[i]=value%5
        value//=5
    assert value==0
    return digits


def policy_output(decoded,policy,model):
    text=decoded['text']
    unknown=tail_digits=0
    clean=False
    target=None
    if policy=='entropy_capacity_length':
        target=math.floor(decoded['input_digits']*math.log2(5)/model['entropy'])
        if target<1:
            text=''
            unknown=1
        elif len(text)>=target:
            text=text[:target]
            needed=minimal_prefix_length(decoded|dict(text=text),model['ordinary'],False)
            tail_digits=decoded['input_digits']-needed
            unknown=math.ceil(tail_digits*math.log2(5)/model['entropy'])
            clean=tail_digits==0
        else:
            unknown=target-len(text)
    elif policy=='finite_resolved_prefix':
        unknown=1
    else:
        if decoded['ended']:
            needed=minimal_prefix_length(decoded,model['eos'])
            tail_digits=decoded['input_digits']-needed
            unknown=math.ceil(tail_digits*math.log2(5)/model['entropy'])
            clean=tail_digits==0
        else:
            unknown=1
    return dict(text=text,unknown_units=unknown,extra_tail_digits=tail_digits,
                clean_termination=clean,capacity_target=target,
                eos_resolved=decoded['ended'] if policy=='source_line_eos' else False)


def aggregate(outputs,lift):
    transition_count=unknown=characters=tail_digits=clean=eos=0
    total=0.
    alphabetic=set()
    for output in outputs:
        text=output['text']
        alphabetic.update(c for c in text if c!=' ')
        characters+=len(text)
        unknown+=output['unknown_units']
        tail_digits+=output['extra_tail_digits']
        clean+=output['clean_termination']
        eos+=output['eos_resolved']
        for a,b in zip(text,text[1:]):
            transition_count+=1
            total+=lift[a,b]
    total+=unknown*INVALID_LOG
    denominator=transition_count+unknown
    eligible=characters>0 and len(alphabetic)>=2 and denominator>0
    score=total/denominator if eligible else INVALID_LOG
    return score,dict(resolved_characters=characters,bigram_transitions=transition_count,
                      unknown_units=unknown,denominator=denominator,
                      extra_tail_digits=tail_digits,clean_termination_frames=clean,
                      eos_resolved_frames=eos,frames=len(outputs),
                      distinct_alphabetic_letters=len(alphabetic),eligible=eligible)


def evaluate(packet,relabel,models,keep=False):
    inputs=frames(packet,relabel)
    winner=(-float('inf'),None)
    rows=[]
    for framing,sequences in inputs.items():
        for reading in ['forward','reverse']:
            digit_frames=[list(reversed(s)) if reading=='reverse' else s for s in sequences]
            for language,model in models.items():
                ordinary=[decode_interval(d,model['ordinary']) for d in digit_frames]
                ended=[decode_interval(d,model['eos']) for d in digit_frames]
                for policy in POLICIES:
                    decoded=ended if policy=='source_line_eos' else ordinary
                    outputs=[policy_output(d,policy,model) for d in decoded]
                    score,stats=aggregate(outputs,model['lift']['eos' if policy=='source_line_eos' else 'ordinary'])
                    item=dict(framing=framing,reading=reading,corpus=language,
                              policy=policy,mean_bigram_log_lift=score)|stats
                    if score>winner[0]:
                        winner=(score,item|dict(preview_frames=[
                            out['text']+('<UNKNOWN:%dunits>'%out['unknown_units'] if out['unknown_units'] else '')
                            for out in outputs[:6]]))
                    if keep:
                        rows.append(item)
    return winner,rows


def self_test():
    toy=cdf('abc',[2,5,3])
    digits=encode_fixture('bbc',toy)
    decoded=decode_interval(digits,toy)
    assert digits==[2,2] and decoded['text']=='bbc'
    table=cdf([' ','a','b',END],[2,5,3,1])
    for text in ['abba a','a b a','b','abababab']:
        digits=encode_fixture(text,table,True)
        decoded=decode_interval(digits,table)
        assert decoded['text']==text and decoded['ended']
        assert minimal_prefix_length(decoded,table)==len(digits)
        padded=decode_interval(digits+[0,0],table)
        assert padded['text']==text and padded['ended']
        assert len(digits)+2-minimal_prefix_length(padded,table)==2
    boundary=cdf('ab',[1,4])
    assert decode_interval([0],boundary)['text']=='a'
    assert decode_interval([1],boundary)['text']=='b'
    assert decode_interval([],toy)['text']==''
    assert finite_interval([0,0,1])==(1,2,125)
    model=source_model('a bee sees a bee\nabba a\n')
    sample=decode_interval([0,1,2,3,4]*8,model['ordinary'])
    prefix=policy_output(sample,'finite_resolved_prefix',model)
    assert prefix['unknown_units']==1 and not prefix['clean_termination']
    source_digits=encode_fixture('a bee',model['eos'],True)
    ended=decode_interval(source_digits,model['eos'])
    result=policy_output(ended,'source_line_eos',model)
    assert result['clean_termination'] and result['unknown_units']==0
    padded=decode_interval(source_digits+[0,0],model['eos'])
    result=policy_output(padded,'source_line_eos',model)
    assert not result['clean_termination'] and result['extra_tail_digits']==2 and result['unknown_units']>0
    incomplete=policy_output(dict(text='a',input_digits=100,ended=False),
                             'entropy_capacity_length',model)
    assert incomplete['unknown_units']==incomplete['capacity_target']-1>0
    score,stats=aggregate([dict(text='',unknown_units=1,extra_tail_digits=0,
                              clean_termination=False,eos_resolved=False)],model['lift']['ordinary'])
    assert score==INVALID_LOG and stats['denominator']==1
    return dict(known_cmu_interval_bbc=True,literal_eos_roundtrips=4,
                half_open_endpoints=True,leading_zero_precision=True,
                extra_tail_detected=True,unknown_not_dropped=True,
                source_eos_tail_penalty=True,capacity_unknown_units=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--nulls',type=int,default=199)
    parser.add_argument('--out',type=Path,default=Path('results/tier1_arithmetic_20261010'))
    args=parser.parse_args()
    if args.self_test:
        print(json.dumps(self_test(),ensure_ascii=True))
        return
    if not args.run:
        print(json.dumps(protocol(args.nulls),indent=2,ensure_ascii=True))
        return
    if args.nulls<199:
        raise ValueError('at least199 matched nulls')
    start=time.monotonic()
    tests=self_test()
    paths=dict(english=ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
               finnish=ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt')
    models={name:source_model(path.read_text('utf-8-sig')) for name,path in paths.items()}
    message_path=ROOT/'data/derived/messages.json'
    raw=message_path.read_bytes()
    packet=json.loads(raw)
    assert set(v for m in packet['messages'].values() for v in m['values'])==set(range(83))
    identity=list(range(83))
    digit_inputs=frames(packet,identity)
    length_menu={framing:{language:[math.floor(len(frame)*math.log2(5)/model['entropy'])
                                    for frame in seqs] for language,model in models.items()}
                 for framing,seqs in digit_inputs.items()}
    actual,settings=evaluate(packet,identity,models,True)
    rng=random.Random(SEED)
    nulls=[]
    for trial in range(args.nulls):
        relabel=identity.copy()
        rng.shuffle(relabel)
        result,_=evaluate(packet,relabel,models)
        nulls.append(result[0])
        if (trial+1)%25==0:
            print('A32 nulls %d/%d'%(trial+1,args.nulls),flush=True)
    exceed=sum(x>=actual[0]-1e-12 for x in nulls)
    p=(exceed+1)/(args.nulls+1)
    result=dict(id='A32',date='2026-10-10',tier=1,status='SIGNAL' if p<=.01 else 'NOTHING',
                primary_maximum=actual[0],whole_menu_max_null_p=p,exceedances=exceed,
                winner=actual[1],whole_menu_cases=36,null_replicates=args.nulls,
                null_mean=sum(nulls)/args.nulls,null_maximum=max(nulls),
                retained_digits=sum(map(len,digit_inputs['canonical_body'])),
                frame_counts={name:len(seqs) for name,seqs in digit_inputs.items()},
                elapsed_seconds=time.monotonic()-start,self_tests=tests,
                limits=protocol(args.nulls)['limits'])
    out=ROOT/args.out
    generated=out/'generated'
    write_json(generated/'setting_scores.json',settings)
    write_json(generated/'null_maxima.json',dict(primary=nulls))
    write_json(generated/'source_models_and_lengths.json',
               dict(models={name:m['metadata'] for name,m in models.items()},capacity_lengths=length_menu))
    manifest=[]
    for path in [generated/'setting_scores.json',generated/'null_maxima.json',
                 generated/'source_models_and_lengths.json']:
        data=path.read_bytes()
        manifest.append(dict(path=path.relative_to(out).as_posix(),bytes=len(data),sha256=sha(data)))
    prior=[REPOSITORY/'notes/IDEAS.md',REPOSITORY/'data/research-map.json',
           REPOSITORY/'scripts/tier1_music.py',REPOSITORY/'scripts/tier1_themes.py']
    inputs=dict(messages=dict(path='data/derived/messages.json',bytes=len(raw),sha256=sha(raw),
                              names=list(packet['messages']),all_nine_previously_exposed=True),
                corpora={name:dict(path=path.relative_to(ROOT).as_posix(),bytes=len(path.read_bytes()),
                                   sha256=sha(path.read_bytes()),model=models[name]['metadata'])
                         for name,path in paths.items()},
                prior_and_definitions=[dict(path=str(path),sha256=sha(path.read_bytes())) for path in prior],
                script_sha256=sha(Path(__file__).read_bytes()),protocol=protocol(args.nulls),
                generated_manifest=manifest)
    write_json(out/'INPUTS.json',inputs)
    write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':
    main()
