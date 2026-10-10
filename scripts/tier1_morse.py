"""Tier 1 A01: absolute eye orientations as Morse, matched-label null.

Execution is opt-in with --run. Without it, print the bounded menu only and do
not read or score messages. All nine messages are known, not held out.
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
SEED = 202610100801
PREFIX_LABELS = 16
# Fixed International Morse letters and decimal digits. No punctuation,
# prosigns or extended accented-letter tables are searched.
LETTERS = {
    'a':'.-', 'b':'-...', 'c':'-.-.', 'd':'-..', 'e':'.', 'f':'..-.',
    'g':'--.', 'h':'....', 'i':'..', 'j':'.---', 'k':'-.-', 'l':'.-..',
    'm':'--', 'n':'-.', 'o':'---', 'p':'.--.', 'q':'--.-', 'r':'.-.',
    's':'...', 't':'-', 'u':'..-', 'v':'...-', 'w':'.--', 'x':'-..-',
    'y':'-.--', 'z':'--..',
}
DIGITS = dict(zip('1234567890', ['.----','..---','...--','....-','.....',
                              '-....','--...','---..','----.','-----']))
MORSE = {v:k for k,v in (LETTERS | DIGITS).items()}
INVALID_LOG = math.log(1e-6)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def write_json(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, indent=2, ensure_ascii=False)+'\n', encoding='utf8', newline='\n')


def menu():
    return [{'dot_directions':[d for d in range(1,5) if mask & (1 << (d-1))],
             'dash_directions':[d for d in range(1,5) if not mask & (1 << (d-1))],
             'dot_mask':mask, 'reading':reading, 'framing':framing}
            for mask in range(1,15)
            for reading in ['forward','reverse']
            for framing in ['rows','message']]


def protocol(nulls=199):
    return {'id':'A01','tier':1,'hypothesis':'Absolute eye orientations encode Morse with centre separating letters.',
            'expected':'The common setting produces valid Morse runs and English/Finnish decoded character structure beyond matched label relabelings.',
            'settings':menu(),'mapping_settings':len(menu()),'corpus_settings':2,
            'centre_rule':'Orientation 0 terminates a letter. Consecutive centre eyes create no token.',
            'morse_alphabet':LETTERS | DIGITS,'excluded_prefix_canonical_labels':PREFIX_LABELS,
            'prefix_removal':'Remove the physical eye cells belonging to the first 16 canonical physical trigrams in each message, before any traversal. Remaining cells keep original row/column order.',
            'framing':'Row framing resets at each remaining physical row. Message framing concatenates remaining physical rows left-to-right/top-to-bottom without added separators.',
            'reading':'Reverse every framed sequence in reverse settings. All nonempty dot/dash runs, including framing-edge runs, are decoded; nothing else is dropped.',
            'primary':'Maximum across 56 settings and 2 corpora of mean smoothed corpus log-likelihood per Morse token. Invalid codes and decimal digits receive fixed log(1e-6); they reset language context. Valid letters use unigram at starts and conditional bigram thereafter.',
            'syntax_diagnostic':'Maximum valid-code fraction across all 56 settings, reported with its own whole-menu null p; primary winner syntax also reported.',
            'language_model':'ASCII-folded a-z stream from exact named English/Finnish Kalevala files; unigram and conditional bigram add-0.5 smoothing. No word segmentation or language-model tuning.',
            'null':'One common uniform permutation of canonical labels 0..82, shared across all nine messages and settings. Convert permuted values to three base-5 digits with leading zeros, reconstruct original triangle cells, remove the same prefix cells and reapply complete menu.',
            'preserved_by_null':'Canonical label equality, shared labels/prefix structure, no adjacent canonical repeats, canonical length and physical triangle geometry. Individual orientation frequencies are not fixed.',
            'null_replicates':nulls,'seed':SEED,'p_rule':'(1 + null maxima >= actual maximum) / (1 + null replicates)',
            'decision':'SIGNAL if primary whole-menu empirical p <= 0.01; NOTHING otherwise. Syntax p is diagnostic, not a separate promotion gate.',
            'limits':['Finite Morse partition/framing menu, not a cipher-family exclusion.',
                      'All nine messages were previously exposed; no held-out or blind validation.',
                      'No punctuation, prosigns, extended Finnish Morse alphabet, word boundaries or phase search.',
                      'Common label null preserves symbol structure but changes physical digit statistics.'],
            'run_command':'python scripts/tier1_morse.py --run --nulls '+str(nulls),
            'dependency':'Python 3.12 standard library only','actual_execution':'Requires explicit --run; preparation/description does not read messages.'}


def ascii_letters(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if 'a' <= c <= 'z')


def language_model(s):
    a=ascii_letters(s);u=Counter(a);b=Counter(zip(a,a[1:]));o=Counter(a[:-1])
    unigram={c:math.log((u[c]+.5)/(len(a)+13)) for c in LETTERS}
    bigram={(x,y):math.log((b[(x,y)]+.5)/(o[x]+13)) for x in LETTERS for y in LETTERS}
    return unigram,bigram,{'letters':len(a),'normalized_sha256':sha(a.encode())}


def reconstructed_rows(packet, permutation, exclude_prefix=PREFIX_LABELS):
    messages=[]
    for name,m in packet['messages'].items():
        rows=[[None]*len(r) for r in m['rows']]
        occupied=set()
        for index,t in enumerate(m['trigrams']):
            if index != t['index'] or t['value'] != m['values'][index]:
                raise ValueError('canonical physical-trigram order mismatch')
            v=permutation[t['value']];digits=[v//25,(v//5)%5,v%5]
            if t['value'] != sum(d*5**(2-i) for i,d in enumerate(t['digits'])):
                raise ValueError('source digits/value mismatch')
            for (r,c),d in zip(t['coordinates'],digits):
                if (r,c) in occupied:raise ValueError('overlapping physical trigrams')
                occupied.add((r,c))
                if index>=exclude_prefix:rows[r][c]=d
        if len(occupied)!=sum(map(len,m['rows'])):raise ValueError('uncovered physical cells')
        messages.append([[d for d in row if d is not None] for row in rows])
    return messages


def frames(messages, framing, reading):
    out=[]
    for rows in messages:
        seqs=rows if framing=='rows' else [[d for row in rows for d in row]]
        out.extend([list(reversed(s)) if reading=='reverse' else s for s in seqs if s])
    return out


def decode_frame(a, mask):
    out=[];token=[]
    for d in a:
        if d==0:
            if token:out.append(MORSE.get(''.join(token),'?'));token=[]
        else:token.append('.' if mask & (1 << (d-1)) else '-')
    if token:out.append(MORSE.get(''.join(token),'?'))
    return ''.join(out)


def likelihood(decoded, unigram, bigram):
    total=0.;n=0
    for frame in decoded:
        previous=None
        for c in frame:
            n+=1
            if c not in LETTERS:
                total+=INVALID_LOG;previous=None
            else:
                total += unigram[c] if previous is None else bigram[(previous,c)]
                previous=c
    return total/n if n else -float('inf')


def evaluate(messages, models, keep=False):
    primary=(-float('inf'),None);syntax=(-float('inf'),None);rows=[]
    cached={(framing,reading):frames(messages,framing,reading)
            for framing in ['rows','message'] for reading in ['forward','reverse']}
    for m in menu():
        decoded=[decode_frame(f,m['dot_mask']) for f in cached[(m['framing'],m['reading'])]]
        n=sum(map(len,decoded));valid=sum(c!='?' for f in decoded for c in f)
        letter_count=sum(c in LETTERS for f in decoded for c in f)
        syntax_score=valid/n if n else 0.
        detail=m | {'tokens':n,'valid_tokens':valid,'letter_tokens':letter_count,
                    'valid_fraction':syntax_score,'letter_fraction':letter_count/n if n else 0.}
        if syntax_score>syntax[0]:syntax=(syntax_score,detail)
        for lang,(u,b,meta) in models.items():
            s=likelihood(decoded,u,b)
            item=detail | {'corpus':lang,'score':s}
            if s>primary[0]:primary=(s,item | {'preview_frames':decoded[:6]})
            if keep:rows.append(item)
    return primary,syntax,rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',action='store_true',help='Explicitly execute actual-input/null screen.')
    ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--out',type=Path,default=Path('results/tier1_morse_20261010'))
    args=ap.parse_args()
    if not args.run:
        print(json.dumps(protocol(args.nulls),indent=2,ensure_ascii=False));return
    if args.nulls<199:raise ValueError('at least 199 matched nulls required')
    started=time.time();mp=ROOT/'data/derived/messages.json';raw=mp.read_bytes();packet=json.loads(raw)
    if set(v for m in packet['messages'].values() for v in m['values'])!=set(range(83)):
        raise ValueError('unexpected canonical label support')
    cps={'english':ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
         'finnish':ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    models={k:language_model(p.read_text('utf8')) for k,p in cps.items()}
    identity=list(range(83))
    # Verify reconstruction against every original physical cell before masking.
    original=reconstructed_rows(packet,identity,0)
    if original!=[m['rows'] for m in packet['messages'].values()]:
        raise ValueError('identity reconstruction differs from physical grid')
    actual_rows=reconstructed_rows(packet,identity)
    actual,syntax,settings=evaluate(actual_rows,models,True)
    primary_nulls=[];syntax_nulls=[];rng=random.Random(SEED)
    for no in range(args.nulls):
        p=identity.copy();rng.shuffle(p)
        n,ns,_=evaluate(reconstructed_rows(packet,p),models)
        primary_nulls.append(n[0]);syntax_nulls.append(ns[0])
        if (no+1)%50==0:print('A01 nulls',no+1,flush=True)
    pvalue=(1+sum(v>=actual[0] for v in primary_nulls))/(args.nulls+1)
    syntax_p=(1+sum(v>=syntax[0] for v in syntax_nulls))/(args.nulls+1)
    result={'id':'A01','date':'2026-10-10','tier':1,'status':'SIGNAL' if pvalue<=.01 else 'NOTHING',
            'primary_maximum':actual[0],'primary_max_null_p':pvalue,'primary_winner':actual[1],
            'syntax_maximum':syntax[0],'syntax_max_null_p':syntax_p,'syntax_winner':syntax[1],
            'null_replicates':args.nulls,'primary_null_maximum':max(primary_nulls),
            'primary_null_mean':sum(primary_nulls)/args.nulls,
            'retained_physical_cells':sum(len(r) for rows in actual_rows for r in rows),
            'mapping_settings':len(menu()),'corpus_settings':len(models),'elapsed_seconds':time.time()-started,
            'limits':protocol(args.nulls)['limits']}
    out=ROOT/args.out;generated=out/'generated'
    write_json(generated/'null_maxima.json',{'primary':primary_nulls,'syntax':syntax_nulls})
    write_json(generated/'setting_scores.json',settings)
    manifest=[]
    for p in [generated/'null_maxima.json',generated/'setting_scores.json']:
        b=p.read_bytes();manifest.append({'path':str(p.relative_to(out)).replace('\\','/'),'bytes':len(b),'sha256':sha(b)})
    inputs={'messages':{'path':'data/derived/messages.json','sha256':sha(raw),'names':list(packet['messages']),
                         'all_nine_previously_exposed':True},
            'corpora':{k:{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p.read_bytes()),
                          'model':models[k][2]} for k,p in cps.items()},
            'script_sha256':sha(Path(__file__).read_bytes()),'protocol':protocol(args.nulls),
            'generated_manifest':manifest,
            'prior_check':'No Morse-named entry found in exact data/research-map.json and root notes/IDEAS.md during preparation. Existing Bacon binary-framing tests were not repeated.'}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
