"""A60 fixed quaternary bytes in centre-bounded runs, not A20 whole integers.

24 arrow digit maps x2 reads x2 body16 framings x4 run phases x2 unchanged
S07 models. Full-menu ordinary and centre-mask-preserving common-label nulls.
All unmatched cells retain UNKNOWN groups; no offsets, key fit or text repair.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import importlib.util
from itertools import permutations, product
import json
from pathlib import Path
import random
import sys
import time

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
UNKNOWN=256
SEEDS={'common_labels':202610106001,'centre_mask_labels':202610106002}
MENU={'digit_maps':'All24 bijections arrow1..4 to base4 digit0..3.','directions':['forward','reverse each complete frame before centre splitting'],
      'framings':['canonical_digits','physical_rows'],'trim_canonical_header_labels':16,'phases':[0,1,2,3],
      'chunk':'After the fixed phase prefix, each successive four arrows is one big-endian literal base4 byte0..255. No numeric origins/offsets or little-endian menu.',
      'closed_rule':'Only runs strictly between consecutive centres in one frame are decoded. Each phase prefix and remaining tail is one UNKNOWN group; nonempty open frame prefix/tail is partitioned into ceil(length/4) UNKNOWN groups. Every unmatched arrow cell is accounted.',
      'centre_empty_rule':'Centres emit no byte/space. Empty closed runs emit nothing and remain counted. An entire frame with no emitted group earns one corpus-floor unit.',
      'context':'Join all decoded/UNKNOWN groups across centres within one frame; reset at each canonical message or physical row/gap fragment. Do not bridge UNKNOWN groups. Singleton frames earn one corpus-floor unit.',
      'language':'Exact unchanged S07 model/floor; each ordinary adjacent group pair is scored after chr(byte).upper(), with all out-of-model/UNKNOWN pairs floored. A multi-character uppercase result remains one invalid byte slot.',
      'eligibility':'At least2 COMPLETE byte groups in every message (aggregated over its frames), and at least2 distinct decoded uppercase alphabetic S07 characters overall. UNKNOWN groups never satisfy complete-group eligibility.',
      'primary':'Full-menu maximum mean S07 joint-bigram/floor units; denominator includes all adjacent group pairs plus fixed empty/singleton-frame floor units.',
      'decoder_cases':384,'language_cases':768,'decision':'SIGNAL only both whole-menu199-null add-one p<=.01; report max(p_common,p_mask). No eligible actual reading => UNCLEAR.',
      'experimental_assumption':'Every centre restarts a four-arrow byte phase; no authored byte-boundary instruction or plaintext alphabet is established.'}


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load(name,path):
    sys.dont_write_bytecode=True
    s=importlib.util.spec_from_file_location(name,path);h=importlib.util.module_from_spec(s);s.loader.exec_module(h);return h


def word_index(run):
    v=0
    for c in run:v=4*v+int(c)-1
    return v


def parse_frame(s,phase):
    tokens=[];stats=Counter({k:0 for k in ('cells','centres','arrows','tokens','closed_runs','empty_closed_runs','nonempty_closed_runs','complete_groups','unknown_groups','unknown_cells','blank_frame_floor','singleton_frame_floor')});unknown_reasons=Counter();parts=s.split('0');stats['cells']=len(s);stats['centres']=s.count('0')
    def unknown(n,reason):
        if not n:return
        groups=(n+3)//4;tokens.extend([UNKNOWN]*groups);stats['unknown_groups']+=groups;stats['unknown_cells']+=n
        unknown_reasons[reason+'_groups']+=groups;unknown_reasons[reason+'_cells']+=n
    if len(parts)==1:
        unknown(len(s),'both_open')
    else:
        unknown(len(parts[0]),'left_open')
        for run in parts[1:-1]:
            stats['closed_runs']+=1
            if not run:stats['empty_closed_runs']+=1;continue
            stats['nonempty_closed_runs']+=1;n=len(run);prefix=min(n,phase);unknown(prefix,'phase_prefix')
            current=run[prefix:];full=len(current)//4
            for j in range(full):tokens.append(word_index(current[j*4:j*4+4]))
            stats['complete_groups']+=full;unknown(len(current)%4,'phase_tail')
        unknown(len(parts[-1]),'right_open')
    stats['arrows']=len(s)-stats['centres'];stats['tokens']=len(tokens)
    stats['blank_frame_floor']=int(not tokens);stats['singleton_frame_floor']=int(len(tokens)==1)
    assert stats['complete_groups']*4+stats['unknown_cells']==stats['arrows']
    assert stats['complete_groups']+stats['unknown_groups']==stats['tokens']
    return tokens,dict(stats),dict(unknown_reasons)


def build_books(models):
    words=list(product(range(4),repeat=4));books=[]
    for m in permutations(range(4)):
        vals=[]
        for word in words:
            value=0
            for x in word:value=4*value+m[x]
            vals.append(value)
        chars=[chr(v).upper() for v in vals]+[None]
        weights={lang:[scores.get((a,b),floor) for a in chars for b in chars] for lang,(scores,floor) in models.items()}
        books.append({'digit_map':m,'values':vals,'chars':chars,'weights':weights})
    return books


def frame_cases(by_name):
    cases=[]
    for framing in MENU['framings']:
        for direction in ('forward','reverse'):
            for phase in MENU['phases']:
                edges=Counter();freq=Counter();stats=Counter();reasons=Counter();per_message={};token_frames={}
                for name,frames in by_name.items():
                    body_complete=0;body_stats=Counter();body_frames=[]
                    for s in frames[framing]:
                        if direction=='reverse':s=s[::-1]
                        tokens,st,why=parse_frame(s,phase);body_frames.append(tokens);body_complete+=st.get('complete_groups',0)
                        stats.update(st);body_stats.update(st);reasons.update(why);freq.update(t for t in tokens if t!=UNKNOWN)
                        edges.update(a*257+b for a,b in zip(tokens,tokens[1:]))
                    token_frames[name]=body_frames;per_message[name]={'complete_groups':body_complete,**dict(body_stats)}
                penalty=stats['blank_frame_floor']+stats['singleton_frame_floor'];pairs=sum(edges.values());denominator=pairs+penalty
                cases.append({'framing':framing,'direction':direction,'phase':phase,'weighted_edges':list(edges.items()),'frequencies':freq,
                              'pair_units':pairs,'fixed_floor_units':penalty,'denominator':denominator,'stats':dict(stats),'unknown_reasons':dict(reasons),
                              'per_message':per_message,'token_frames':token_frames,
                              'complete_groups_eligible':all(s['complete_groups']>=2 for s in per_message.values()) and denominator>0})
    assert len(cases)==16
    return cases


def evaluate(cases,books,models,details=False):
    best=-1e100;winner=None;table=[];eligible_count=0
    for ci,c in enumerate(cases):
        for bi,b in enumerate(books):
            letters={b['chars'][word] for word in c['frequencies'] if b['chars'][word] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'}
            eligible=c['complete_groups_eligible'] and len(letters)>=2
            for lang,(_,floor) in models.items():
                value=None
                if eligible:
                    eligible_count+=1;weights=b['weights'][lang]
                    value=(c['fixed_floor_units']*floor+sum(n*weights[index] for index,n in c['weighted_edges']))/c['denominator']
                    if value>best:best=value;winner=(ci,bi,lang,len(letters))
                if details:table.append({'case':ci,'framing':c['framing'],'direction':c['direction'],'phase':c['phase'],
                                         'digit_map':list(b['digit_map']),'corpus':lang,'eligible':eligible,'distinct_letters':len(letters),'score':value})
    return best,winner,eligible_count,table


def input_frames(messages,permutation,stream):
    return {name:stream({name:m},permutation) for name,m in messages.items()}


def zero_patterns(by_name):
    return {name:{f:[''.join('0' if c=='0' else '1' for c in s) for s in seqs] for f,seqs in frames.items()} for name,frames in by_name.items()}


def checks():
    t,s,_=parse_frame('0111122220',0);assert t==[0,85] and s['complete_groups']==2 and s['unknown_cells']==0
    t,s,_=parse_frame('01111222230',1);assert t==[UNKNOWN,1,86] and s['unknown_cells']==1 and s['complete_groups']==2
    t,s,_=parse_frame('01111222230',3);assert t==[UNKNOWN,21,UNKNOWN] and s['unknown_cells']==5
    assert parse_frame('11110',0)[0]==[UNKNOWN] and parse_frame('01111',0)[0]==[UNKNOWN]
    t,s,_=parse_frame('111111111',0);assert t==[UNKNOWN]*3 and s['unknown_cells']==9
    assert parse_frame('00',0)[1]['blank_frame_floor']==1
    assert parse_frame('011110',0)[1]['singleton_frame_floor']==1
    for m in permutations(range(4)):
        for w in product(range(1,5),repeat=4):
            literal=int(''.join(str(m[x-1]) for x in w),4);source=word_index(''.join(map(str,w)))
            encoded=0
            for shift in (6,4,2,0):encoded=4*encoded+m[(source>>shift)&3]
            assert literal==encoded
    return {'literal24_maps_x256_four_arrow_words':True,'phase_prefix_and_tail_all_cells_accounted':True,
            'open_runs_remain_unknown':True,'empty_singleton_frame_floor':True,'leading_zero_bytes_retained':True}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--nulls',type=int,default=199);args=ap.parse_args()
    if not args.run:print(json.dumps(MENU,ensure_ascii=True,indent=2));return
    if args.nulls<199:raise ValueError('at least199 controls per null law')
    started=time.perf_counter();local=Path(__file__).resolve().parents[1];out=local/'results/tier1_quaternary_bytes_20261010';gen=out/'generated'
    prior=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'scripts/tier1_run_integers.py',
           ROOT/'results/tier1_run_integers_20261010/INPUTS.json',ROOT/'results/tier1_run_integers_20261010/RESULT.json',
           ROOT/'scripts/tier1_music.py',ROOT/'scripts/tier1_themes.py',ROOT/'scripts/tier1_vowel_features.py']
    ledger=prior[0].read_text('utf8')
    if '../results/tier1_run_integers_20261010/RESULT.json' not in ledger or not all(p.is_file() for p in prior[2:5]):raise ValueError('exact A20 basename not attested/present; request root paths, never search results')
    receipts=[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in prior]
    a52=load('a52_allowed_stream_mask_definitions',prior[7]);s07=load('s07_allowed_model',prior[6]);stream=a52.load_streams(prior[5]);local_checks=checks()
    write_json(gen/'declared_menu.json',{'menu':MENU,'digit_maps':[list(x) for x in permutations(range(4))],'seeds':SEEDS})
    mp=local/'data/derived/messages.json';packet=json.loads(mp.read_text('utf8'));messages=packet['messages'];geometry=a52.validate_packet(messages)
    paths={'english':local/'data/reference_texts/kalevala_english_pg5186.txt','finnish':local/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    models={k:s07.model(p) for k,p in paths.items()};books=build_books(models)
    actual_frames=input_frames(messages,list(range(83)),stream);actual_patterns=zero_patterns(actual_frames);cases=frame_cases(actual_frames)
    actual,winner,eligible_count,table=evaluate(cases,books,models,True)
    nulls={};controls={};groups=a52.centre_groups()
    if winner is not None:
        for law in ('common_labels','centre_mask_labels'):
            rng=random.Random(SEEDS[law]);values=[];elig=[]
            for j in range(args.nulls):
                if law=='common_labels':p=list(range(83));rng.shuffle(p)
                else:p=a52.mask_permutation(rng,groups)
                frames=input_frames(messages,p,stream)
                if law=='centre_mask_labels':assert zero_patterns(frames)==actual_patterns
                score,_,ec,_=evaluate(frame_cases(frames),books,models);values.append(score);elig.append(ec)
                if (j+1)%50==0:print(law,j+1,flush=True)
            nulls[law]=values;exceed=sum(x>=actual for x in values)
            controls[law]={'null_replicates':len(values),'exceedances':exceed,'p_add_one':(1+exceed)/(1+len(values)),
                           'mean_maximum':sum(values)/len(values),'maximum':max(values),'eligible_case_range':[min(elig),max(elig)],'no_eligible_replicates':sum(x==0 for x in elig)}
    conservative=max((x['p_add_one'] for x in controls.values()),default=None)
    status='UNCLEAR' if winner is None else 'SIGNAL' if conservative<=.01 else 'NOTHING'
    chosen=None;win_details=None
    if winner is not None:
        ci,bi,lang,letters=winner;c=cases[ci];b=books[bi]
        chosen={'framing':c['framing'],'direction':c['direction'],'phase':c['phase'],'digit_map':list(b['digit_map']),'corpus':lang,'distinct_letters':letters}
        tokens={n:[[None if t==UNKNOWN else b['values'][t] for t in f] for f in fs] for n,fs in c['token_frames'].items()}
        valid=sum(k for word,k in c['frequencies'].items() if len(b['chars'][word])==1 and b['chars'][word] in ' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6')
        previews={n:[''.join(b['chars'][t] if t!=UNKNOWN and len(b['chars'][t])==1 and b['chars'][t] in ' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ' else '�' for t in f)[:90] for f in fs] for n,fs in c['token_frames'].items()}
        invalid=c['stats'].get('complete_groups',0)-valid
        win_details={'stats':c['stats'],'unknown_reasons':c['unknown_reasons'],'per_message':c['per_message'],'pair_units':c['pair_units'],
                     'fixed_floor_units':c['fixed_floor_units'],'denominator':c['denominator'],'valid_language_byte_groups':valid,'invalid_language_byte_groups':invalid,
                     'byte_groups_with_unknowns':tokens,'previews':previews}
        write_json(gen/'winner_groups.json',win_details)
    frame_stats=[{'case':j,'framing':c['framing'],'direction':c['direction'],'phase':c['phase'],'stats':c['stats'],'unknown_reasons':c['unknown_reasons'],
                  'pair_units':c['pair_units'],'fixed_floor_units':c['fixed_floor_units'],'denominator':c['denominator'],'per_message':c['per_message']} for j,c in enumerate(cases)]
    write_json(gen/'case_scores.json',table);write_json(gen/'null_maxima.json',nulls);write_json(gen/'frame_statistics.json',frame_stats)
    generated=[gen/'declared_menu.json',gen/'case_scores.json',gen/'null_maxima.json',gen/'frame_statistics.json']
    if winner is not None:generated.append(gen/'winner_groups.json')
    manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in generated]
    inputs={'screen':'A60','date':'2026-10-10','tier':1,'owned_paths':['scripts/tier1_quaternary_bytes.py','results/tier1_quaternary_bytes_20261010/**'],
            'fixed_menu':MENU,'exact_prior_definition_receipts':receipts,'duplicate_check':'Exact A20 attested files verified before payload reads. A20 used one integer per terminated run, endian/origin/offset menu, physical whole-raster joins; A60 fixed four-arrow chunks/per-run phase/no offsets and row-gap frames is distinct. A24 binary run lengths not repeated.',
            'guarded_helpers':'Root A52 streams/mask/geometry definitions and S07 model imported; only music streams AST definition loaded; helper mains/import side effects not executed.',
            'messages':{'path':str(mp),'sha256':sha(mp.read_bytes()),'bytes':mp.stat().st_size,'names':list(messages),'all_nine_known':True,**geometry},
            'corpora':{k:{'path':str(p),'sha256':sha(p.read_bytes()),'floor':models[k][1]} for k,p in paths.items()},
            'seeds':SEEDS,'nulls_per_law':args.nulls,'null_rule':'Ordinary shared uniform0..82 bijections and separately shared uniform within-exact3-digit-zero-mask bijections. Reconstruct identical original cells/header16 mask; latter fixes every centre and run length. Entire384-decoder/768-corpus menu re-evaluated for every replicate.',
            'script_sha256':sha(Path(__file__).read_bytes()),'generated_manifest':manifest,'dependency':'Python3.12 stdlib plus exact allowed guarded S07/A52/music definitions.',
            'regenerate':'python scripts/tier1_quaternary_bytes.py --run --nulls 199'}
    result={'screen':'A60','date':'2026-10-10','tier':1,'status':status,'decoder_cases':384,'language_cases':768,'eligible_actual_language_cases':eligible_count,
            'actual_max':None if winner is None else actual,'winner':chosen,'controls':controls,'conservative_p_max_of_controls':conservative,
            'winner_statistics':None if win_details is None else {k:v for k,v in win_details.items() if k not in ('byte_groups_with_unknowns','previews')},
            'winner_previews':None if win_details is None else win_details['previews'],'local_checks':local_checks,'geometry_checks':geometry,'elapsed_seconds':time.perf_counter()-started,
            'limits':['Fixed experimental centre byte-boundary/phase abstraction only; no game-authored encoding rule or general base4 family exclusion.',
                      'Every complete chunk is a byte by construction; printability/letters alone are not independent evidence. Invalid/out-of-model/control bytes are retained and floored.',
                      'Unchanged S07 joint-bigram heuristic/model; fixed empty/singleton-frame floors are additional accounting units, not invented characters. No source-trained correction/key fitting.',
                      'Unknown open runs and phase prefix/tails retain every unmatched cell; no deletion, padding, repair, variable phase, phase reset search, origins or offsets.',
                      'Centre-mask controls fix every delimiter position; both full-menu p-values must pass. All-nine known, no blind test/recovery/freezes/reviews/helper agents/map/ledger edits.']}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({'status':status,'actual_max':result['actual_max'],'winner':chosen,'controls':controls,'conservative_p':conservative,
                      'eligible_cases':eligible_count,'stats':None if win_details is None else win_details['stats'],
                      'valid_language_bytes':None if win_details is None else win_details['valid_language_byte_groups'],'invalid_language_bytes':None if win_details is None else win_details['invalid_language_byte_groups'],
                      'elapsed_seconds':result['elapsed_seconds']},ensure_ascii=True))


if __name__=='__main__':main()
