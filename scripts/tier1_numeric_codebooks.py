"""Tier 1 A11: direct literal numeric properties of October authored lists.

Only declaration indices 0/1 and unscaled whole-byte values are used. No Lua,
game, runtime inheritance/defaults, alphabet shifts, windows or sorting.
"""
from __future__ import annotations
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
RESEARCH_ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WAK=RESEARCH_ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_SHA='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
MEMBERS={'spells':'data/scripts/gun/gun_actions.lua','perks':'data/scripts/perks/perk_list.lua',
         'materials':'data/materials.xml','biomes':'data/biome/_biomes_all.xml'}
FIELDS={'spells':['price','mana','max_uses'],
        'perks':['stackable_maximum','stackable_maximum_cap','stackable_maximum_extra'],
        'materials':['density','temperature_of_fire','hp','gfx_glow','fire_hp','autoignition_temperature','durability'],
        'biomes':['height_index']}
SEED=202610101011
PREFIX=16
INVALID_LOG=math.log(1e-6)
ALPHABET='abcdefghijklmnopqrstuvwxyz '


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')


def whole_integer(s):
    try:
        v=Decimal(s)
        if v!=int(v):return None
        return int(v)
    except (TypeError,InvalidOperation,ValueError):return None


def helper():
    # Explicitly authorized S04 helper definitions only; module main is not run.
    sys.dont_write_bytecode=True
    p=RESEARCH_ROOT/'scripts/tier1_game_codebooks.py'
    spec=importlib.util.spec_from_file_location('s04_numeric_helper',p)
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    return h,p


def lua_numeric_records(s,h,table,namekey):
    clean=h.lua_uncomment(s)
    starts=list(re.finditer(r'^\s*id\s*=\s*"([^"]+)"',clean,re.M))
    expected=h.lua_records(s,table,namekey)
    if [m[1] for m in starts]!=[r['id'] for r in expected]:
        raise ValueError('literal record split differs from validated declaration order')
    out=[]
    for i,m in enumerate(starts):
        chunk=clean[m.end():starts[i+1].start() if i+1<len(starts) else len(clean)]
        # Never turn numeric instructions inside a function into table properties.
        chunk=re.split(r'^\s*(?:action|func\w*)\s*=\s*function',chunk,maxsplit=1,flags=re.M)[0]
        pairs=re.findall(r'^\s*(\w+)\s*=\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*,',chunk,re.M)
        out.append({'id':m[1],'literal_fields':dict(pairs)})
    return out


def property_arrays(texts,h):
    records={'spells':lua_numeric_records(texts['spells'],h,'actions','name'),
             'perks':lua_numeric_records(texts['perks'],h,'perk_list','ui_name'),
             'materials':[{'id':r['name'],'literal_fields':r} for r in h.xml_tags(texts['materials'],'CellData(?:Child)?') if 'name' in r],
             'biomes':[{'id':r['biome_filename'],'literal_fields':r} for r in h.xml_tags(texts['biomes'],'Biome') if 'biome_filename' in r]}
    arrays=[]
    for source,rs in records.items():
        for field in FIELDS[source]:
            values=[whole_integer(r['literal_fields'].get(field)) for r in rs]
            arrays.append({'source':source,'field':field,'declarations':len(rs),
                           'values':values,'record_ids':[r['id'] for r in rs]})
    return arrays


def summarize(values):
    ints=[v for v in values if v is not None]
    letters={chr(v).lower() for v in ints if 65<=v<=90 or 97<=v<=122}
    printable=sum(32<=v<=126 for v in ints)
    # Exploratory source-only adequacy heuristic, not a mathematical exclusion.
    plausible=printable>=math.ceil(.75*83) and len(letters)>=8
    return {'whole_integer_entries':len(ints),'byte_entries':sum(0<=v<=255 for v in ints),
            'printable_ascii_entries':printable,'printable_ascii_fraction':printable/83,
            'distinct_integer_values':len(set(ints)),'distinct_casefolded_letters':len(letters),
            'letter_alphabet':''.join(sorted(letters)),'plausible_character_alphabet':plausible}


def candidates(arrays):
    all_maps=[];tested=[]
    for a in arrays:
        for origin in [0,1]:
            values=[a['values'][v-origin] if 0<=v-origin<len(a['values']) else None for v in range(83)]
            m={'source':a['source'],'field':a['field'],'index_origin':origin,'values':values,
               'source_summary':summarize(values)}
            all_maps.append(m)
            if m['source_summary']['distinct_integer_values']>=2:tested.append(m)
    return all_maps,tested


def normalized_language(s):
    s=unicodedata.normalize('NFKD',s.lower());out=[]
    for c in s:
        if 'a'<=c<='z':out.append(c)
        elif c.isspace() and out and out[-1]!=' ':out.append(' ')
    return ''.join(out).strip()


def language_model(s):
    s=normalized_language(s);u=Counter(s);b=Counter(zip(s,s[1:]));o=Counter(s[:-1])
    q=len(ALPHABET);alpha=.5
    unigrams={c:math.log((u[c]+alpha)/(len(s)+q*alpha)) for c in ALPHABET}
    transitions={(a,c):math.log((b[(a,c)]+alpha)/(o[a]+q*alpha)) for a in ALPHABET for c in ALPHABET}
    return unigrams,transitions,{'characters':len(s),'normalized_sha256':sha(s.encode())}


def decoded_character(v):
    if v is None or not 0<=v<=255:return '?'
    c=chr(v).lower()
    return c if c in ALPHABET else '?'


def evaluate(maps,messages,models,permutation,keep=False):
    language=(-float('inf'),None);printability=(-float('inf'),None);scores=[]
    for m in maps:
        values=[m['values'][v] for v in permutation]
        chars=[decoded_character(v) for v in values]
        count=sum(map(len,messages));printed=sum(v is not None and 32<=v<=126 for a in messages for x in a for v in [values[x]])
        detail={k:m[k] for k in ['source','field','index_origin']} | {'printable_labels':printed,'labels':count,'printable_fraction':printed/count}
        if detail['printable_fraction']>printability[0]:printability=(detail['printable_fraction'],detail)
        for lang,(u,b,meta) in models.items():
            total=0.
            for a in messages:
                previous=None
                for x in a:
                    c=chars[x]
                    if c=='?':total+=INVALID_LOG;previous=None
                    else:total+=u[c] if previous is None else b[(previous,c)];previous=c
            score=total/count
            item=detail | {'corpus':lang,'language_score':score,'source_summary':m['source_summary']}
            if score>language[0]:language=(score,item)
            if keep:scores.append(item)
    return language,printability,scores


def protocol(nulls):
    return {'id':'A11','tier':1,'hypothesis':'Literal numeric properties of October authored lists directly supply character bytes.',
            'members':MEMBERS,'named_literal_fields':FIELDS,'index_origins':[0,1],
            'index_rule':'Origin0 uses record index v; origin1 uses v-1 and leaves label0 undefined. No modulo, wrapping, source sorting or offset windows.',
            'numeric_rule':'Exact scalar literal whole integers only. No rounding/scaling, alphabet shifts, low-byte extraction, inherited properties/defaults or Lua execution.',
            'byte_rule':'Literal whole numbers0..255 are byte candidates; printable ASCII32..126 is diagnostic. Language interprets only ASCII letters(case folded) and literal space32; all other values/undefined entries receive log(1e-6) and reset context.',
            'constant_rule':'Exclude arrays with fewer than2 distinct defined integer values from diagnostic maxima; constant output is not evidence.',
            'source_adequacy_heuristic':'A plausible direct character alphabet needs at leastceil(.75*83)=63 printable declaration slots and8 distinct case-folded letters. This source-only heuristic is not a proof about other encodings.',
            'score':'Whole-menu maximum mean smoothed unigram/conditional-bigram character log-likelihood across nonconstant arrays and English/Finnish Kalevala models. Separate whole-menu printable fraction diagnostic.',
            'source_model':'NFKD case fold; retain a-z and collapse source whitespace to one space; add0.5 smoothing; no language model tuning.',
            'message_scope':'All nine previously exposed canonical label sequences,first16 labels per message removed.',
            'null':'One common uniform permutation0..82 shared across all messages and every property lookup; source field contents,scorer and full menu reapplied. Canonical equality/lengths/no-adjacent-repeat pattern preserved.',
            'null_replicates':nulls,'seed':SEED,'p_rule':'(1+null maximum >= actual)/(1+nulls)',
            'decision':'No plausible source alphabet => overallUNCLEAR, even though diagnostic menu has measured scores. With a plausible winner, primary full-menu p<=.01 gives Tier1 SIGNAL; otherwise tested menu NOTHING.',
            'prior_scope':'S04 tested1936 initial-character maps with windows/modulo and2corpora. Here only named numeric fields at declaration origins0/1,unscaled bytes; no S04 initial menu repeat.',
            'dependency':'Python3.12 standard library plus exact existing root S04 static helper definitions',
            'regenerate':'python scripts/tier1_numeric_codebooks.py --nulls '+str(nulls)}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--out',type=Path,default=Path('results/tier1_numeric_codebooks_20261010'));args=ap.parse_args()
    if args.nulls<199:raise ValueError('at least199 matched nulls')
    started=time.time();h,hp=helper();archive=WAK.read_bytes()
    if sha(archive)!=WAK_SHA:raise ValueError('wrong October archive')
    idx=h.wak_index(archive);texts={};assets={}
    for k,name in MEMBERS.items():
        offset,size=idx[name];b=archive[offset:offset+size];texts[k]=b.decode('utf8').replace('\r','')
        assets[name]={'bytes':size,'sha256':sha(b)}
    arrays=property_arrays(texts,h);all_maps,maps=candidates(arrays)
    if not maps:raise ValueError('no nonconstant numeric fields')
    mp=ROOT/'data/derived/messages.json';packet=json.loads(mp.read_text('utf8'))
    messages=[m['values'][PREFIX:] for m in packet['messages'].values()]
    paths={'english':ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
           'finnish':ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    models={k:language_model(p.read_text('utf8')) for k,p in paths.items()}
    identity=list(range(83));actual,printed,settings=evaluate(maps,messages,models,identity,True)
    rng=random.Random(SEED);lnulls=[];pnulls=[]
    for _ in range(args.nulls):
        p=identity.copy();rng.shuffle(p);l,pr,_=evaluate(maps,messages,models,p);lnulls.append(l[0]);pnulls.append(pr[0])
    lp=(1+sum(v>=actual[0] for v in lnulls))/(args.nulls+1)
    pp=(1+sum(v>=printed[0] for v in pnulls))/(args.nulls+1)
    plausible=[m for m in maps if m['source_summary']['plausible_character_alphabet']]
    winner_plausible=actual[1]['source_summary']['plausible_character_alphabet']
    status='UNCLEAR' if not plausible or not winner_plausible else ('SIGNAL' if lp<=.01 else 'NOTHING')
    result={'id':'A11','tier':1,'date':'2026-10-10','status':status,
            'primary_diagnostic_maximum':actual[0],'primary_diagnostic_max_null_p':lp,'language_winner':actual[1],
            'printable_diagnostic_maximum':printed[0],'printable_diagnostic_max_null_p':pp,'printability_winner':printed[1],
            'source_fields':sum(len(v) for v in FIELDS.values()),'source_origin_candidates':len(all_maps),
            'nonconstant_diagnostic_maps':len(maps),'plausible_character_alphabet_maps':len(plausible),
            'corpus_candidates':len(models),'null_replicates':args.nulls,'retained_labels':sum(map(len,messages)),
            'language_null_mean':sum(lnulls)/len(lnulls),'language_null_maximum':max(lnulls),
            'printability_null_mean':sum(pnulls)/len(pnulls),'printability_null_maximum':max(pnulls),
            'source_inventory':[{k:m[k] for k in ['source','field','index_origin','source_summary']} for m in all_maps],
            'elapsed_seconds':time.time()-started,
            'limits':['No adequate direct character alphabet in named literal fields; sparse/defaulted/runtime properties remain unresolved.',
                      'Printability or low-diversity character strings are diagnostic, not a decipherment.',
                      'Only explicit scalar literals,authored order and origin0/1. No inferred inheritance/defaults,scaled physical units or byte slicing.',
                      'No durations extracted from action-function arithmetic; they are instructions, not literal table fields.',
                      'All-nine known inputs; no held-out claim or exclusion of numeric/book/game ciphers.']}
    out=ROOT/args.out;gen=out/'generated'
    write_json(gen/'property_arrays.json',arrays);write_json(gen/'setting_scores.json',settings);write_json(gen/'null_maxima.json',{'language':lnulls,'printability':pnulls})
    manifest=[]
    for p in [gen/'property_arrays.json',gen/'setting_scores.json',gen/'null_maxima.json']:
        b=p.read_bytes();manifest.append({'path':str(p.relative_to(out)).replace('\\','/'),'bytes':len(b),'sha256':sha(b)})
    prior_paths=[ROOT/'data/research-map.json',RESEARCH_ROOT/'notes/IDEAS.md',
                 RESEARCH_ROOT/'results/tier1_game_codebooks_20261010/RESULT.json',
                 RESEARCH_ROOT/'results/tier1_game_codebooks_20261010/INPUTS.json',hp]
    inputs={'archive':{'path':str(WAK),'bytes':len(archive),'sha256':WAK_SHA},'source_assets':assets,
            'messages':{'path':'data/derived/messages.json','sha256':sha(mp.read_bytes()),'names':list(packet['messages']),
                        'all_nine_previously_exposed':True,'excluded_prefix_labels_per_message':PREFIX},
            'corpora':{k:{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p.read_bytes()),'model':models[k][2]} for k,p in paths.items()},
            'prior_scope_and_helper_sources':[{'path':str(p),'sha256':sha(p.read_bytes())} for p in prior_paths],
            'script_sha256':sha(Path(__file__).read_bytes()),'protocol':protocol(args.nulls),'generated_manifest':manifest}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='source_inventory'},indent=2,ensure_ascii=True))


if __name__=='__main__':main()
