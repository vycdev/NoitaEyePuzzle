"""A52: fixed centre-boundary, four-arrow Finnish vowel-feature abstraction.

Cheap Tier1 structure screen, not decoded Finnish/simple words. Complete72-case
menu against ordinary and exact centre-mask-preserving common-label controls.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import time

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEEDS={'common_labels':202610105201,'centre_mask_labels':202610105202}
MIN_RUNS=100
MENU={'arrow_values':[1,2,3,4],'feature_classes':['BACK','FRONT','NEUTRAL'],'maps':'All36 surjective assignments of four arrow values to all three classes.',
      'centre_value':0,'framings':['canonical_digits','physical_rows'],'header_trim_canonical_labels':16,'cases':72,
      'run_rule':'Closed runs are strictly between consecutive centre cells in one frame; only runs with >=2 arrows are eligible. Nonempty initial prefix and final tail remain UNKNOWN; a frame without centre is one both-open UNKNOWN fragment.',
      'primary':'Harmony fraction = 1 - mixed_BACK_FRONT_runs / eligible_closed_runs; larger is stronger.',
      'minimum_eligible_runs_per_framing':MIN_RUNS,'length_policy':'No length fitting/weights/cap. Retain exact eligible, mixed, short/ineligible and UNKNOWN length histograms.',
      'direction_policy':'No reverse menu: presence of both feature classes in a closed run is invariant under reversing a frame; prefixes and tails swap as UNKNOWN.',
      'decision':'SIGNAL only if same72-case maximum has add-one p<=.01 in both199 ordinary and199 centre-mask-preserving common-label controls, and an actual framing meets the minimum. Report max(p_common,p_mask); insufficient runs => UNCLEAR.',
      'interpretation':'Feature segregation only. No assigned vowel letters, independently classified simple words, inferred boundaries, exception list or Finnish plaintext claim.'}


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load_streams(path):
    # Only the exact allowed function definition is loaded. The helper module's
    # imports/main are not executed, avoiding unrelated source/WAK access.
    tree=ast.parse(path.read_text('utf8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='streams']
    if len(nodes)!=1:raise ValueError('missing/duplicate exact music streams definition')
    module=ast.Module(body=nodes,type_ignores=[]);namespace={}
    exec(compile(module,str(path),'exec'),namespace)
    return namespace['streams']


def assignments():
    maps=[]
    for p in product('BFN',repeat=4):
        if set(p)!=set('BFN'):continue
        maps.append({'features':p,'back_mask':sum(1<<i for i,c in enumerate(p) if c=='B'),
                     'front_mask':sum(1<<i for i,c in enumerate(p) if c=='F')})
    assert len(maps)==36
    return maps


def summarize(seqs):
    eligible=Counter();short=Counter();unknown={k:Counter() for k in ('left_open','right_open','both_open')};all_closed=Counter()
    for s in seqs:
        if any(c not in '01234' for c in s):raise ValueError('nonorientation stream character')
        parts=s.split('0')
        if len(parts)==1:
            if s:unknown['both_open'][len(s)]+=1
            continue
        if parts[0]:unknown['left_open'][len(parts[0])]+=1
        if parts[-1]:unknown['right_open'][len(parts[-1])]+=1
        for run in parts[1:-1]:
            n=len(run);all_closed[n]+=1
            if n<2:short[n]+=1;continue
            mask=0
            for c in run:mask|=1<<(int(c)-1)
            eligible[(n,mask)]+=1
    count=sum(eligible.values())
    hist=Counter()
    for (n,mask),k in eligible.items():hist[n]+=k
    return {'frames':len(seqs),'cells':sum(map(len,seqs)),'centres':sum(s.count('0') for s in seqs),
            'eligible':eligible,'eligible_count':count,'eligible_length_counts':dict(sorted(hist.items())),
            'short_closed_length_counts':dict(sorted(short.items())),
            'all_closed_length_counts':dict(sorted(all_closed.items())),
            'unknown_length_counts':{k:dict(sorted(v.items())) for k,v in unknown.items()},
            'unknown_fragments':sum(sum(v.values()) for v in unknown.values()),
            'unknown_arrow_cells':sum(n*k for v in unknown.values() for n,k in v.items()),
            'eligible_for_primary':count>=MIN_RUNS}


def score(summary,mapping):
    if not summary['eligible_for_primary']:return -1.0,None,{}
    mixed=0;by_length=Counter()
    for (n,mask),k in summary['eligible'].items():
        if mask&mapping['back_mask'] and mask&mapping['front_mask']:
            mixed+=k;by_length[n]+=k
    return 1-mixed/summary['eligible_count'],mixed,dict(sorted(by_length.items()))


def zero_mask(label):
    return tuple(d==0 for d in (label//25,(label//5)%5,label%5))


def centre_groups():
    groups=defaultdict(list)
    for label in range(83):groups[zero_mask(label)].append(label)
    return dict(groups)


def mask_permutation(rng,groups):
    p=list(range(83))
    for labels in groups.values():
        q=labels[:];rng.shuffle(q)
        for a,b in zip(labels,q):p[a]=b
    assert sorted(p)==list(range(83)) and all(zero_mask(a)==zero_mask(b) for a,b in enumerate(p))
    return p


def centre_pattern(frames):return {k:[''.join('0' if c=='0' else '1' for c in s) for s in v] for k,v in frames.items()}


def selftest(streams,maps):
    closed=summarize(['0120','03140','012','120','12034','123'])
    assert closed['eligible_count']==2 and closed['unknown_length_counts']=={'left_open':{2:2},'right_open':{2:2},'both_open':{3:1}}
    p={'back_mask':1,'front_mask':2}
    x=closed.copy();x['eligible_for_primary']=True
    value,mixed,bylen=score(x,p);assert mixed==1 and value==.5 and bylen=={2:1}
    s='01203014012';a=summarize([s]);b=summarize([s[::-1]])
    assert a['eligible']==b['eligible'] and a['eligible_count']==b['eligible_count']
    assert all(score(a,m)==score(b,m) for m in maps)
    groups=centre_groups();rng=random.Random(9)
    for _ in range(12):mask_permutation(rng,groups)
    # Synthetic packet proves common relabel reconstruction preserves all zero
    # positions, including noncanonical physical-coordinate placement.
    packet={'toy':{'rows':['012340'],'trigrams':[{'value':0,'coordinates':[(0,0),(0,1),(0,2)]} for _ in range(16)]+[
        {'value':7,'coordinates':[(0,0),(0,2),(0,4)]},{'value':75,'coordinates':[(0,1),(0,3),(0,5)]}]}}
    actual=streams(packet,list(range(83)))
    assert sum(map(len,actual['canonical_digits']))==sum(map(len,actual['physical_rows']))==6
    for _ in range(12):assert centre_pattern(streams(packet,mask_permutation(rng,groups)))==centre_pattern(actual)
    return {'surjective_map_count36':True,'closed_run_feature_mixing':True,'prefix_tail_no_centre_unknown_accounting':True,
            'reverse_statistic_invariant':True,'exact_zero_mask_bijections':True,'physical_centre_mask_positions_preserved':True}


def validate_packet(messages):
    retained=set();total=0
    for name,m in messages.items():
        ts=m['trigrams'];values=m['values']
        if [t['value'] for t in ts]!=values:raise ValueError('canonical values/trigrams disagree')
        seen=set()
        for j,t in enumerate(ts):
            v=t['value'];digits=[v//25,(v//5)%5,v%5]
            if not 0<=v<83 or len(t['coordinates'])!=3:raise ValueError('bad retained trigram')
            for (r,c),d in zip(t['coordinates'],digits):
                if (r,c) in seen or int(m['rows'][r][c])!=d:raise ValueError('duplicate/mismatched physical coordinates')
                seen.add((r,c))
            if j>=16:total+=3;retained.add(v)
        if any(a==b for a,b in zip(values,values[1:])):raise ValueError('unexpected adjacent repeated label')
    return {'retained_cells':total,'retained_label_support':len(retained),'geometry_and_canonical_order':True}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--nulls',type=int,default=199);args=ap.parse_args()
    if not args.run:print(json.dumps(MENU,ensure_ascii=True,indent=2));return
    if args.nulls<199:raise ValueError('at least199 controls per null law required')
    started=time.perf_counter();local=Path(__file__).resolve().parents[1];out=local/'results/tier1_vowel_features_20261010';gen=out/'generated'
    source_paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'results/language_constraint_design_v1/attempt_v3/STARTED.json',ROOT/'scripts/tier1_music.py']
    receipts=[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in source_paths]
    history=json.loads(source_paths[2].read_text('utf8'));streams=load_streams(source_paths[3]);maps=assignments();checks=selftest(streams,maps)
    write_json(gen/'declared_menu.json',{'menu':MENU,'maps':maps,'seeds':SEEDS})
    mp=local/'data/derived/messages.json';messages=json.loads(mp.read_text('utf8'))['messages'];geometry=validate_packet(messages)
    if len(messages)!=9:raise ValueError('expected9 known messages')
    actual_frames=streams(messages,list(range(83)));actual_pattern=centre_pattern(actual_frames)
    def evaluate(frames,details=False):
        summaries={f:summarize(frames[f]) for f in MENU['framings']};values=[];table=[]
        for framing in MENU['framings']:
            sm=summaries[framing]
            for index,mapping in enumerate(maps):
                value,mixed,lengths=score(sm,mapping);values.append(value)
                if details:table.append({'framing':framing,'map_index':index,'arrow_to_features':dict(zip(range(1,5),mapping['features'])),
                                          'score':value,'eligible_runs':sm['eligible_count'],'mixed_runs':mixed,'mixed_length_counts':lengths})
        return max(values),summaries,table
    actual,summaries,table=evaluate(actual_frames,True)
    available=any(s['eligible_for_primary'] for s in summaries.values());nulls={};null_summaries={}
    groups=centre_groups()
    for law in ('common_labels','centre_mask_labels'):
        rng=random.Random(SEEDS[law]);scores=[];counts=[]
        for no in range(args.nulls):
            if law=='common_labels':p=list(range(83));rng.shuffle(p)
            else:p=mask_permutation(rng,groups)
            frames=streams(messages,p)
            if law=='centre_mask_labels':assert centre_pattern(frames)==actual_pattern
            value,sm,_=evaluate(frames);scores.append(value);counts.append({f:s['eligible_count'] for f,s in sm.items()})
            assert all(s['cells']==geometry['retained_cells'] for s in sm.values())
        nulls[law]=scores
        exceed=sum(x>=actual for x in scores)
        null_summaries[law]={'null_replicates':len(scores),'exceedances':exceed,'p_add_one':(1+exceed)/(1+len(scores)),
                             'mean_maximum':sum(scores)/len(scores),'maximum':max(scores),
                             'eligible_count_ranges':{f:[min(x[f] for x in counts),max(x[f] for x in counts)] for f in MENU['framings']},
                             'insufficient_all_framings_replicates':sum(x<0 for x in scores)}
    conservative=max(x['p_add_one'] for x in null_summaries.values())
    status='UNCLEAR' if not available else 'SIGNAL' if conservative<=.01 else 'NOTHING'
    winner=max(table,key=lambda x:x['score']);frame_summary={}
    for f,s in summaries.items():
        frame_summary[f]={k:v for k,v in s.items() if k!='eligible'}
    write_json(gen/'case_scores.json',table);write_json(gen/'null_maxima.json',nulls)
    write_json(gen/'frame_statistics.json',frame_summary)
    write_json(gen/'zero_mask_partition.json',[{'zero_digit_mask':list(k),'labels':v,'size':len(v)} for k,v in groups.items()])
    generated=[gen/'declared_menu.json',gen/'case_scores.json',gen/'null_maxima.json',gen/'frame_statistics.json',gen/'zero_mask_partition.json']
    manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in generated]
    inputs={'screen':'A52','date':'2026-10-10','tier':1,'owned_paths':['scripts/tier1_vowel_features.py','results/tier1_vowel_features_20261010/**'],
            'fixed_menu':MENU,'exact_prior_and_definition_receipts':receipts,
            'duplicate_check':'Historical Finnish simple-word harmony gate says independently fixed word boundaries/token class/decoder required; actual input NOT OPENED. A52 proposes literal centre boundaries/features only, no recovered characters or simple-word claim.',
            'historical_primary_rule_only':{'hypothesis':history['hypothesis'],'falsifiable_rule':history['falsifiable_rule'],'actual_input':history['actual_input'],'scope':history['scope'],'source_fact_as_recorded':history['source_fact']},
            'stream_helper':'Exact root music streams FunctionDef loaded using AST; no module imports/main executed. Both original frame definitions/header16 mask unchanged.',
            'messages':{'path':str(mp),'bytes':mp.stat().st_size,'sha256':sha(mp.read_bytes()),'names':list(messages),'all_nine_previously_known':True,**geometry},
            'null_laws':{'common_labels':'One shared uniform0..82 label bijection, reconstruct original canonical/physical cells, rerun all72 cases.',
                         'centre_mask_labels':'Partition0..82 by exact3-digit zero mask, independently uniform permutation inside every class; one resulting common bijection for all messages/menu. This preserves every centre position and run lengths, equality/shared starts/no adjacent labels. Recompute same72-case maximum.'},
            'seeds':SEEDS,'nulls_per_law':args.nulls,'script_sha256':sha(Path(__file__).read_bytes()),'generated_manifest':manifest,
            'dependency':'Python3.12 standard library only; exact guarded music streams definition, no corpus or language scorer.',
            'regenerate':'python scripts/tier1_vowel_features.py --run --nulls 199'}
    result={'screen':'A52','date':'2026-10-10','tier':1,'status':status,'mapping_count':36,'framings':2,'score_cases':72,
            'primary':'Menu maximum closed-run nonmixed BACK/FRONT fraction','actual_max':actual,'winner':winner,
            'controls':null_summaries,'conservative_p_max_of_controls':conservative,'nulls_per_control':args.nulls,
            'frame_statistics':frame_summary,'local_checks':checks,'geometry_checks':geometry,'elapsed_seconds':time.perf_counter()-started,
            'limits':['Feature abstraction/centre boundaries are proposed assumptions, not Finnish text, vowel identities, words or independently classified simple lexical tokens.',
                      'Neutral-only or single-polarity runs qualify as nonmixed by construction; only calibrated avoidance beyond both complete-menu controls could be a lead.',
                      'Normalized mixed-run fraction depends on length/features; counts by length are reported. Centre-mask controls hold every delimiter/run length fixed; word/runlength differences alone cannot support Finnish.',
                      'Unknown open prefixes and tails are not declared words; their counts/lengths are retained and they earn no harmony score.',
                      'No exceptions, letter/word/spacing fitting, corpus retrieval, key recovery, freeze, reviewer/helper, game execution or map/ledger edit.',
                      'All nine Eye messages are already known; header16 suppression is not a holdout; finite screen is not a language or cipher-family exclusion.']}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({'status':status,'actual_max':actual,'winner':winner,'controls':null_summaries,
                      'frames':{f:{k:s[k] for k in ('frames','cells','eligible_count','unknown_fragments','unknown_arrow_cells')} for f,s in summaries.items()},
                      'conservative_p':conservative,'elapsed_seconds':result['elapsed_seconds']},ensure_ascii=True))


if __name__=='__main__':main()