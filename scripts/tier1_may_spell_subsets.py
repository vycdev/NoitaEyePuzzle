"""A55: unchanged A46 exact-83 authored spell selectors, pinned May build.

Only the named gun_actions.lua member is extracted after complete index/hash
validation. Guarded A46/S04 definitions are imported, neither main is called.
No Lua/game execution or selector tuning. Eye inputs are conditional on a
fully determined, literal exact83 subset.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys
import time

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
ARCHIVE_REL='results/historical_payload_access_v1/generated/payload-9165522404945525395/data/data.wak'
ARCHIVE=ROOT/ARCHIVE_REL
ARCHIVE_SHA='9219b1453a011d1f4a60ee5c1dc091a59ddfe04cf0b0a89c59eda3e69e18ce26'
MEMBER='data/scripts/gun/gun_actions.lua'
SEED=2026101055


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load(name,path):
    sys.dont_write_bytecode=True
    s=importlib.util.spec_from_file_location(name,path);h=importlib.util.module_from_spec(s);s.loader.exec_module(h);return h


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--nulls',type=int,default=199);args=ap.parse_args()
    if not args.run:
        print(json.dumps({'screen':'A55','family':'Unchanged guarded A46 SELECTOR_FAMILY; only archive build changes.','archive_sha256':ARCHIVE_SHA,'only_member':MEMBER},ensure_ascii=True));return
    if args.nulls<199:raise ValueError('at least199 controls if an exact83 subset qualifies')
    started=time.perf_counter();local=Path(__file__).resolve().parents[1];out=local/'results/tier1_may_spell_subsets_20261010';gen=out/'generated'
    receipt_paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'results/may_phase_v1/FROZEN.json',
                   ROOT/'scripts/tier1_spell_subsets.py',ROOT/'scripts/tier1_game_codebooks.py',
                   ROOT/'results/tier1_spell_subsets_20261010/INPUTS.json',ROOT/'results/tier1_spell_subsets_20261010/RESULT.json']
    receipts=[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in receipt_paths]
    frozen=json.loads(receipt_paths[2].read_text(encoding='utf-8-sig'))
    oldinputs=json.loads(receipt_paths[5].read_text(encoding='utf-8-sig'));oldresult=json.loads(receipt_paths[6].read_text(encoding='utf-8-sig'))
    a46=load('a46_allowed_definitions',receipt_paths[3]);s04=load('s04_allowed_definitions',receipt_paths[4])
    family=a46.SELECTOR_FAMILY
    if family!=oldinputs['selector_family_predeclared']:raise ValueError('A46 family differs from recorded prior scope')
    checks=a46.selftest(s04)
    write_json(gen/'declared_menu.json',{'screen':'A55','unchanged_A46_selector_family':family,'only_changed_source':'Pinned May archive instead of pinned October archive','conditional_null_seed':SEED})
    b=ARCHIVE.read_bytes()
    if sha(b)!=ARCHIVE_SHA:raise ValueError('wrong pinned May archive SHA-256')
    attestation=frozen['inputs'][ARCHIVE_REL]
    if attestation['sha256']!=ARCHIVE_SHA or attestation['bytes']!=len(b):raise ValueError('May archive differs from exact FROZEN attestation')
    index=s04.wak_index(b);member={'member':MEMBER,'exists':MEMBER in index};records=[];types=[];levels=[];subs=[];parse_error=None
    if member['exists']:
        off,n=index[MEMBER];raw=b[off:off+n];member.update({'bytes':len(raw),'sha256':sha(raw)})
        try:
            records=a46.record_tables(raw.decode('utf8').replace('\r',''),s04)
            types,levels,subs=a46.selectors(records)
        except ValueError as e:
            parse_error=str(e)
    qualifying=[s for s in subs if s['qualifies']]
    scorable=[];unscorable=[]
    for s in qualifying:
        sub=[records[i] for i in s['record_indices']]
        if any(r[k] is None for r in sub for k in ('id','key')):unscorable.append(s['selector'])
        else:scorable.append(s)
    maps=[];scored=None;nulls=[];message_meta={'opened_for_screen':False,'transforms':0};corpus_meta={}
    # No conditional input access is possible before the source exact83 gate.
    if scorable:
        for s in scorable:
            subset=[records[i] for i in s['record_indices']]
            for layer in ('id','key'):
                chars=[s04.initial(r[layer]) for r in subset]
                for origin in (0,1):
                    indices=[(v-origin)%83 for v in range(83)]
                    maps.append({'list':s['selector'],'layer':layer,'setting':'origin:'+str(origin),
                                 'indices':indices,'chars':tuple(chars[i] for i in indices),'n':83})
        mp=ROOT/'data/derived/messages.json';packet=json.loads(mp.read_text('utf8'));names=list(packet['messages']);messages=[packet['messages'][n]['values'] for n in names]
        if len(names)!=9 or set(v for m in messages for v in m)!=set(range(83)):raise ValueError('unexpected known Eye packet')
        message_meta={'path':str(mp),'sha256':sha(mp.read_bytes()),'opened_for_screen':True,'names':names,'labels':sum(map(len,messages)),
                      'all_nine_previously_exposed':True,'header_trim':0,'transforms':len(maps)}
        paths={'english':ROOT/'data/reference_texts/kalevala_english_pg5186.txt','finnish':ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt'}
        corpora={k:p.read_text('utf8') for k,p in paths.items()};corpus_meta={k:{'path':str(p),'sha256':sha(p.read_bytes())} for k,p in paths.items()}
        rng=random.Random(SEED);perms=[]
        for _ in range(args.nulls):
            p=list(range(83));rng.shuffle(p);perms.append(p)
        scored,nulls=s04.language_run(maps,messages,corpora,perms)
    summary=[{k:s[k] for k in ('selector','family','known_count','possible_count','unknown_count','qualifies')} for s in subs]
    by_family={f:{'selectors':sum(s['family']==f for s in subs),
                  'known_count_distribution':dict(sorted(Counter(s['known_count'] for s in subs if s['family']==f).items())),
                  'unknown_membership_selectors':sum(s['family']==f and s['unknown_count']>0 for s in subs)} for f in ('type','level','intersection')}
    old_counts={s['selector']:s['known_count'] for s in oldresult['selector_counts']}
    comparison={'build_change':'May payload9165522404945525395 instead of October payload2326595580679356504; unchanged selector definitions/parser/order/scorer.',
                'october_source':oldinputs['only_source_member_opened'],'may_source':member,
                'october_authored_records':oldresult['authored_records'],'may_authored_records':len(records) if member['exists'] and parse_error is None else None,
                'october_selectors':oldresult['selector_count'],'may_selectors':len(subs),'october_exact83':oldresult['qualifying_subset_count'],'may_exact83':len(qualifying),
                'source_members_differ':member.get('sha256')!=oldinputs['only_source_member_opened']['sha256'] if member['exists'] else None,
                'same_named_selector_count_differences':[{'selector':s['selector'],'october_count':old_counts[s['selector']],'may_count':s['known_count']}
                                                         for s in subs if s['selector'] in old_counts and old_counts[s['selector']]!=s['known_count']]}
    write_json(gen/'authored_metadata.json',records);write_json(gen/'selector_membership.json',subs)
    write_json(gen/'october_may_comparison.json',comparison);write_json(gen/'null_maxima.json',nulls)
    generated=[gen/'declared_menu.json',gen/'authored_metadata.json',gen/'selector_membership.json',gen/'october_may_comparison.json',gen/'null_maxima.json']
    manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in generated]
    if not member['exists']:reason='Exact requested May gun_actions.lua member absent; index search not expanded.'
    elif parse_error:reason='Unchanged A46 static parser could not establish complete May declarations: '+parse_error
    elif not qualifying:reason='No fully determined exact83 source-selected May subset; no Eye transforms/nulls.'
    elif not scorable:reason='Exact83 source membership exists but literal ID/name-key initials are unavailable; no fallback codebook.'
    else:reason='Unchanged literal exact83 initial menu tested against the whole-menu common-label null.'
    status=scored['status'] if scored else 'UNCLEAR'
    inputs={'screen':'A55','date':'2026-10-10','tier':1,'owned_paths':['scripts/tier1_may_spell_subsets.py','results/tier1_may_spell_subsets_20261010/**'],
            'exact_prior_and_attestation_receipts':receipts,'archive':{'path':str(ARCHIVE),'sha256':sha(b),'bytes':len(b),'index_entries':len(index),'FROZEN_attestation':attestation},
            'only_member_opened':member,'selector_family_unchanged':family,'source_change':comparison['build_change'],
            'messages':message_meta,'corpora':corpus_meta,'conditional_eye_input_allowlist':[str(ROOT/x) for x in ['data/derived/messages.json','data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt']],
            'duplicate_check':'Root A55 is untested. A46 applies this exact family only to October and finds0 exact83 subsets. Research map May archive comparison is mechanism provenance, not this authored subset/language screen. No wider selectors or old recovery rerun.',
            'guarded_definitions':'Exact allowed root A46 parser/selectors/selftest and S04 WAK index/initial/language scorer. Module mains never called; no Lua/game/action execution.',
            'seed_if_qualified':SEED,'requested_nulls_if_qualified':args.nulls,'actual_nulls':len(nulls),'script_sha256':sha(Path(__file__).read_bytes()),'generated_manifest':manifest,
            'dependency':'Python3.12 standard library only plus exact allowed guarded A46/S04 helper definitions.',
            'regenerate':'python scripts/tier1_may_spell_subsets.py --run --nulls 199',
            'decision':'No fully determined literal exact83 subset => UNCLEAR source preflight; otherwise unchanged S04 whole-menu p<=.01 SIGNAL, NOTHING otherwise. Count83 alone never SIGNAL.',
            'null_rule_if_qualified':'One shared uniform permutation0..82 for all9 complete canonical messages and all exact83 ID/key/origin0/1 maps,199 repeats. Same whole-menu corpus maximum; no held-out claim.'}
    result={'screen':'A55','date':'2026-10-10','tier':1,'status':status,'reason':reason,'changed_build':comparison['build_change'],
            'may_member':member,'static_parse_error':parse_error,'authored_records':comparison['may_authored_records'],'literal_types':types,'literal_levels':levels,
            'selector_count':len(subs),'qualifying_subset_count':len(qualifying),'scorable_exact83_subset_count':len(scorable),'unscorable_exact83_subsets':unscorable,
            'eye_transforms':len(maps),'null_replicates':len(nulls),'unknown_type_records':sum(r['type'] is None for r in records),'unknown_spawn_pair_records':sum(r['paired'] is None for r in records),
            'selector_families':by_family,'selector_counts':summary,'language_result':scored,'local_parser_checks':checks,
            'october_comparison':{k:comparison[k] for k in ('october_authored_records','may_authored_records','october_selectors','may_selectors','october_exact83','may_exact83','source_members_differ')},
            'elapsed_seconds':time.perf_counter()-started,
            'limits':['Changed earlier archive only, unchanged complete A46 single-type/single-positive-level/intersection family; no unions/sorts/truncation/padding/threshold tuning.',
                      'Static declared metadata is not runtime eligibility; unknown/conditional/duplicate/misaligned fields remain UNKNOWN with no defaults.',
                      'Exact83 cardinality does not establish an Eye indexing rule or a source prior; initials are a bounded exploratory direct map if scored.',
                      'No other May member, asset/executable, recipe, translation, action or game code read/executed; complete index used only to establish exact member presence.',
                      'All nine known complete Eye messages would be reused if qualified; no blind holdout, recovery, freeze/reviewer/helper or map/ledger edit.',
                      'UNCLEAR source preflight or NOTHING menu result is not a general spell/codebook exclusion.']}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({'status':status,'records':result['authored_records'],'selectors':len(subs),'types':len(types),'levels':len(levels),'qualifying':len(qualifying),'transforms':len(maps),'nulls':len(nulls),
                      'member':member,'unknown_type':result['unknown_type_records'],'unknown_spawn':result['unknown_spawn_pair_records'],'families':by_family,
                      'score':None if scored is None else scored['actual_max'],'p':None if scored is None else scored['max_null_p'],'elapsed_seconds':result['elapsed_seconds']},ensure_ascii=True))


if __name__=='__main__':main()