"""A46 Tier 1: exact-83 authored spell selectors, October static text only.

The complete selector family is declared before source counts. No Lua execution,
source-dependent count tuning, subset unions, truncation, padding, or key fitting.
"""
from __future__ import annotations
import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import re
import sys
import time

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
MEMBER = 'data/scripts/gun/gun_actions.lua'
WAK = ROOT / 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
MEMBER_SHA = '0d6a49a54a0a74bb747fc9ed22d861a15319facc04abdfb21dd196364aa20f4c'
SEED = 2026101046
SELECTOR_FAMILY = {
    'type': 'Every single literal ACTION_TYPE_* identifier appearing as a top-level authored record type.',
    'level': 'Every single integer appearing in a literal spawn_level CSV; membership requires a strictly positive aligned literal spawn_probability at that level.',
    'intersection': 'The complete Cartesian product of those types and levels, with both memberships required.',
    'order': 'Original authored actions-table record declaration order only.',
    'qualify': 'Exactly 83 records and zero unresolved membership records. No count tuning, unions, reversal, sorting, threshold variants, truncation or padding.',
    'unknown': 'Missing, duplicated, conditional or nonliteral relevant fields remain UNKNOWN; no defaults or runtime evaluation.',
    'mapping_if_qualified': 'Literal ID and literal name-key initials, S04 normalization/scorer, origin 0 or 1 cyclic inside the exact 83-record subset: index=(label-origin)%83.',
    'score_if_qualified': 'Whole-menu maximum of S04 mean corpus bigram log-lift over both named corpora, with the same maximum in 199 common-label controls.',
    'message_scope_if_qualified': 'Same S04 complete canonical messages, including shared headers; all nine known, no held-out claim.',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def write_json(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def helper():
    sys.dont_write_bytecode = True
    p = ROOT / 'scripts/tier1_game_codebooks.py'
    sp = importlib.util.spec_from_file_location('s04_static_helper', p)
    h = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(h)
    return h


def lex(s):
    """Tokenize comment-free Lua without evaluating any expression."""
    out, i = [], 0
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue
        start = i
        if s[i] in '\"\'':
            q = s[i]
            i += 1
            while i < len(s):
                if s[i] == '\\':
                    i += 2
                elif s[i] == q:
                    i += 1
                    break
                else:
                    i += 1
            else:
                raise ValueError('unclosed quoted string')
            out.append(('string', s[start:i], start, i))
            continue
        m = re.match(r'\[(=*)\[', s[i:])
        if m:
            close = ']' + m[1] + ']'
            j = s.find(close, i + m.end())
            if j < 0:
                raise ValueError('unclosed long string')
            i = j + len(close)
            out.append(('long_string', s[start:i], start, i))
            continue
        m = re.match(r'[A-Za-z_]\w*', s[i:])
        if m:
            i += len(m[0]); out.append(('name', m[0], start, i)); continue
        m = re.match(r'(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?', s[i:])
        if m:
            i += len(m[0]); out.append(('number', m[0], start, i)); continue
        val = next((p for p in ('...', '..', '==', '~=', '<=', '>=', '::') if s.startswith(p, i)), s[i])
        i += len(val); out.append(('punct', val, start, i))
    return out


def split_fields(ts):
    """Separate table fields; delimiters and Lua function/control blocks mask commas."""
    fields, start, delimiters, blocks = [], 0, [], []
    closes = {')': '(', ']': '[', '}': '{'}
    for i, t in enumerate(ts):
        val = t[1]
        if t[0] == 'punct':
            if val in ('(', '[', '{'):
                delimiters.append(val)
            elif val in closes:
                if not delimiters or delimiters.pop() != closes[val]:
                    raise ValueError('unbalanced Lua delimiter')
            elif val in (',', ';') and not delimiters and not blocks:
                if i > start:
                    fields.append(ts[start:i])
                start = i + 1
        elif t[0] == 'name':
            if val in ('function', 'if', 'for', 'while', 'repeat'):
                blocks.append([val, val in ('for', 'while')])
            elif val == 'do':
                if blocks and blocks[-1][1]:
                    blocks[-1][1] = False
                else:
                    blocks.append(['do', False])
            elif val == 'end':
                if not blocks or blocks[-1][0] == 'repeat':
                    raise ValueError('unmatched Lua end')
                blocks.pop()
            elif val == 'until':
                if not blocks or blocks[-1][0] != 'repeat':
                    raise ValueError('unmatched Lua until')
                blocks.pop()
    if delimiters or blocks:
        raise ValueError('unclosed Lua field expression')
    if start < len(ts):
        fields.append(ts[start:])
    return fields


def fields_dict(ts):
    out, duplicates = {}, set()
    for f in split_fields(ts):
        if len(f) >= 3 and f[0][0] == 'name' and f[1][1] == '=':
            k = f[0][1]
            if k in out:
                duplicates.add(k)
            out[k] = f[2:]
    for k in duplicates:
        out[k] = None
    return out, duplicates


def literal_string(ts):
    # The allowed metadata strings do not need escapes. Anything requiring Lua
    # string-escape semantics stays unknown rather than assuming a decoder.
    if ts is None or len(ts) != 1 or ts[0][0] != 'string' or '\\' in ts[0][1]:
        return None
    return ts[0][1][1:-1]


def literal_type(ts):
    if ts is not None and len(ts) == 1 and ts[0][0] == 'name' and re.fullmatch(r'ACTION_TYPE_[A-Z0-9_]+', ts[0][1]):
        return ts[0][1]
    return None


def record_tables(s, h):
    ts = lex(h.lua_uncomment(s))
    at = next((i for i in range(len(ts)-2) if [t[1] for t in ts[i:i+3]] == ['actions', '=', '{']), None)
    if at is None:
        raise ValueError('missing authored actions table')
    depth, end = 1, at + 3
    while end < len(ts) and depth:
        if ts[end][0] == 'punct' and ts[end][1] == '{': depth += 1
        elif ts[end][0] == 'punct' and ts[end][1] == '}': depth -= 1
        end += 1
    if depth:
        raise ValueError('unclosed actions table')
    entries = split_fields(ts[at+3:end-1])
    records = []
    for index, entry in enumerate(entries):
        if entry[0][1] != '{' or entry[-1][1] != '}':
            raise ValueError('nonliteral actions table entry; complete declaration count unknown')
        fs, duplicates = fields_dict(entry[1:-1])
        levels_text = literal_string(fs.get('spawn_level'))
        probs_text = literal_string(fs.get('spawn_probability'))
        raw_levels = [] if levels_text == '' else (levels_text.split(',') if levels_text is not None else None)
        levels_known = raw_levels is not None and all(re.fullmatch(r'[+-]?\d+', x.strip()) for x in raw_levels)
        levels = [int(x.strip()) for x in raw_levels] if levels_known else None
        raw_probs = [] if probs_text == '' else (probs_text.split(',') if probs_text is not None else None)
        probs_known = raw_probs is not None and all(re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?', x.strip()) for x in raw_probs)
        probs = [Decimal(x.strip()) for x in raw_probs] if probs_known else None
        pair_known = levels is not None and probs is not None and len(levels) == len(probs)
        paired = [(level, str(p)) for level,p in zip(levels, probs)] if pair_known else None
        declared_level_tokens = [int(x.strip()) for x in raw_levels or [] if re.fullmatch(r'[+-]?\d+', x.strip())]
        def expression(k):
            f = fs.get(k)
            return None if f is None else ' '.join(x[1] for x in f)
        records.append({'index': index, 'id': literal_string(fs.get('id')), 'key': literal_string(fs.get('name')),
                        'type': literal_type(fs.get('type')), 'levels': levels, 'paired': paired,
                        'declared_level_tokens': declared_level_tokens, 'duplicate_fields': sorted(duplicates),
                        'relevant_expressions': {k: expression(k) for k in ('type','spawn_level','spawn_probability')}})
    # Independently compare declaration identity/order with the exact S04 helper.
    old = h.lua_records(s, 'actions', 'name')
    if [r['id'] for r in records] != [r['id'] for r in old]:
        raise ValueError('A46 lexer declaration identity/order differs from S04')
    return records


def type_member(r, kind):
    return None if r['type'] is None else r['type'] == kind


def level_member(r, level):
    if r['levels'] is not None and level not in r['levels']:
        return False
    if r['paired'] is None:
        return None
    return any(l == level and Decimal(p) > 0 for l,p in r['paired'])


def tri_and(a,b):
    if a is False or b is False: return False
    if a is None or b is None: return None
    return True


def selectors(records):
    # Universes are all source literal categories, without inspecting subset sizes.
    types = list(dict.fromkeys(r['type'] for r in records if r['type'] is not None))
    levels = list(dict.fromkeys(l for r in records for l in r['declared_level_tokens']))
    specs = [('type', t, None) for t in types] + [('level', None, l) for l in levels]
    specs += [('intersection', t, l) for t in types for l in levels]
    out = []
    for family, typ, level in specs:
        states = [type_member(r,typ) if family == 'type' else level_member(r,level) if family == 'level' else
                  tri_and(type_member(r,typ), level_member(r,level)) for r in records]
        ids = [r['index'] for r,state in zip(records,states) if state is True]
        unknown = [r['index'] for r,state in zip(records,states) if state is None]
        label = family + ':' + ':'.join(str(x) for x in (typ,level) if x is not None)
        out.append({'selector': label, 'family': family, 'type': typ, 'level': level,
                    'known_count': len(ids), 'possible_count': len(ids)+len(unknown), 'unknown_count':len(unknown),
                    'record_indices': ids, 'unknown_indices': unknown,
                    'qualifies':len(ids)==83 and not unknown})
    return types, levels, out


def selftest(h):
    fake = '''actions = {
    { id="A", name="$action_a", type=ACTION_TYPE_PROJECTILE, spawn_level="0,1,2", spawn_probability="1,0,-1", action=function() local s="type = ACTION_TYPE_OTHER,"; if true then local t={type=ACTION_TYPE_OTHER} end end },
    { id="B", name="$action_b", type=flag and ACTION_TYPE_PROJECTILE or ACTION_TYPE_OTHER, spawn_level="1", spawn_probability="1" },
    { id="C", name="$action_c", type=ACTION_TYPE_OTHER, spawn_level="1", spawn_probability=flag and "1" or "0" },
    { id="D", name="$action_d", type=ACTION_TYPE_OTHER, spawn_level="", spawn_probability="", action=function() for x=1,3 do while x<5 do break end end repeat x=x+1 until x>5 end },
    { id="E", name="$action_e", type=ACTION_TYPE_OTHER, spawn_level="1,1", spawn_probability="0,.5" },
    { id="F", name="$action_f", type=ACTION_TYPE_OTHER, spawn_level="1,2", spawn_probability="1" },
    { id="G", name="$action_g", type=ACTION_TYPE_OTHER, spawn_level="1", spawn_probability="1", spawn_probability="0" }
    }'''
    r = record_tables(fake,h)
    assert len(r)==7 and r[0]['type']=='ACTION_TYPE_PROJECTILE'
    assert level_member(r[0],0) is True and level_member(r[0],1) is False and level_member(r[0],2) is False
    assert type_member(r[1],'ACTION_TYPE_PROJECTILE') is None
    assert level_member(r[2],1) is None and level_member(r[2],0) is False
    assert level_member(r[3],1) is False and level_member(r[4],1) is True
    assert level_member(r[5],1) is None and level_member(r[6],1) is None
    assert tri_and(None,False) is False and tri_and(None,True) is None
    return {'literal_and_conditional_metadata':True,'positive_not_nonzero_probability':True,
            'function_body_and_nested_table_fields_ignored':True,'csv_alignment_and_duplicate_fields_unknown':True,
            'declaration_order_agrees_with_S04':True}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',action='store_true')
    ap.add_argument('--nulls',type=int,default=199)
    args=ap.parse_args()
    if not args.run:
        print(json.dumps(SELECTOR_FAMILY,ensure_ascii=True,indent=2)); return
    if args.nulls < 199: raise ValueError('at least 199 common-label controls if a subset qualifies')
    started=time.perf_counter(); local=Path(__file__).resolve().parents[1]
    out=local/'results/tier1_spell_subsets_20261010'; gen=out/'generated'
    h=helper(); checks=selftest(h)
    # Save the full fixed family before source extraction/count evaluation.
    write_json(gen/'declared_menu.json',SELECTOR_FAMILY)
    b=WAK.read_bytes()
    if sha(b)!=WAK_SHA: raise ValueError('wrong October archive SHA-256')
    ix=h.wak_index(b); off,size=ix[MEMBER]; raw=b[off:off+size]
    if sha(raw)!=MEMBER_SHA: raise ValueError('wrong October gun_actions SHA-256')
    text=raw.decode('utf8').replace('\r','')
    records=record_tables(text,h); types,levels,subs=selectors(records)
    qualifying=[s for s in subs if s['qualifies']]
    summary=[{k:s[k] for k in ('selector','family','known_count','possible_count','unknown_count','qualifies')} for s in subs]
    by_family={f:{'selectors':sum(s['family']==f for s in subs),
                  'known_count_distribution':dict(sorted(Counter(s['known_count'] for s in subs if s['family']==f).items())),
                  'unknown_membership_selectors':sum(s['family']==f and s['unknown_count']>0 for s in subs)}
               for f in ('type','level','intersection')}
    eye_transforms=0; scored=None; nulls=[]; message_meta={'opened_for_screen':False,'transforms':0}; corpus_meta={}
    maps=[]
    if qualifying:
        for s in qualifying:
            subset=[records[i] for i in s['record_indices']]
            if any(r[k] is None for r in subset for k in ('id','key')):
                raise ValueError('qualifying subset has nonliteral ID/name-key; no fallback initial allowed')
            for layer in ('id','key'):
                chars=[h.initial(r[layer]) for r in subset]
                for origin in (0,1):
                    indices=[(v-origin)%83 for v in range(83)]
                    maps.append({'list':s['selector'],'layer':layer,'setting':'origin:'+str(origin),
                                 'indices':indices,'chars':tuple(chars[i] for i in indices),'n':83})
        mp=local/'data/derived/messages.json'; packet=json.loads(mp.read_text(encoding='utf8'))
        names=list(packet['messages']); messages=[packet['messages'][n]['values'] for n in names]
        if set(v for m in messages for v in m)!=set(range(83)): raise ValueError('unexpected label support')
        message_meta={'path':str(mp),'sha256':sha(mp.read_bytes()),'opened_for_screen':True,'names':names,
                      'labels':sum(map(len,messages)),'all_nine_previously_exposed':True,'header_trim':0}
        paths={'english':local/'data/reference_texts/kalevala_english_pg5186.txt',
               'finnish':local/'data/reference_texts/kalevala_finnish_pg7000.txt'}
        corpora={k:p.read_text(encoding='utf8') for k,p in paths.items()}
        corpus_meta={k:{'path':str(p),'sha256':sha(p.read_bytes())} for k,p in paths.items()}
        rng=random.Random(SEED); perms=[]
        for _ in range(args.nulls):
            p=list(range(83)); rng.shuffle(p); perms.append(p)
        scored,nulls=h.language_run(maps,messages,corpora,perms); eye_transforms=len(maps)
        message_meta['transforms']=eye_transforms
    write_json(gen/'authored_metadata.json',records)
    write_json(gen/'selector_membership.json',subs)
    write_json(gen/'null_maxima.json',nulls)
    generated=[gen/'declared_menu.json',gen/'authored_metadata.json',gen/'selector_membership.json',gen/'null_maxima.json']
    manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in generated]
    receipt_paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'scripts/tier1_game_codebooks.py',
                   ROOT/'results/tier1_game_codebooks_20261010/INPUTS.json',ROOT/'results/tier1_game_codebooks_20261010/RESULT.json']
    receipts=[{'path':str(p),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in receipt_paths]
    inputs={'screen':'A46','date':'2026-10-10','tier':1,'owned_paths':['scripts/tier1_spell_subsets.py','results/tier1_spell_subsets_20261010/**'],
            'selector_family_predeclared':SELECTOR_FAMILY,'archive':{'path':str(WAK),'sha256':sha(b),'bytes':len(b),'index_entries':len(ix)},
            'only_source_member_opened':{'member':MEMBER,'sha256':sha(raw),'bytes':len(raw)},'exact_prior_scope_receipts':receipts,
            'duplicate_check':'Root ledger A46 is untested. Exact S04 script candidates are complete contiguous83 windows and full-list modulo; no type/spawn subset selection. Map exact keyword check found no authored subset screen. Existing historical deck/cipher tests are different transforms.',
            'messages':message_meta,'corpora':corpus_meta,'conditional_input_allowlist_if_qualified':['data/derived/messages.json','data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt'],
            'script_sha256':sha(Path(__file__).read_bytes()),'dependency':'Python 3.12 standard library only; guarded exact root S04 helper definitions imported, main never called.',
            'seed_if_qualified':SEED,'requested_nulls_if_qualified':args.nulls,'actual_nulls':len(nulls),'generated_manifest':manifest,
            'regenerate':'python scripts/tier1_spell_subsets.py --run --nulls 199',
            'decision':'No determined exact83 subset => UNCLEAR source preflight, zero Eye transforms/nulls. Otherwise SIGNAL only whole-menu p<=.01, NOTHING for that bounded menu otherwise. Subset count83 alone never SIGNAL.',
            'null_rule_if_qualified':'Shared uniform permutation0..82 for all nine and all maps, each replicate; identical S04 corpora/scorer and whole-menu maximum.'}
    status=scored['status'] if scored else 'UNCLEAR'
    result={'screen':'A46','date':'2026-10-10','tier':1,'status':status,
            'reason': 'No independently source-selected, fully determined subset contains exactly83 records.' if not qualifying else 'Fixed exact83 authored subset initial menu scored against common-label controls.',
            'authored_records':len(records),'literal_types':types,'literal_levels':levels,'selector_count':len(subs),
            'qualifying_subset_count':len(qualifying),'eye_transforms':eye_transforms,'null_replicates':len(nulls),
            'unknown_type_records':sum(r['type'] is None for r in records),'unknown_spawn_pair_records':sum(r['paired'] is None for r in records),
            'selector_families':by_family,'selector_counts':summary,'language_result':scored,'local_checks':checks,
            'elapsed_seconds':time.perf_counter()-started,
            'limits':['Static authored metadata selectors only; this is not runtime spawn availability or a proof excluding spell codebooks.',
                      'Single types, single positive-probability literal levels and their pairwise intersections only; no arbitrary subsets/unions/count tuning.',
                      'Conditional/nonliteral/duplicate/misaligned fields remain UNKNOWN, with no inferred defaults.',
                      'The retrospective wand type0 probability83% is not a subset size, plaintext result, or statistical signal.',
                      'No translations, action/Lua/game execution, downloads, cipher key recovery, blind test, freeze, independent review, or map update.']}
    write_json(out/'INPUTS.json',inputs); write_json(out/'RESULT.json',result)
    print(json.dumps({'status':status,'records':len(records),'types':len(types),'levels':len(levels),'selectors':len(subs),
                      'qualifying':len(qualifying),'eye_transforms':eye_transforms,'nulls':len(nulls),
                      'unknown_type':result['unknown_type_records'],'unknown_spawn':result['unknown_spawn_pair_records'],
                      'families':by_family,'elapsed_seconds':result['elapsed_seconds'],
                      'score':None if scored is None else scored['actual_max'],'p':None if scored is None else scored['max_null_p']},ensure_ascii=True))


if __name__=='__main__':
    main()