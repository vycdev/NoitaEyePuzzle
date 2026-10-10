"""Tier 1 A13: fixed phone/numeric keypad navigation and centre selection.

T9 ambiguity is summed by a fixed corpus Markov model, never optimized into a
secret key or selected plaintext. Strict multi-tap is a separate fixed reading.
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
import sys
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
RESEARCH_ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SOURCE_URL='https://www.itu.int/rec/T-REC-E.161-200102-I/en'
SOURCE_PDF='https://www.itu.int/rec/dologin_pub.asp?id=T-REC-E.161-200102-I!!PDF-E&lang=e&type=items'
KEY_LETTERS={1:'',2:'abc',3:'def',4:'ghi',5:'jkl',6:'mno',7:'pqrs',8:'tuv',9:'wxyz'}
GROUPS={k:[ord(c)-97 for c in v] for k,v in KEY_LETTERS.items()}
LAYOUTS={'phone':[[1,2,3],[4,5,6],[7,8,9]],'numeric':[[7,8,9],[4,5,6],[1,2,3]]}
MOVES={1:(-1,0),2:(0,1),3:(1,0),4:(0,-1)}
PREFIX=16
SEED=202610101013
INVALID_LOG=math.log(1e-6)


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')


def helper():
    sys.dont_write_bytecode=True
    p=ROOT/'scripts/tier1_morse.py'
    spec=importlib.util.spec_from_file_location('keypad_geometry_helper',p)
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    return h,p


def menu():
    return [{'layout':layout,'start_key':start,'boundary':boundary,'reading':reading,'framing':framing}
            for layout in LAYOUTS for start in range(1,10)
            for boundary in ['wrap','stay'] for reading in ['forward','reverse']
            for framing in ['canonical_message','physical_message','physical_rows']]


def frames(packet,permutation,h,framing,reading):
    if framing=='canonical_message':
        out=[]
        for m in packet['messages'].values():
            a=[]
            for x in m['values'][PREFIX:]:
                v=permutation[x];a.extend([v//25,(v//5)%5,v%5])
            out.append(a)
    else:
        messages=h.reconstructed_rows(packet,permutation,PREFIX)
        out=[]
        for rows in messages:
            if framing=='physical_rows':out.extend([r for r in rows if r])
            else:out.append([d for r in rows for d in r])
    return [list(reversed(a)) if reading=='reverse' else a for a in out]


def navigate(a,m):
    grid=LAYOUTS[m['layout']]
    r,c=next((r,c) for r in range(3) for c in range(3) if grid[r][c]==m['start_key'])
    t9=[];tap=[];run_key=None;run_count=0;illegal=0
    def emit_run():
        if run_key is not None:
            g=GROUPS[run_key]
            tap.append(g[run_count-1] if 1<=run_count<=len(g) else -1)
    for d in a:
        if d==0:
            key=grid[r][c];t9.append(key)
            run_key=key;run_count+=1
        else:
            emit_run();run_key=None;run_count=0
            dr,dc=MOVES[d];nr,nc=r+dr,c+dc
            if not(0<=nr<3 and 0<=nc<3):illegal+=1
            if m['boundary']=='wrap':r,c=nr%3,nc%3
            elif 0<=nr<3 and 0<=nc<3:r,c=nr,nc
            # Clamp and ignored illegal unit-cardinal moves both leave current cell.
    emit_run()
    return tuple(t9),tuple(tap),illegal


def letters(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if 'a'<=c<='z')


def language_model(s):
    a=[ord(c)-97 for c in letters(s)];u=Counter(a);b=Counter(zip(a,a[1:]));o=Counter(a[:-1]);alpha=.5
    pi=[(u[c]+alpha)/(len(a)+26*alpha) for c in range(26)]
    trans=[[ (b[(p,c)]+alpha)/(o[p]+26*alpha) for c in range(26)] for p in range(26)]
    return pi,trans,{'letters':len(a),'normalized_sha256':sha(''.join(chr(c+97) for c in a).encode())}


def t9_frame_score(keys,pi,trans):
    total=0.;previous_group=None;previous_weights=None
    for key in keys:
        group=GROUPS[key]
        if not group:
            total+=INVALID_LOG;previous_group=None;previous_weights=None;continue
        if previous_group is None:weights=[pi[c] for c in group]
        else:
            weights=[sum(w*trans[p][c] for p,w in zip(previous_group,previous_weights)) for c in group]
        z=sum(weights);total+=math.log(z)
        previous_group=group;previous_weights=[w/z for w in weights]
    return total


def tap_frame_score(chars,pi,trans):
    total=0.;previous=None
    for c in chars:
        if c<0:total+=INVALID_LOG;previous=None
        else:
            total+=math.log(pi[c] if previous is None else trans[previous][c]);previous=c
    return total


def evaluate(packet,permutation,h,models,keep=False):
    frame_cache={(f,r):frames(packet,permutation,h,f,r) for f in ['canonical_message','physical_message','physical_rows'] for r in ['forward','reverse']}
    maxima={'t9':(-float('inf'),None),'multitap':(-float('inf'),None)};settings=[]
    caches={lang:{'t9':{},'multitap':{}} for lang in models}
    for m in menu():
        outputs=[navigate(a,m) for a in frame_cache[(m['framing'],m['reading'])]]
        modes={'t9':[x[0] for x in outputs],'multitap':[x[1] for x in outputs]}
        for mode,seqs in modes.items():
            n=sum(map(len,seqs))
            if not n:continue
            valid=sum((x!=1 if mode=='t9' else x>=0) for a in seqs for x in a)
            detail=m | {'selection_rule':mode,'emitted_tokens':n,'valid_letter_tokens':valid,'valid_fraction':valid/n,
                        'off_grid_move_attempts':sum(x[2] for x in outputs)}
            for lang,(pi,trans,meta) in models.items():
                cache=caches[lang][mode];score_sum=0.
                for seq in seqs:
                    if seq not in cache:cache[seq]=t9_frame_score(seq,pi,trans) if mode=='t9' else tap_frame_score(seq,pi,trans)
                    score_sum+=cache[seq]
                score=score_sum/n;item=detail | {'corpus':lang,'mean_log_likelihood':score}
                if score>maxima[mode][0]:
                    preview=[''.join(str(x) for x in a[:80]) if mode=='t9' else ''.join(chr(x+97) if x>=0 else '?' for x in a[:80]) for a in seqs[:2]]
                    maxima[mode]=(score,item | {'preview':preview,'preview_type':'key digits only; no inferred plaintext' if mode=='t9' else 'fixed strict-multitap characters'})
                if keep:settings.append(item)
    return maxima,settings


def combined_test(actual,nulls):
    series={mode:[actual[mode][0]]+[x[mode] for x in nulls] for mode in actual}
    scales={};zseries={}
    for mode,a in series.items():
        mean=sum(a)/len(a);sd=math.sqrt(sum((x-mean)**2 for x in a)/len(a))
        scales[mode]={'symmetric_mean_including_actual':mean,'symmetric_sd_including_actual':sd}
        zseries[mode]=[(x-mean)/sd if sd else 0. for x in a]
    combined=[max(zseries[mode][i] for mode in series) for i in range(len(nulls)+1)]
    p=(1+sum(x>=combined[0]-1e-12 for x in combined[1:]))/(len(nulls)+1)
    return p,combined,scales,zseries


def protocol(nulls):
    return {'id':'A13','tier':1,'hypothesis':'Absolute directions navigate a fixed keypad; centre eyes select letters.',
            'source':{'title':'ITU-T Recommendation E.161(02/2001)','url':SOURCE_URL,'pdf_url':SOURCE_PDF,'approved':'2001-02-02','accessed':'2026-10-10',
                      'scope':'Letter allocation2.2; phone arrangement3.1.1; first/third row interchange exception for numeric terminals.'},
            'key_letters':KEY_LETTERS,'layouts':LAYOUTS,'directions':MOVES,'centre':0,'starts':list(range(1,10)),
            'boundary_rules':['wrap toroidally','stay on off-grid attempt(clamp and drop equivalent for one-step cardinal moves)'],
            'readings':['forward','reverse each frame'],'framings':['canonical digit order,reset per message','physical row-major,reset per message','physical rows,reset per row'],
            'navigation_settings':len(menu()),'selection_rules':2,'corpus_candidates':2,
            't9':'Each centre emits its fixed key letter-class. Sum all consistent character strings by Markov dynamic programming; do not maximize over letters or choose a key. Key1 has no letters and receives fixed log(1e-6),resetting language context.',
            'multitap':'A maximal consecutive centre run emits letter index runlength-1 of current key. Any arrow ends the run,including off-grid arrows; overflow/key1 emits invalid token(log1e-6) and resets language context. No cycling or timeout search.',
            'language_model':'ASCII-folded a-z stream from exact named English/Finnish Kalevala corpora,add0.5 unigram and conditional-bigram smoothing. Context resets per navigation frame.',
            'primary':'For each selection rule maximize mean per-emitted-token log-likelihood across fixed navigation/corpus menu. Standardize the two rule maxima symmetrically over actual+199 null samples; take their maximum. Rank actual full-menu maximum against the same null maxima.',
            'standardization':'Mean/population SD computed using every sample identically,including actual; no fitted weights or Gaussian p-value. Empirical rank p only.',
            'null':'A common uniform permutation0..82 across all nine messages. Reconstruct replacement values into original physical trigrams with leading zeros,remove cells/labels of first16canonical trigrams per message,then reapply the full menu.',
            'preserved':'Label equality,canonical lengths,shared label structure,no adjacent canonical repeats,triangle geometry. Orientation counts and navigation traces may change.',
            'null_replicates':nulls,'seed':SEED,'p_rule':'(1+combined null maximum >= actual maximum)/(1+nulls),1e-12 conservative tie tolerance.',
            'decision':'Tier1 SIGNAL only if combined full-menu p<=.01; NOTHING otherwise. Valid key sequences alone are not evidence.',
            'limits':['No word dictionary,beam search,unknown9-symbol key,optimized plaintext,language-specific keypad or arbitrary start schedule.',
                      'Key1 punctuation and key0/extra telephone rows are outside the fixed3x3 screen.',
                      'All nine known inputs; finite exploratory menu,not a general keypad/family exclusion.'],
            'dependency':'Python3.12 standard library plus exact owned tier1_morse.py geometry helper definitions',
            'regenerate':'python scripts/tier1_keypad.py --nulls '+str(nulls)}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--out',type=Path,default=Path('results/tier1_keypad_20261010'));args=ap.parse_args()
    if args.nulls<199:raise ValueError('at least199 common-label nulls')
    started=time.time();h,hp=helper();mp=ROOT/'data/derived/messages.json';packet=json.loads(mp.read_text('utf8'))
    if packet['orientation_labels']!=['center','up','right','down','left']:raise ValueError('direction convention changed')
    identity=list(range(83))
    if h.reconstructed_rows(packet,identity,0)!=[m['rows'] for m in packet['messages'].values()]:raise ValueError('identity reconstruction failed')
    paths={'english':ROOT/'data/reference_texts/kalevala_english_pg5186.txt','finnish':ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    models={k:language_model(p.read_text('utf8')) for k,p in paths.items()}
    actual,settings=evaluate(packet,identity,h,models,True)
    rng=random.Random(SEED);nulls=[]
    for no in range(args.nulls):
        p=identity.copy();rng.shuffle(p);values,_=evaluate(packet,p,h,models);nulls.append({k:v[0] for k,v in values.items()})
        if (no+1)%50==0:print('A13 nulls',no+1,flush=True)
    pvalue,combined,scales,zseries=combined_test(actual,nulls)
    modes={}
    for mode,(v,winner) in actual.items():
        raw=[x[mode] for x in nulls]
        modes[mode]={'actual_maximum':v,'raw_max_null_p':(1+sum(x>=v-1e-12 for x in raw))/(args.nulls+1),
                     'null_mean':sum(raw)/len(raw),'null_maximum':max(raw),'actual_standardized':zseries[mode][0],
                     'symmetric_scale':scales[mode],'winner':winner}
    result={'id':'A13','tier':1,'date':'2026-10-10','status':'SIGNAL' if pvalue<=.01 else 'NOTHING',
            'combined_menu_maximum':combined[0],'combined_max_null_p':pvalue,'null_replicates':args.nulls,
            'combined_null_mean':sum(combined[1:])/args.nulls,'combined_null_maximum':max(combined[1:]),
            'navigation_settings':len(menu()),'selection_rules':2,'corpus_candidates':2,
            'retained_physical_cells':sum(len(a) for a in frames(packet,identity,h,'canonical_message','forward')),
            'modes':modes,'elapsed_seconds':time.time()-started,'limits':protocol(args.nulls)['limits']}
    out=ROOT/args.out;gen=out/'generated'
    write_json(gen/'null_maxima.json',{'raw_modes':nulls,'combined':combined[1:]})
    write_json(gen/'setting_scores.json',settings)
    manifest=[]
    for p in [gen/'null_maxima.json',gen/'setting_scores.json']:
        b=p.read_bytes();manifest.append({'path':str(p.relative_to(out)).replace('\\','/'),'bytes':len(b),'sha256':sha(b)})
    prior=[ROOT/'data/research-map.json',RESEARCH_ROOT/'notes/IDEAS.md',hp]
    inputs={'messages':{'path':'data/derived/messages.json','sha256':sha(mp.read_bytes()),'names':list(packet['messages']),
                        'all_nine_previously_exposed':True,'excluded_prefix_canonical_labels_per_message':PREFIX},
            'corpora':{k:{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p.read_bytes()),'model':models[k][2]} for k,p in paths.items()},
            'prior_and_geometry_helper':[{'path':str(p),'sha256':sha(p.read_bytes())} for p in prior],
            'script_sha256':sha(Path(__file__).read_bytes()),'protocol':protocol(args.nulls),'generated_manifest':manifest}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':main()
