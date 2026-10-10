"""Tier 1 A05: fixed direct lookups in the shipped October orb design plan.

This is a draft-source screen, not an encoder found in game code. No key tuning,
source-window solving, game execution, downloads or blind-input claims.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import re
import struct
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
RESEARCH_ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WAK=RESEARCH_ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_SHA='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
ASSET='data/scripts/biomes/orbrooms/orb_plan.txt'
ASSET_SHA='bfc5c909e541600b186baee1347c7c5b22dc9574ba17d71449e067d8a8def5a7'
ORB_ORDER=[7,3,0,1,4,10,8,9,6,5,2]
SEED=202610100805
PREFIX=16


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')


def exact_member(b,name):
    version,count,first,padding=struct.unpack_from('<4I',b)
    if version!=0 or padding!=0 or not 16<=first<=len(b) or count>1000000:
        raise ValueError('unexpected WAK header')
    cursor=16;found=None;seen=set()
    for _ in range(count):
        if cursor+12>first:raise ValueError('truncated WAK table')
        offset,size,n=struct.unpack_from('<3I',b,cursor);cursor+=12
        if cursor+n>first or offset<first or offset+size>len(b):raise ValueError('invalid WAK bounds')
        q=b[cursor:cursor+n].decode('utf8');cursor+=n
        if not q.startswith('data/') or '..' in q.split('/') or q in seen:
            raise ValueError('invalid WAK name')
        seen.add(q)
        if q==name:found=b[offset:offset+size]
    if cursor!=first or found is None:raise ValueError('invalid index or missing exact member')
    return found,count


def letters(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if 'a'<=c<='z')


def words(s):
    s=unicodedata.normalize('NFKD',s.lower())
    return re.findall(r"[a-z]+(?:'[a-z]+)*",s)


def extract_blocks(s):
    s=s.replace('\r','')
    matches=list(re.finditer(r'^Orb(?:room)?\s+0?(\d+)\s*\(([^\n]*)\)\s*:?\s*$',s,re.M))
    if [int(m[1]) for m in matches]!=ORB_ORDER:raise ValueError('orb block order changed')
    variants={'primary':[],'explicit_alternative_orb7':[]}
    notes=[]
    for i,m in enumerate(matches):
        chunk=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)]
        chunk=re.split(r'^\s*-{3,}\s*$',chunk,maxsplit=1,flags=re.M)[0]
        pieces=[chunk,chunk]
        if int(m[1])==7:
            p=re.split(r'^\s*\*\)\s*vaihtoehto[^\n]*',chunk,maxsplit=1,flags=re.M)
            if len(p)!=2:raise ValueError('missing explicit orb7 alternative')
            pieces=[p[0],p[1]]
        for (variant,out),part in zip(variants.items(),pieces):
            keep=[];ignored=[]
            for line in part.splitlines():
                line=line.strip()
                if not line:continue
                if (re.match(r'^(?:[/\[\*]|\d+\)\s*$|Teksti\?|\d+\s*,\s*\d+)',line)
                    or re.fullmatch(r'-{3,}',line)):
                    ignored.append(line)
                else:keep.append(line)
            text=' '.join(keep)
            if not text:raise ValueError('empty orb quote')
            out.append({'orb_id':int(m[1]),'location_draft':m[2],'text':text,
                        'letter_count':len(letters(text)),'word_count':len(words(text)),
                        'ignored_metadata_lines':ignored,'source_status':'draft planning quotation; not verified final localized text'})
    return variants


def candidates(variants):
    out=[]
    for variant,original in variants.items():
        for order in ['file','orb_id']:
            blocks=original if order=='file' else sorted(original,key=lambda x:x['orb_id'])
            for unit in ['character','word_initial']:
                units=[list(letters(b['text'])) if unit=='character' else [w[0] for w in words(b['text'])]
                       for b in blocks]
                concatenated=[c for a in units for c in a]
                for scheme in ['concatenated','block_cycle_11','block_major_8']:
                    for offset in [0,1]:
                        c=[]
                        for v in range(83):
                            if scheme=='concatenated':value=concatenated[v+offset]
                            elif scheme=='block_cycle_11':value=units[v%11][v//11+offset]
                            else:value=units[v//8][v%8+offset]
                            c.append(ord(value)-97)
                        out.append({'variant':variant,'orb_order':order,'unit':unit,'scheme':scheme,
                                    'unit_offset':offset,'chars':c})
    if len(out)!=48:raise ValueError('unexpected bounded menu')
    return out


def corpus_model(s):
    a=[ord(c)-97 for c in letters(s)];u=Counter(a);p=Counter(zip(a,a[1:]));o=Counter(a[:-1])
    unigrams=[(u[i]+.5)/(len(a)+13) for i in range(26)]
    weights=[math.log((p[(i,j)]+.5)/(o[i]+13)/unigrams[j]) for i in range(26) for j in range(26)]
    return weights,{'letters':len(a),'normalized_sha256':sha(bytes(a))}


def protocol(nulls):
    return {'id':'A05','tier':1,'source':'Exact October shipped orb_plan.txt; draft source only',
            'source_rule_status':'UNCLEAR: plan defines orb labels/order and draft quotations, but no cipher or indexing instruction.',
            'candidate_rule':'Canonical labels 0..82 index fixed characters or first letters of indexed words in the11 labeled quotation blocks. No learned substitution key.',
            'file_orb_order':ORB_ORDER,'source_variants':['primary quotation in each labeled block','explicit marked alternative for orb7'],
            'orders':['file order','increasing explicit orb ID'],
            'units':['ASCII-folded letters only','initial of apostrophe-preserving ASCII word token'],
            'lookup_schemes':{'concatenated':'Concatenate11 block unit arrays; unit index v+offset.',
                              'block_cycle_11':'Block ordinal v mod11; unit index floor(v/11)+offset.',
                              'block_major_8':'Block ordinal floor(v/8); unit index v mod8+offset. Width8=ceil(83/11).'},
            'unit_offsets':[0,1],'lookup_maps':48,'corpus_candidates':2,
            'extraction':'Only11 labeled blocks, each ending at first --- separator. Ignore metadata lines starting /,[,*; standalone n); Teksti? draft note; numeric coordinate pair. Unassigned prelude/appendix are omitted. Orb7 explicit alternative is separate. Original spelling retained.',
            'final_localization_status':'Unavailable in pinned WAK; extracted quotation text must not be called final localized text.',
            'message_scope':'All nine known canonical physical-trigram sequences, with first16 labels removed from every message to suppress known common headers.',
            'score':'Maximum mean corpus bigram log-lift across48 fixed lookup maps and English/Finnish Kalevala models; add0.5 unigram/conditional bigram smoothing; no word-validity score or arbitrary windows.',
            'null':'Common uniform permutation of0..82 shared across all nine messages and every lookup. Recompute whole-menu maximum with identical source/corpus/scorer. Canonical equality,lengths,no-adjacent-repeat structure preserved.',
            'nulls':nulls,'seed':SEED,'p_rule':'(1+null maximum >= actual)/(1+nulls)',
            'decision':'SIGNAL for tested direct menu if whole-menu p<=.01; otherwise tested-menu NOTHING. Overall book-cipher applicability remains UNCLEAR because source contains no encoder instruction.',
            'prior_scope':'Newton: three separate normalized manuscript subtexts tested as full plaintext windows under stationary repeated-label equality,192cases/262768comparisons. Kalevala:128cases/76695872full-windowcomparisons. This screen treats shipped draft text as fixed direct lookup codebook, and does not rerun those matchers.',
            'dependency':'Python3.12 standard library only',
            'regenerate':'python scripts/tier1_orb_plan.py --nulls '+str(nulls)}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--out',type=Path,default=Path('results/tier1_orb_plan_20261010'))
    args=ap.parse_args()
    if args.nulls<199:raise ValueError('at least199 nulls required')
    started=time.time();archive=WAK.read_bytes()
    if sha(archive)!=WAK_SHA:raise ValueError('wrong archive')
    source,entry_count=exact_member(archive,ASSET)
    if sha(source)!=ASSET_SHA:raise ValueError('orb plan changed')
    variants=extract_blocks(source.decode('utf-8-sig'));maps=candidates(variants)
    mp=ROOT/'data/derived/messages.json';packet=json.loads(mp.read_text('utf8'))
    messages=[m['values'][PREFIX:] for m in packet['messages'].values()]
    if any(not a for a in messages):raise ValueError('empty retained message')
    pairs=Counter(t for a in messages for t in zip(a,a[1:]));edges=[(x,y,n) for (x,y),n in pairs.items()]
    total=sum(pairs.values())
    paths={'english':ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
           'finnish':ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    models={k:corpus_model(p.read_text('utf8')) for k,p in paths.items()}
    def evaluate(permutation,keep=False):
        best=(-float('inf'),None);saved=[]
        for m in maps:
            c=[m['chars'][v] for v in permutation]
            for lang,(w,meta) in models.items():
                s=sum(n*w[c[x]*26+c[y]] for x,y,n in edges)/total
                item={k:v for k,v in m.items() if k!='chars'} | {'corpus':lang,'score':s}
                if s>best[0]:best=(s,item)
                if keep:saved.append(item)
        return best,saved
    identity=list(range(83));actual,settings=evaluate(identity,True)
    rng=random.Random(SEED);nulls=[]
    for no in range(args.nulls):
        p=identity.copy();rng.shuffle(p);nulls.append(evaluate(p)[0][0])
    pvalue=(1+sum(v>=actual[0] for v in nulls))/(args.nulls+1)
    tested_status='SIGNAL' if pvalue<=.01 else 'NOTHING'
    winner=actual[1]
    winner_map=next(m for m in maps if all(m[k]==winner[k] for k in ['variant','orb_order','unit','scheme','unit_offset']))
    preview=[''.join(chr(winner_map['chars'][v]+97) for v in a[:64]) for a in messages[:2]]
    result={'id':'A05','tier':1,'date':'2026-10-10','status':'SIGNAL' if tested_status=='SIGNAL' else 'UNCLEAR',
            'tested_menu_status':tested_status,'source_rule_status':protocol(args.nulls)['source_rule_status'],
            'actual_maximum':actual[0],'max_null_p':pvalue,'null_replicates':args.nulls,
            'null_mean':sum(nulls)/len(nulls),'null_maximum':max(nulls),'winner':winner,'initials_preview':preview,
            'lookup_maps':len(maps),'corpus_candidates':len(models),'retained_labels':sum(map(len,messages)),
            'message_pair_occurrences':total,'orb_order':ORB_ORDER,
            'block_sizes':{k:[{'orb_id':b['orb_id'],'letters':b['letter_count'],'words':b['word_count']} for b in bs] for k,bs in variants.items()},
            'elapsed_seconds':time.time()-started,
            'limits':['Draft plan offers no explicit codebook instruction; direct mappings are exploratory hypotheses.',
                      'Final localized game text is not available in pinned archive and has not been reconstructed.',
                      'Source ordinals and an83-label support motivate the finite layout menu retrospectively; no prior for a cipher is established.',
                      'English/Finnish corpora only score outputs; no arbitrary corpus-window searches or key optimization.',
                      'No family or book-cipher exclusion, solved plaintext, blinded or held-out claim.']}
    out=ROOT/args.out;gen=out/'generated'
    write_json(gen/'source_blocks.json',variants);write_json(gen/'setting_scores.json',settings);write_json(gen/'null_maxima.json',nulls)
    manifest=[]
    for p in [gen/'source_blocks.json',gen/'setting_scores.json',gen/'null_maxima.json']:
        b=p.read_bytes();manifest.append({'path':str(p.relative_to(out)).replace('\\','/'),'bytes':len(b),'sha256':sha(b)})
    prior_paths=[ROOT/'data/research-map.json',RESEARCH_ROOT/'notes/IDEAS.md',
                 RESEARCH_ROOT/'notes/HOMOPHONIC_NEWTON_SCREEN.md',RESEARCH_ROOT/'notes/HOMOPHONIC_KALEVALA_SCREEN.md']
    inputs={'archive':{'path':str(WAK),'bytes':len(archive),'sha256':WAK_SHA,'entry_count':entry_count},
            'asset':{'member':ASSET,'bytes':len(source),'sha256':ASSET_SHA},
            'messages':{'path':'data/derived/messages.json','sha256':sha(mp.read_bytes()),'names':list(packet['messages']),
                        'all_nine_previously_exposed':True,'excluded_prefix_labels_per_message':PREFIX},
            'corpora':{k:{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p.read_bytes()),'model':models[k][1]} for k,p in paths.items()},
            'prior_scope_sources':[{'path':str(p),'sha256':sha(p.read_bytes())} for p in prior_paths],
            'script_sha256':sha(Path(__file__).read_bytes()),'protocol':protocol(args.nulls),'generated_manifest':manifest}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':main()
