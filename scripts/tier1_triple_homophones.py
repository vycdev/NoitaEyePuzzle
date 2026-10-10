"""A51 Tier 1: literal 83=3*27+2 unmixed numeric homophone books.

Eight fixed books, two body directions, two unchanged S07 corpus models.
UNKNOWN extras retain their slots and floor every touching bigram. No key fit,
extra deletion, rotations, corpus-window recovery or general family exclusion.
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

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED=2026101051
UNKNOWN=None
ALPHABETS=[' ABCDEFGHIJKLMNOPQRSTUVWXYZ','ABCDEFGHIJKLMNOPQRSTUVWXYZ ']
MENU={'extra_placements':['high: payload0..80, extras81/82','low: extras0/1, payload2..82'],
      'rank':'r=label for high extras; r=label-2 for low extras',
      'groups':['r%27, three complete alphabet copies','r//3, three adjacent homophones'],
      'alphabets':ALPHABETS,'directions':['forward','reverse entire retained body'],
      'corpora':['English Kalevala PG5186','Finnish Kalevala PG7000'],
      'header_trim_canonical_labels':16,'books':8,'score_cases':32,
      'unknown':'One retained UNKNOWN slot per extra label. All original adjacent pairs remain; any pair touching UNKNOWN receives the unchanged S07 corpus floor. No bridging/deletion or punctuation expansion.',
      'primary':'Unchanged S07 mean smoothed unconditional corpus bigram log probability; whole-menu maximum.',
      'decision':'SIGNAL iff add-one whole-menu common-label p<=.01; valid letters and spaces by construction are not evidence.',
      'not_fitted':'No numeric phase/rotation, key/alphabet order, group/pool sizes, source windows or unigram allocation is fitted.'}


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def helper():
    sys.dont_write_bytecode=True
    p=ROOT/'scripts/tier1_themes.py';sp=importlib.util.spec_from_file_location('unchanged_s07',p)
    h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h);return h


def books():
    out=[]
    for extra in ('high','low'):
        for group in ('residue','block'):
            for alphabet in ALPHABETS:
                book=[]
                for label in range(83):
                    rank=label if extra=='high' else label-2
                    c=UNKNOWN if not 0<=rank<81 else alphabet[rank%27 if group=='residue' else rank//3]
                    book.append(c)
                out.append({'extras':extra,'group':group,'alphabet':alphabet,'book':book})
    return out


def score(book, permutation, weighted, denominator, model):
    scores,floor=model; transformed=[book[v] for v in permutation]
    return sum(n*scores.get((transformed[a],transformed[b]),floor) for a,b,n in weighted)/denominator


def corpus_unigrams(path):
    # Diagnostics only: exact S07 character normalization; no changed training.
    allowed=' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
    s=unicodedata.normalize('NFC',path.read_text('utf8')).upper()
    s=''.join(c if c in allowed else ' ' for c in s);s=' '.join(s.split())
    return Counter(s)


def diagnostics(book,messages,weighted,corpus_counts):
    counts=Counter(book[v] for m in messages for v in m); unknown=counts.pop(UNKNOWN,0)
    allowed=set(ALPHABETS[0]); corpus_n=sum(v for c,v in corpus_counts.items() if c in allowed)
    valid_n=sum(counts.values())
    kl=sum((n/valid_n)*math.log((n/valid_n)/((corpus_counts[c]+.5)/(corpus_n+13.5))) for c,n in counts.items()) if valid_n else None
    return {'valid_character_occurrences':valid_n,'unknown_extra_occurrences':unknown,'character_counts':dict(sorted(counts.items())),
            'source_conditioned_27char_KL_nats':kl,
            'floor_penalized_edge_occurrences':sum(n for a,b,n in weighted if book[a] is None or book[b] is None),
            'unigram_fit':'Fixed equal three-code pools impose no natural-language frequency allocation; no unigram-fit test or reweighting enters selection. Counts/KL are descriptive only and not null-calibrated.'}


def selftest(h, bs):
    assert len(bs)==8 and len({tuple(b['book']) for b in bs})==8
    for b in bs:
        c=Counter(b['book']); assert c[None]==2 and all(c[x]==3 for x in ALPHABETS[0])
        if b['extras']=='high':assert b['book'][81:]==[None,None]
        else:assert b['book'][:2]==[None,None]
    a=bs[0];assert a['book'][0]==a['book'][27]==a['book'][54]==' '
    b=next(x for x in bs if x['extras']=='low' and x['group']=='block' and x['alphabet']==ALPHABETS[0])
    assert b['book'][2:5]==[' ']*3 and b['book'][80:83]==['Z']*3
    fake=({'A','B'},)
    w={(x,y):-1.0 for x in ' AB' for y in ' AB'}; toy=[None]*83;toy[2]='A';toy[3]='B'
    value=score(toy,list(range(83)),[(2,0,1),(0,3,1)],2,(w,-20.0))
    assert value==-20.0 # A UNKNOWN B has two retained floor edges, no A-B bridge.
    old={tuple(x['book']) for x in h.candidates()}
    assert not any(tuple(b['book']) in old for b in bs)
    return {'eight_distinct_books_exact_three_homophones_and_two_extras':True,
            'literal_low_high_origin_and_group_boundaries':True,'unknown_slots_not_deleted_or_bridged':True,
            'no_exact_book_duplicate_in_S07':True}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--nulls',type=int,default=199);args=ap.parse_args()
    if not args.run:print(json.dumps(MENU,ensure_ascii=True,indent=2));return
    if args.nulls<199:raise ValueError('at least199 controls required')
    started=time.perf_counter();local=Path(__file__).resolve().parents[1];out=local/'results/tier1_triple_homophones_20261010';gen=out/'generated'
    prior=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/HOMOPHONIC_KALEVALA_SCREEN.md',ROOT/'scripts/tier1_themes.py']
    prior_receipts=[{'path':str(p),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in prior]
    h=helper();bs=books();checks=selftest(h,bs);write_json(gen/'declared_books.json',{'menu':MENU,'books':bs})
    mp=local/'data/derived/messages.json';packet=json.loads(mp.read_text('utf8'));names=list(packet['messages'])
    originals=[packet['messages'][n]['values'] for n in names];messages=[m[16:] for m in originals]
    if len(messages)!=9 or any(len(m)<2 for m in messages) or set(v for m in originals for v in m)!=set(range(83)):raise ValueError('unexpected Eye packet')
    edges=Counter((a,b) for m in messages for a,b in zip(m,m[1:]));denominator=sum(edges.values());weighted=[(a,b,n) for (a,b),n in edges.items()]
    reverse=[(b,a,n) for a,b,n in weighted]
    paths={'english':local/'data/reference_texts/kalevala_english_pg5186.txt','finnish':local/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    models={k:h.model(p) for k,p in paths.items()}
    source_counts={k:corpus_unigrams(p) for k,p in paths.items()}
    case_menu=[(j,d,lang) for j in range(len(bs)) for d in ('forward','reverse') for lang in models]
    assert len(case_menu)==32
    def all_scores(permutation):
        return [score(bs[j]['book'],permutation,weighted if d=='forward' else reverse,denominator,models[lang]) for j,d,lang in case_menu]
    observed=all_scores(list(range(83)));winner=max(range(32),key=observed.__getitem__);actual=observed[winner]
    rng=random.Random(SEED);null=[]
    for trial in range(args.nulls):
        permutation=list(range(83));rng.shuffle(permutation);null.append(max(all_scores(permutation)))
    exceed=sum(x>=actual for x in null);p=(1+exceed)/(1+len(null));status='SIGNAL' if p<=.01 else 'NOTHING'
    setting_scores=[];outputs=[]
    for i,(j,d,lang) in enumerate(case_menu):
        b=bs[j];setting_scores.append({'book':j,'extras':b['extras'],'group':b['group'],'alphabet':b['alphabet'],'direction':d,'corpus':lang,'score':observed[i]})
    for j,b in enumerate(bs):
        for d in ('forward','reverse'):
            streams=messages if d=='forward' else [list(reversed(m)) for m in messages]
            texts=[''.join(b['book'][v] if b['book'][v] is not None else '�' for v in m) for m in streams]
            assert all(len(t)==len(m) for t,m in zip(texts,messages))
            outputs.append({'book':j,'direction':d,'unknown_display':'� represents one retained UNKNOWN slot','messages':dict(zip(names,texts))})
    write_json(gen/'case_scores.json',setting_scores);write_json(gen/'null_maxima.json',null);write_json(gen/'decoded_messages.json',outputs)
    j,d,lang=case_menu[winner];chosen=bs[j];diag=diagnostics(chosen['book'],messages,weighted,source_counts[lang])
    wintext=next(x['messages'] for x in outputs if x['book']==j and x['direction']==d)
    assert diag['valid_character_occurrences']+diag['unknown_extra_occurrences']==sum(map(len,messages))
    generated=[gen/'declared_books.json',gen/'case_scores.json',gen/'null_maxima.json',gen/'decoded_messages.json']
    manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in generated]
    inputs={'screen':'A51','date':'2026-10-10','tier':1,'owned_paths':['scripts/tier1_triple_homophones.py','results/tier1_triple_homophones_20261010/**'],
            'fixed_menu':MENU,'exact_prior_scope_receipts':prior_receipts,
            'messages':{'path':str(mp),'sha256':sha(mp.read_bytes()),'names':names,'canonical_labels':sum(map(len,originals)),'header_trim_per_message':16,'retained_labels':sum(map(len,messages)),'all_nine_known':True},
            'corpora':{k:{'path':str(p),'sha256':sha(p.read_bytes()),'floor':models[k][1]} for k,p in paths.items()},
            'scorer':'Exact guarded root tier1_themes.py model(path) imported; main never called. S07 mean joint-bigram log probability unchanged. No fitted unigram model or allocation.',
            'score_cases':32,'null_rule':'Each replicate uniformly permutes0..82 once for all nine body streams/all8 books/both directions/both fixed corpus models. Header16trim, equality, shared prefixes, lengths/no-adjacent-repeats preserved. The same full32-case maximum is recomputed.',
            'seed':SEED,'nulls':len(null),'decision':'SIGNAL if and only if whole-menu add-one p<=.01; constructed printability/letters are not independent evidence.',
            'duplicate_check':'Historical note/map cover arbitrary stationary character maps and complete corpus windows, with unknown-key heuristic searches inconclusive/stopped. A51 tests8 fixed literal numeric maps only; no exact S07 book duplicates; no old solver/source search reopened.',
            'script_sha256':sha(Path(__file__).read_bytes()),'generated_manifest':manifest,'dependency':'Python3.12 standard library only; exact root S07 guarded model definition.',
            'regenerate':'python scripts/tier1_triple_homophones.py --run --nulls 199'}
    result={'screen':'A51','date':'2026-10-10','tier':1,'status':status,'book_count':8,'directions':2,'corpus_models':2,'score_cases':32,
            'primary':'Whole-menu maximum mean unchanged S07 corpus joint-bigram log probability','actual_max':actual,'p_add_one':p,'exceedances':exceed,
            'null_replicates':len(null),'null_mean':sum(null)/len(null),'null_maximum':max(null),'seed':SEED,
            'retained_labels':sum(map(len,messages)),'edge_occurrences':denominator,'distinct_forward_edges':len(edges),
            'winner':{'book':j,'extras':chosen['extras'],'group':chosen['group'],'alphabet':chosen['alphabet'],'direction':d,'corpus':lang},
            'winner_diagnostics':diag,'winner_previews':{n:t[:90] for n,t in wintext.items()},'local_checks':checks,
            'elapsed_seconds':time.perf_counter()-started,
            'limits':['A finite eight-book literal arithmetic assignment, not general homophonic substitution or natural-language exclusion.',
                      'Equal three-code pools are fixed; natural plaintext unigram frequency allocation is unexplained and is neither fit nor validated. Diagnostic KL/counts are not separate calibrated evidence.',
                      'Unchanged S07 joint-bigram heuristic mixes unigram frequency and adjacency; named corpora and fixed27-character alphabet are exploratory.',
                      'UNKNOWN extras remain one slot and floor every touching pair; no deletions, punctuation guesses, rotations, keys or source windows.',
                      'All nine messages already known; header16trim is a fixed suppression, not held-out/blind evidence.',
                      'Historical exact named-corpus exclusions and stopped unknown-key searches retain their scopes; no recovery, freeze, reviewer, helper or map/ledger edit.']}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({k:result[k] for k in ('status','actual_max','p_add_one','exceedances','null_replicates','score_cases','retained_labels','edge_occurrences','winner','elapsed_seconds')},ensure_ascii=True))


if __name__=='__main__':main()