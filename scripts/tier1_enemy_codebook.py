"""Tier 1 A68: authored October enemy-list/spawn-palette source preflight.

Static literal extraction only. No game/Lua execution, artificial source order,
83-entry windows, selectors chosen by counts, offsets or recovered cipher keys.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import re
import struct
import sys
import time
import unicodedata
import math

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT=ROOT/'results/tier1_enemy_codebook_20261010'
WAK=REPOSITORY/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_SHA='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
SEED=2026101068


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    b=path.read_bytes()
    return dict(path=str(path),bytes=len(b),sha256=sha(b))


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def load_definition(path,name,namespace):
    source=path.read_text('utf-8')
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),namespace)
    definition=''.join(source.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    return namespace[name],receipt(path)|dict(definition=name,definition_sha256=sha(definition.encode()),
                                            use='AST-extracted definition only, no module main/import side effects.')


def selected_paths(index):
    paths=[p for p in index if p.startswith('data/scripts/biomes/') and p.endswith('.lua')]
    paths += ['data/scripts/director_helpers.lua','data/scripts/director_helpers_design.lua',
              'data/genome_relations.csv','data/scripts/biome_scripts.lua']
    assert len(paths)==131 and len(set(paths))==131 and all(p in index for p in paths)
    return paths


def source_protocol():
    return dict(id='A68',tier=1,
        hypothesis='An independently authored ordered enemy registry or spawn palette directly indexes the83 Eye labels.',
        expected='A genuine source-native83-entry list permits a literal name/initial codebook and beats the complete menu of shared83-label controls.',
        selection='From complete pinned WAK metadata only: all127 data/scripts/biomes/**/*.lua, two exact director_helpers{,_design}.lua, exact genome_relations.csv, exact base biome_scripts.lua.',
        authored_family='Each individual named Lua table constructor whose name contains enemy/enemies or which contains a literal data/entities/animals/ path; each per-member sequence of RegisterSpawnFunction calls; genome CSV header and row names. Declaration order only, with duplicates, blank branches and source metadata retained.',
        authored_index_check='Static audit of literal decimal83 and tower enemy_list uses. tower.lua selects Random(1,#enemy_list), all87 names; only other83 token is an unrelated liquidcave item-chance threshold. No arbitrary83-prefix selector.',
        table_rule='Table list slots are unkeyed root-level fields; named metadata such as total_prob excluded by Lua table syntax, never by a count. Each slot must yield one direct literal entity path/string. Group-valued entities and dynamic/nonliteral values remain unresolved, not flattened to reach83. No positive-probability, unique-name or cross-file subset selector.',
        palette_rule='All RegisterSpawnFunction calls in source order for each file; require literal color/name and no duplicate colors for an unambiguous standalone palette. Imports are not executed or merged; effective runtime palette remains unknown.',
        genome_rule='CSV column order and row-label order are independently explicit. Their equality is checked, not fabricated; duplicate equivalent row/column books deduplicated only if actual scoring is reached.',
        qualification='Exactly83 original source slots and0 unresolved slot values; no sorted file order, windows, padding, truncation, unions, frequency filtering or numeric origin/offset menu. Exact83 alone is not SIGNAL.',
        conditional_menu='Only qualifying original source lists. Label v indexes authored position v (fixed zero origin); literal enemy path basename without .xml or literal registry name, and its first alphabetic character, both uppercase. No translation lookup or tuned alphabet.',
        conditional_framing='Canonical body labels16: in their fixed forward order. Literal-name codewords joined by one space; initial codewords concatenate. Empty names emit UNKNOWN?, not deleted.',
        conditional_score='Unchanged S07 English/Finnish joint-bigram model and floor; every adjacent non-model pair floored, empty/singleton message one floor unit. Valid enemy names/printability are automatic, not evidence.',
        conditional_null='199 common label0..82 bijections shared across all nine messages and complete qualifying-list xname/initial x2-corpus menu. Preserves shared headers/equality/lengths/canonical no-adjacent repeats.',
        seed=SEED,p_rule='(1 + null maxima >= observed maximum)/(1 +199)',
        decision='No qualifying authored83 list: UNCLEAR source preflight,0 Eye transforms,0nulls. Otherwise SIGNAL iff whole-menu p<=.01, else NOTHING for bounded literal codebooks.',
        prior_scope='Root IDEAS/map checked. S04 spells/perks/materials/biomes and A30 localized mythology do not test these enemy/spawn-palette registry constructors.',
        safeguards='No source/game/Lua execution, source download, alternate build, private fixture, broad results/raw/scratch search, freeze/reviewer/map entry or commit.',
        limits=['Source preflight does not exclude enemy/game codebook cipher families.',
                'WAK index order locates members only and is never interpreted as an authored enemy ordering.',
                'Spawn palettes are runtime registrations with imports/conditional code; static literal per-file declarations need not be effective runtime order.',
                'Group-valued spawn records and dynamic values remain unresolved; no invented flattening or selector.',
                'Genome entries are factions/herds, not a claim of one species per entry.',
                'All nine Eye messages are already known; any conditional scoring would be exploratory, not blinded.'],
        regenerate='python scripts/tier1_enemy_codebook.py --run',dependencies='Python3.12 standard library only')


TOKEN=re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\[(=*)\[|[A-Za-z_][A-Za-z_0-9]*|0[xX][0-9A-Fa-f]+|[0-9]+(?:\.[0-9]+)?|[^\s]',re.S)


def tokens(text):
    output=[]; pos=0
    while (m:=TOKEN.search(text,pos)) is not None:
        token=m[0];end=m.end()
        if token.startswith('[') and m[1] is not None:
            close=']'+m[1]+']';finish=text.find(close,end)
            if finish<0:raise ValueError('unterminated long string')
            token=text[m.start():finish+len(close)];end=finish+len(close)
        output.append((token,m.start(),end));pos=end
    return output


def literal(token):
    if token.startswith(('"',"'")):
        try:
            value=ast.literal_eval(token)
            return value if isinstance(value,str) else None
        except (ValueError,SyntaxError):
            return None
    return None


def braces(ts):
    stack=[];closing={}
    for j,(token,_,_) in enumerate(ts):
        if token=='{':stack.append(j)
        elif token=='}':
            if not stack:raise ValueError('unmatched brace')
            closing[stack.pop()]=j
    if stack:raise ValueError('unclosed brace')
    return closing


def fields(ts,a,b):
    result=[];start=a+1;stack=[]
    for j in range(a+1,b):
        token=ts[j][0]
        if token in ('{','(','['):stack.append(token)
        elif token in ('}',')',']'):
            if not stack:raise ValueError('unmatched field delimiter')
            stack.pop()
        elif token in (',',';') and not stack:
            if start<j:result.append((start,j))
            start=j+1
    if start<b:result.append((start,b))
    return result


def root_list_fields(ts,a,b):
    out=[];metadata=[]
    for start,end in fields(ts,a,b):
        f=[x[0] for x in ts[start:end]]
        if len(f)>=2 and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',f[0]) and f[1]=='=':
            metadata.append(f[0])
        else:out.append((start,end))
    return out,metadata


def record(ts,a,b,closing):
    f=[x[0] for x in ts[a:b]]
    if len(f)==1 and literal(f[0]) is not None:
        return dict(kind='direct_string',name=literal(f[0]),unresolved=False)
    if not f or f[0]!='{' or closing.get(a)!=b-1:
        return dict(kind='nonliteral_slot',name=None,unresolved=True)
    direct=[];group=False
    for start,end in fields(ts,a,b-1):
        part=[x[0] for x in ts[start:end]]
        if len(part)>=2 and part[0]=='entities' and part[1]=='=':group=True
        if len(part)>=2 and part[0]=='entity' and part[1]=='=':
            direct.append(literal(part[2]) if len(part)==3 else None)
    if len(direct)==1 and direct[0] is not None and not group:
        return dict(kind='direct_entity',name=direct[0],unresolved=False)
    return dict(kind='group_or_nonliteral_entity' if group else 'no_single_literal_entity',
                name=None,unresolved=True,
                animal_literals=[literal(x[0]) for x in ts[a:b] if literal(x[0]) is not None and literal(x[0]).startswith('data/entities/animals/')])


def source_lists(path,text,uncomment):
    clean=uncomment(text);ts=tokens(clean);closing=braces(ts);out=[]
    for j in range(len(ts)-2):
        name=ts[j][0]
        if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',name) or ts[j+1][0]!='=' or ts[j+2][0]!='{':continue
        a=j+2;b=closing[a]
        animal_literals=[literal(t[0]) for t in ts[a:b+1] if literal(t[0]) is not None and literal(t[0]).startswith('data/entities/animals/')]
        if 'enem' not in name.lower() and not animal_literals:continue
        raw,metadata=root_list_fields(ts,a,b)
        entries=[record(ts,start,end,closing) for start,end in raw]
        out.append(dict(member=path,source_kind='named_lua_table',name=name,
                        source_line=clean.count('\n',0,ts[j][1])+1,source_offset=ts[j][1],
                        slot_count=len(entries),metadata_fields=metadata,
                        unresolved_slots=sum(x['unresolved'] for x in entries),
                        direct_literal_slots=sum(not x['unresolved'] for x in entries),
                        blank_literal_slots=sum(x.get('name')=='' for x in entries),
                        animal_literal_occurrences=len(animal_literals),
                        entries=entries))
    calls=[]
    for j,(token,_,_) in enumerate(ts):
        if token!='RegisterSpawnFunction' or j+1>=len(ts) or ts[j+1][0]!='(':continue
        # Literal two-argument registration, never evaluate expressions.
        part=[x[0] for x in ts[j:j+7]]
        resolved=(len(part)>=6 and part[1]=='(' and part[3]==',' and part[5]==')'
                  and re.fullmatch(r'(?:0[xX][0-9A-Fa-f]+|[0-9]+)',part[2]) is not None
                  and literal(part[4]) is not None)
        color=int(part[2],0) if resolved else None
        calls.append(dict(color=color,name=literal(part[4]) if resolved else None,
                          unresolved=not resolved,source_line=clean.count('\n',0,ts[j][1])+1))
    if calls:
        colors=[c['color'] for c in calls if c['color'] is not None]
        duplicate_colors=len(colors)-len(set(colors))
        out.append(dict(member=path,source_kind='literal_spawn_palette',name='RegisterSpawnFunction sequence',
                        slot_count=len(calls),unresolved_slots=sum(c['unresolved'] for c in calls)+duplicate_colors,
                        duplicate_colors=duplicate_colors,entries=calls))
    return out


def genome_lists(path,text):
    rows=list(csv.reader(io.StringIO(text)))
    assert rows and rows[0][0].strip()=='HERD'
    names=[s.strip() for s in rows[0][1:]]
    rownames=[r[0].strip() for r in rows[1:] if r]
    assert all(len(r)==len(names)+1 for r in rows if r)
    return [dict(member=path,source_kind='genome_header',name='HERD columns',slot_count=len(names),
                 unresolved_slots=0,entries=[dict(name=n,unresolved=False) for n in names],row_column_order_equal=names==rownames),
            dict(member=path,source_kind='genome_rows',name='HERD rows',slot_count=len(rownames),
                 unresolved_slots=0,entries=[dict(name=n,unresolved=False) for n in rownames],row_column_order_equal=names==rownames)]


def synthetics():
    # Lexer/list boundaries and blank/group/dynamic fields, without executing Lua.
    clean=lambda x:x
    s='g_enemies={total_prob=0,{entity="data/entities/animals/a.xml"},{entity=""},{entities={"data/entities/animals/b.xml","data/entities/animals/c.xml"}},{entity="x"..suffix}}'
    ls=source_lists('synthetic.lua',s,clean)
    primary=ls[0]
    assert primary['slot_count']==4 and primary['unresolved_slots']==2 and primary['blank_literal_slots']==1
    assert primary['entries'][0]['name']=='data/entities/animals/a.xml'
    p=source_lists('synthetic.lua','RegisterSpawnFunction(0xff112233,"enemy")\nRegisterSpawnFunction(0xff112233,"other")',clean)[0]
    assert p['slot_count']==2 and p['duplicate_colors']==1
    p=source_lists('synthetic.lua','RegisterSpawnFunction(color,"enemy")',clean)[0]
    assert p['unresolved_slots']==1
    return dict(result='PASS',fixtures='Literal/blank/group/dynamic spawn records; duplicate/nonliteral palette registrations.')


def conditional_screen(qualified):
    # Reached only if independently authored source count83 justified a codebook.
    model_path=REPOSITORY/'scripts/tier1_themes.py'
    model,helper=load_definition(model_path,'model',dict(Counter=Counter,math=math,unicodedata=unicodedata))
    corpora=dict(english=REPOSITORY/'data/reference_texts/kalevala_english_pg5186.txt',
                 finnish=REPOSITORY/'data/reference_texts/kalevala_finnish_pg7000.txt')
    models={n:model(p) for n,p in corpora.items()}
    message_path=REPOSITORY/'data/derived/messages.json'
    packet=json.loads(message_path.read_text('utf-8'))
    bodies=[m['values'][16:] for m in packet['messages'].values()]
    books=[];seen=set()
    for source in qualified:
        names=[]
        for e in source['entries']:
            name=e['name']
            names.append(Path(name).stem.upper() if name else '?')
        for layer in ['literal_name','initial']:
            book=names if layer=='literal_name' else [next((c for c in n if 'A'<=c<='Z'),'?') for n in names]
            key=(layer,tuple(book))
            if key in seen:continue
            seen.add(key);books.append(dict(source={k:source[k] for k in ['member','source_kind','name']},layer=layer,book=book))
    def best(permutation):
        winner=None
        for b in books:
            join=' ' if b['layer']=='literal_name' else ''
            texts=[join.join(b['book'][permutation[v]] for v in body) for body in bodies]
            pairs=Counter(pair for s in texts for pair in zip(s,s[1:]))
            singles=sum(len(s)<2 for s in texts);denominator=sum(pairs.values())+singles
            for language,(scores,floor) in models.items():
                score=(sum(c*scores.get(pair,floor) for pair,c in pairs.items())+singles*floor)/denominator if denominator else floor
                if winner is None or score>winner['score']:
                    winner=dict(score=score,source=b['source'],layer=b['layer'],corpus=language,samples=[s[:100] for s in texts[:3]])
        return winner
    actual=best(list(range(83)));rng=random.Random(SEED);null=[]
    for trial in range(199):
        permutation=list(range(83));rng.shuffle(permutation);null.append(best(permutation)['score'])
    exceed=sum(v>=actual['score'] for v in null);p=(exceed+1)/200
    return dict(status='SIGNAL' if p<=.01 else 'NOTHING',winner=actual,p_add_one=p,exceedances=exceed,
                nulls=199,eye_transforms=len(books),corpus_cases=2*len(books),seed=SEED),dict(books=books,null_maxima=null),dict(messages=receipt(message_path),corpora={n:receipt(p) for n,p in corpora.items()},model=helper)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--self-test',action='store_true')
    args=ap.parse_args()
    if args.self_test:print(json.dumps(synthetics()));return
    if not args.run:print(json.dumps(source_protocol(),indent=2));return
    start=time.monotonic();checks=synthetics()
    helper_path=REPOSITORY/'scripts/tier1_game_codebooks.py'
    index_fn,index_helper=load_definition(helper_path,'wak_index',dict(struct=struct))
    uncomment,lexer_helper=load_definition(helper_path,'lua_uncomment',dict(re=re))
    prior_paths=[REPOSITORY/'notes/IDEAS.md',REPOSITORY/'data/research-map.json']
    priors={str(p):receipt(p) for p in prior_paths}
    ledger=prior_paths[0].read_text('utf-8');assert 'A68' in ledger
    archive=WAK.read_bytes();assert sha(archive)==WAK_SHA
    index=index_fn(archive);assert len(index)==12144
    paths=selected_paths(index)
    initial=json.loads((OUT/'INPUTS.json').read_text('utf-8')) if (OUT/'INPUTS.json').exists() else {}
    initial_stages=initial.get('allowlist_record_stages',[])
    generated=OUT/'generated';generated.mkdir(parents=True,exist_ok=True)
    write_json(generated/'index_metadata.json',[dict(path=p,offset=a,bytes=b) for p,(a,b) in index.items()])
    allowlist=[dict(path=p,offset=index[p][0],bytes=index[p][1]) for p in paths]
    write_json(generated/'payload_allowlist.json',allowlist)
    # Persist the exact membership before any payload slicing/extraction below.
    inputs=dict(id='A68',phase='131-member payload allowlist recorded before source extraction in this run.',
                archive=receipt(WAK),index_entries=len(index),payload_allowlist=paths,
                allowlist_record_stages=initial_stages,initial_source_previews=initial.get('source_payload_previews',initial.get('initial_source_previews',[])),
                helpers=dict(index=index_helper,lua_lexer=lexer_helper),priors=priors,
                protocol=source_protocol(),source_payloads_read=0,eye_transforms=0,nulls=0,
                regenerate=source_protocol()['regenerate'],dependencies=source_protocol()['dependencies'])
    write_json(OUT/'INPUTS.json',inputs)
    lists=[];member_receipts=[];parse_errors=[];selector_audit=[]
    for item in allowlist:
        p=item['path'];payload=archive[item['offset']:item['offset']+item['bytes']]
        member_receipts.append(item|dict(sha256=sha(payload)))
        try:
            text=payload.decode('utf-8-sig')
            if p.endswith('.lua'):
                clean=uncomment(text)
                for line_number,line in enumerate(clean.splitlines(),1):
                    if re.search(r'(?<![\w.])83(?![\w.])',line) or ('enemy_list' in line and p=='data/scripts/biomes/tower.lua'):
                        selector_audit.append(dict(member=p,line=line_number,text=line if len(line)<300 else line[:150]+' <full declaration retained in source_lists.json>'))
            current=genome_lists(p,text) if p.endswith('.csv') else source_lists(p,text,uncomment)
            lists.extend(current)
        except (ValueError,AssertionError,SyntaxError) as error:
            parse_errors.append(dict(member=p,error=str(error)))
    qualified=[x for x in lists if x['slot_count']==83 and x['unresolved_slots']==0]
    all_exact=[x for x in lists if x['slot_count']==83]
    eye=dict(status='UNCLEAR',eye_transforms=0,nulls=0)
    conditional_data={};conditional_inputs={}
    if qualified and not parse_errors:
        eye,conditional_data,conditional_inputs=conditional_screen(qualified)
    write_json(generated/'source_lists.json',lists)
    write_json(generated/'member_receipts.json',member_receipts)
    write_json(generated/'selector_audit.json',selector_audit)
    for name,value in conditional_data.items():write_json(generated/(name+'.json'),value)
    generated_paths=[generated/'index_metadata.json',generated/'payload_allowlist.json',generated/'source_lists.json',generated/'member_receipts.json',generated/'selector_audit.json']
    initial_path=generated/'initial_payload_allowlist.json'
    if initial_path.exists():generated_paths.append(initial_path)
    generated_paths += [generated/(n+'.json') for n in conditional_data]
    manifest={str(p.relative_to(OUT)).replace('\\','/'):receipt(p) for p in generated_paths}
    by_kind={kind:dict(lists=sum(x['source_kind']==kind for x in lists),
                      slot_counts=dict(sorted(Counter(x['slot_count'] for x in lists if x['source_kind']==kind).items())),
                      maximum_slots=max((x['slot_count'] for x in lists if x['source_kind']==kind),default=0))
             for kind in sorted({x['source_kind'] for x in lists})}
    maximum=max((x['slot_count'] for x in lists),default=0)
    tower=next(x for x in lists if x['member']=='data/scripts/biomes/tower.lua' and x['name']=='enemy_list')
    tower_counts=Counter(e['name'] for e in tower['entries'])
    assert tower['slot_count']==87 and any('Random(1,#enemy_list)' in re.sub(r'\s+','',x['text']) for x in selector_audit)
    result=dict(id='A68',date='2026-10-10',tier=1,status=eye['status'],
        archive_sha256=WAK_SHA,archive_bytes=len(archive),index_entries=len(index),
        source_members=len(paths),selected_payload_bytes=sum(x['bytes'] for x in allowlist),
        authored_lists=len(lists),by_source_kind=by_kind,
        exact83_lists=len(all_exact),qualified83_lists=len(qualified),
        unresolved_lists=sum(x['unresolved_slots']>0 for x in lists),parse_errors=parse_errors,
        maximum_source_slots=maximum,eye=eye,
        reason='No qualifying independently authored83-entry registry/palette in declared exact source preflight.' if not qualified else 'Conditional fixed codebooks evaluated only after source qualification.',
        largest_lists=[{k:x[k] for k in ['member','source_kind','name','slot_count','unresolved_slots']} for x in sorted(lists,key=lambda x:x['slot_count'],reverse=True)[:8]],
        authored_index_usage=dict(tower_enemy_list_slots=tower['slot_count'],tower_distinct_literal_names=len(tower_counts),tower_duplicate_names={n:c for n,c in tower_counts.items() if c>1},distinct_registry_rule='No independently authored set/dedup construction or lookup in tower enemy_list declaration/uses; no deduplicated mapping invented.',tower_selector='Random(1,#enemy_list); target=enemy_list[rnd]',literal83_enemy_selector=False,other_literal83='liquidcave.lua item chance threshold rnd>=83, unrelated to enemy indexing'),
        key_member_hashes=[x for x in member_receipts if x['path'] in ['data/scripts/biomes/tower.lua','data/scripts/biome_scripts.lua','data/genome_relations.csv']],
        genome_orders=[dict(name=x['name'],count=x['slot_count'],row_column_equal=x['row_column_order_equal']) for x in lists if x['source_kind'].startswith('genome_')],
        no_eye_input_access=eye['eye_transforms']==0,
        synthetic_checks=checks,seconds=time.monotonic()-start,limits=source_protocol()['limits'],
        regenerate=source_protocol()['regenerate'],generated_manifest=manifest)
    result['numeric_line']=f'A68 {result["status"]}: {len(index)} indexed members; {len(paths)} source members/{result["selected_payload_bytes"]}B; {len(lists)} authored lists; {len(all_exact)} exact83/{len(qualified)} qualified; {eye["eye_transforms"]} Eye transforms/{eye["nulls"]} nulls.'
    inputs.update(phase='Source preflight complete; exact payload allowlist persisted before extraction.',
                  source_payloads_read=len(paths),script=receipt(Path(__file__)),
                  eye_transforms=eye['eye_transforms'],nulls=eye['nulls'],conditional_inputs=conditional_inputs,
                  synthetic_checks=checks,generated_manifest=manifest,
                  generated_policy='Ignored generated/*.json only; source metadata, declarations and member hashes. No payload/archive binary or plaintext bulk copy.')
    write_json(OUT/'INPUTS.json',inputs);write_json(OUT/'RESULT.json',result)
    print(json.dumps(dict(status=result['status'],numeric_line=result['numeric_line'],by_kind=by_kind,
                         parse_errors=parse_errors,seconds=result['seconds']),ensure_ascii=True))


if __name__=='__main__':main()
