"""A03 stateful ITA2 language screen, distinct from old Bacon range checks.

Run only after the coordinator authorizes GO:
  python scripts/tier1_ita2.py --run --nulls 199 --seed 20261013
No private input, original first-eight packet, source fitting or recovery solver.
"""
from __future__ import annotations

import argparse
from array import array
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import re
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/tier1_ita2_20261010'
LEDGER = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\notes\IDEAS.md')
ALLOW = [ROOT/'data/derived/messages.json', ROOT/'data/research-map.json', LEDGER,
         ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
         ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt',
         ROOT/'notes/BACON_ORIENTATION_SCREEN.md',
         ROOT/'results/bacon_orientation_actual_v1/STARTED.json',
         ROOT/'results/bacon_orientation_actual_v1/COMPLETION.json']
SOURCE_URL = 'https://www.itu.int/rec/dologin_pub.asp?id=T-REC-S.1-199303-I!!PDF-E&lang=e&type=items'
TRIM = 16
# Table1/S.1, transmitted element1 first; A=0, Z=1 (§3.2).
# F/G/H coding read columnwise from the primary source's brace-grouped rows.
# Figure positions F/G/H are national/private choices, never guessed here.
TABLE_ROWS = [
    ('A','-','11000'), ('B','?','10011'), ('C',':','01110'), ('D','WRU','10010'),
    ('E','3','10000'), ('F','UNKNOWN','10110'), ('G','UNKNOWN','01011'), ('H','UNKNOWN','00101'),
    ('I','8','01100'), ('J','BEL','11010'), ('K','(','11110'), ('L',')','01001'),
    ('M','.','00111'), ('N',',','00110'), ('O','9','00011'), ('P','0','01101'),
    ('Q','1','11101'), ('R','4','01010'), ('S',"'",'10100'), ('T','5','00001'),
    ('U','7','11100'), ('V','=','01111'), ('W','2','11001'), ('X','/','10111'),
    ('Y','6','10101'), ('Z','+','10001'), ('CR','CR','00010'), ('LF','LF','01000'),
    ('LTRS','LTRS','11111'), ('FIGS','FIGS','11011'), ('SPACE','SPACE','00100'), ('NUL','NUL','00000')]
TABLE = {sum(int(b)<<i for i,b in enumerate(bits)): (letters,figures) for letters,figures,bits in TABLE_ROWS}
ALPH = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-?:()/.',+="
IDS = {c:i for i,c in enumerate(ALPH)}
V = len(ALPH)


def receipt(path):
    raw = path.read_bytes()
    normalized = raw.decode('utf-8').replace('\r\n','\n').replace('\r','\n').encode('utf-8')
    return {'path':str(path), 'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest(),
            'normalized_utf8_lf_sha256':hashlib.sha256(normalized).hexdigest()}


def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def normalize(text):
    text = text.replace('\u2019',"'").replace('\u2018',"'").replace('\u2013','-').replace('\u2014','-')
    text = unicodedata.normalize('NFKD',text.upper())
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = ''.join(c if c in IDS else ' ' for c in text)
    return re.sub(' +',' ',text).strip()


def train(path):
    text = path.read_text(encoding='utf-8-sig')
    start = re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG.*?\*\*\*',text,re.I|re.S)
    if start:
        text = text[start.end():]
    end = re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
    if end:
        text = text[:end.start()]
    normalized = normalize(text)
    ids = [IDS[c] for c in normalized]
    uni, bi, tri = Counter(ids), Counter(zip(ids,ids[1:])), Counter(zip(ids,ids[1:],ids[2:]))
    context = Counter()
    for (a,b,c),n in tri.items():
        context[a,b] += n
    alpha = .25
    lookup = array('f')
    for a in range(V):
        for b in range(V):
            den = context[a,b]+alpha*V
            lookup.extend(math.log((tri[a,b,c]+alpha)/den)+math.log(V) for c in range(V))
    return lookup, {'normalized_characters':len(ids),'alphabet_size':V,'smoothing':alpha,
                    'start_gutenberg_marker_removed':bool(start),'end_gutenberg_marker_removed':bool(end)}


def language_control(path,lookup):
    # Training-source diagnostic, explicitly not an independent or planted-key test.
    text=normalize(path.read_text(encoding='utf-8-sig'))[20000:20200]
    counts={'printed':len(text),'letters':sum(c.isalpha() for c in text),'nonprinting':0,'unknown':0}
    score=language_score(text,counts,len(text),lookup)
    rng=random.Random(20261014)
    null=[language_score(''.join(rng.sample(text,len(text))),counts,len(text),lookup) for _ in range(99)]
    return {'scope':'Training-corpus character-window sanitycheck, not independent validation.',
            'normalized_source_offset':20000,'characters':len(text),'shuffle_seed':20261014,
            'plaintext_score':score,'count_matched_shuffle_mean':sum(null)/len(null),
            'count_matched_shuffle_ge':sum(s>=score for s in null),'shuffle_trials':99}


def decode(codes, initial):
    figures = initial == 'FIGURES'
    out = []
    counts = Counter()
    shifts = 0
    for code in codes:
        letter,figure = TABLE[code]
        token = figure if figures else letter
        if letter in ['LTRS','FIGS']:
            figures = letter == 'FIGS'
            shifts += 1
            counts['nonprinting'] += 1
        elif token in ['WRU','BEL','NUL']:
            counts[token] += 1
            counts['nonprinting'] += 1
        elif token == 'UNKNOWN':
            counts['unknown'] += 1
        elif token in ['CR','LF','SPACE']:
            out.append(' ')
            counts['printed'] += 1
        else:
            out.append(token)
            counts['printed'] += 1
            counts['letters'] += token.isalpha()
            counts['figures'] += token.isdigit()
    return re.sub(' +',' ',''.join(out)).strip(), counts, shifts


def language_score(text,counts,groups,lookup):
    # Guard short/mostly-deleted output; unknown national positions are penalized.
    if counts['printed'] < .6*groups or counts['letters'] < .5*counts['printed'] or len(text)<20:
        return -1e6
    a = b = 0
    llr = 0
    for char in text:
        c = IDS[char]
        llr += lookup[(a*V+b)*V+c]
        a,b = b,c
    return (llr-2*counts['nonprinting']-3*counts['unknown'])/groups


def candidates(values,lookups,retain=False):
    # Standard serial significance only; complete-stream reversal is a separate setting.
    # One classifier/direction/phase/initial state shared across allnine bodies.
    streams = [[d for v in vs[TRIM:] for d in [v//25,(v//5)%5,v%5]] for vs in values]
    records = []
    best_by_language = {language: {'score':-math.inf} for language in lookups}
    for mask in range(1,31):
        classifier = [(mask>>d)&1 for d in range(5)]
        bitstreams = [[classifier[d] for d in stream] for stream in streams]
        for direction in ['forward','reverse']:
            reading = bitstreams if direction=='forward' else [list(reversed(bits)) for bits in bitstreams]
            for phase in range(5):
                codes = [[sum(bits[j+k]<<k for k in range(5)) for j in range(phase,len(bits)-4,5)] for bits in reading]
                for initial in ['LETTERS','FIGURES']:
                    decoded = [decode(cs,initial) for cs in codes]
                    for language,lookup in lookups.items():
                        scores = [language_score(text,counts,len(cs),lookup) for (text,counts,_),cs in zip(decoded,codes)]
                        score = sum(scores)/len(scores)
                        positive = sum(s>0 for s in scores)
                        item = {'classifier':classifier,'mask':mask,'direction':direction,'phase':phase,'initial':initial,
                                'language':language,'score':score,'positive_messages':positive,'body_scores':scores}
                        if score > best_by_language[language]['score']:
                            best_by_language[language] = {**item,'texts':[t for t,_,_ in decoded],
                                'counts':[dict(c) for _,c,_ in decoded],'shifts':[s for _,_,s in decoded],
                                'group_counts':list(map(len,codes))}
                        if retain:
                            records.append(item)
    return best_by_language,records


def parser_controls():
    assert len(TABLE)==32
    # Primary table checks plus explicit persistent shifts, not an invalid-code test.
    assert TABLE[1]==('E','3') and TABLE[3]==('A','-') and TABLE[27]==('FIGS','FIGS') and TABLE[31]==('LTRS','LTRS')
    text,counters,shifts=decode([31,3,27,23,19,31,25], 'LETTERS')
    assert text=='A12B' and shifts==3 and counters['letters']==2 and counters['figures']==2
    text,counters,_=decode([27,13,26,20,31,13,26,20], 'LETTERS')
    assert text=='FGH' and counters['unknown']==3
    return {'table_codes':32,'stateful_control':'LTRS A FIGS 1 2 LTRS B -> A12B',
            'national_figure_control':'FIGS F G H ->3 UNKNOWN; LTRS F G H ->FGH'}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',action='store_true',help='Explicit coordinator GO is required before use.')
    parser.add_argument('--nulls',type=int,default=199)
    parser.add_argument('--seed',type=int,default=20261013)
    args=parser.parse_args()
    if not args.run:
        print('Prepared A03. No Eye input or language model opened. Await coordinator GO before --run.')
        return
    start=time.perf_counter()
    OUT.mkdir(parents=True,exist_ok=True)
    source=receipt(Path(__file__))
    protocol={'id':'A03','date':'2026-10-10','tier':1,'hypothesis':'A binary eye classifier encodes stateful ITA2 language via LETTERS/FIGURES shifts.',
        'expected':'One common setting yields corpus-supported language acrossmessages beyond the same complete random-label menu.',
        'owned_paths':['scripts/tier1_ita2.py','results/tier1_ita2_20261010/**'],
        'input_allowlist':[receipt(p) for p in ALLOW], 'source':source,
        'primary_table':{'url':SOURCE_URL,'document':'ITU-T S.1 (03/1993)','approval_date':'1993-03-12','pdf_table_page_zero_based':6,
                        'facts':'A=0/Z=1; serial code element1 first; persistent letter/figure shifts; F/G/H figure slots national/private unspecified.'},
        'distinct_from_prior':'The named Bacon nodes only test fixed24-entry range membership and permit/deny framed syntax; this screen uses all32 ITA2 combinations, persistent LETTERS/FIGURES state and corpus language scores. No code24..31 validity screen repeated.',
        'menu':{'classifiers':30,'directions':['forward','reverse'],'phases':list(range(5)),'initial_states':['LETTERS','FIGURES'],
                'languages':['English','Finnish'],'setting_language_pairs':1200,'shared_across_all_nine':True,'serial_first_bit_weight':1},
        'prefix_trim':TRIM,'carrier':'Canonical label expansion to3 base5digits; leadingzero retained; last incomplete5bit word discarded.',
        'score':'Average across9 bodies of (sum smoothedtrigram logprobability relative to fixeduniform48-character reference -2*nonprinting words -3*unknown national positions)/complete groups. Require eachbody>=60%printed,>=50%of printed alphabetic, normalizedlength>=20 or sentinel-1e6.',
        'normalization':'NFKD ASCII uppercase, Finnish diacritics transliterated; fixed ITA2 printed repertoire; whitespace collapsed; Gutenberg marked header/footer trimmed.',
        'null':'One common uniformly random83-label permutation, followed by same carrier/mapping/fullmenu; preserves equality/noadjacent-repeat/sharedheader/length.',
        'seed':args.seed,'nulls':args.nulls,'selection':'Fullmenu maximum across1200 setting/language pairs in target and eachnull.',
        'signal_rule':'Menu empiricalp<=.01, targetscore>0, and>=6of9 bodies positive at the selectedsetting; otherwise NOTHING. Pretty fragments do not qualify.',
        'public_all_nine':True,'reserved_access':False,'blind_claim':False,'prior_all_nine':'All nine and mod101/header facts historically exposed; no fresh ninth-message claim.',
        'limitations':'Finite syntax/language menu; no cryptographic family exclusion, key recovery, historical attribution or game link.'}
    write(OUT/'INPUTS.json',protocol)
    controls=parser_controls()
    raw=json.loads((ROOT/'data/derived/messages.json').read_text(encoding='utf-8'))
    names=list(raw['messages'])
    values=[raw['messages'][n]['values'] for n in names]
    lookups={}
    models={}
    for language,path in [('English',ALLOW[3]),('Finnish',ALLOW[4])]:
        lookups[language],models[language]=train(path)
        controls[language+'_language_sanity']=language_control(path,lookups[language])
    target,records=candidates(values,lookups,True)
    selected=max(target.values(),key=lambda item:item['score'])
    rng=random.Random(args.seed)
    nullscores=[]
    for i in range(args.nulls):
        mapping=list(range(83)); rng.shuffle(mapping)
        bank,_=candidates([[mapping[v] for v in vs] for vs in values],lookups)
        nullscores.append(max(item['score'] for item in bank.values()))
        if i%20==0:
            print(f'null {i+1}/{args.nulls}; elapsed {time.perf_counter()-start:.1f}s',flush=True)
    ge=sum(s>=selected['score']-1e-12 for s in nullscores)
    p=(ge+1)/(args.nulls+1)
    signal=p<=.01 and selected['score']>0 and selected['positive_messages']>=6
    result={'id':'A03','tier':1,'status':'SIGNAL' if signal else 'NOTHING','menu_count':1200,
        'nulls':args.nulls,'seed':args.seed,'menu_p':p,'null_max_ge_count':ge,'selected':selected,
        'message_order':names,'best_by_language':target,'models':models,'controls':controls,
        'null_max_scores':nullscores,'candidate_records':records,'elapsed_seconds':time.perf_counter()-start,
        'source':source,'regenerate':f'python scripts/tier1_ita2.py --run --nulls {args.nulls} --seed {args.seed}',
        'scorer_erratum':'PRELIMINARY_SCORE_ERRATUM.json preserves the initial unigram-reference run and the approved correction. Menu/seed/nullcount unchanged; no further tuning.',
        'dependencies':'Python3.12 standard library only','limitation':protocol['limitations']}
    write(OUT/'RESULT.json',result)
    print(result['status'],'p',p,'ge',ge,'score',selected['score'],'positive',selected['positive_messages'],flush=True)


if __name__=='__main__':
    main()
