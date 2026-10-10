"""Tier 1 October authored-list/instruction screens; static text only.

No Lua, game, solver, seed generator or blind inputs are executed. All nine Eye
messages are previously exposed. Reproduce with the pinned October data.wak.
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

WAK_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
DEFAULT_WAK = r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\historical_first_release_v1\generated\payload-2326595580679356504\data\data.wak'
BASE_ASSETS = ['data/scripts/gun/gun_actions.lua', 'data/scripts/perks/perk_list.lua',
               'data/materials.xml', 'data/biome/_biomes_all.xml']
SEED = 202610100406


def sha(b):
    return hashlib.sha256(b).hexdigest()


def write_json(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def wak_index(b):
    if len(b) < 16:
        raise ValueError('truncated WAK header')
    version, count, first, padding = struct.unpack_from('<4I', b)
    if version != 0 or padding != 0 or count > 1000000 or not 16 <= first <= len(b):
        raise ValueError('unexpected WAK header')
    out, cursor = {}, 16
    for _ in range(count):
        if cursor + 12 > first:
            raise ValueError('truncated WAK entry')
        offset, size, n = struct.unpack_from('<3I', b, cursor)
        cursor += 12
        if cursor + n > first or offset < first or offset + size > len(b):
            raise ValueError('WAK entry out of bounds')
        name = b[cursor:cursor+n].decode('utf8')
        cursor += n
        if not name.startswith('data/') or '..' in name.split('/') or name in out:
            raise ValueError('invalid/duplicate WAK path')
        out[name] = (offset, size)
    if cursor != first:
        raise ValueError('WAK index end differs from first data offset')
    return out


def lua_uncomment(s):
    # Preserve quoted strings and positions. Lua long comments/strings are handled
    # lexically; this does not parse or execute Lua semantics.
    pat = re.compile(r'--\[(=*)\[|--[^\n]*|\[(=*)\[|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.S)
    out, pos = [], 0
    while (m := pat.search(s, pos)) is not None:
        out.append(s[pos:m.start()])
        token = m[0]
        if token.startswith('--['):
            close = ']' + m[1] + ']'
            end = s.find(close, m.end())
            if end < 0:
                raise ValueError('unterminated Lua long comment')
            end += len(close)
            out.append(' ' * (end - m.start()))
            pos = end
        elif token.startswith('--'):
            out.append(' ' * len(token)); pos = m.end()
        elif token.startswith('['):
            close = ']' + m[2] + ']'
            end = s.find(close, m.end())
            if end < 0:
                raise ValueError('unterminated Lua long string')
            end += len(close)
            out.append(s[m.start():end]); pos = end
        else:
            out.append(token); pos = m.end()
    out.append(s[pos:])
    return ''.join(out)


def lua_records(s, variable, key):
    s = lua_uncomment(s)
    m = re.search(r'\b' + variable + r'\s*=\s*{', s)
    if not m:
        raise ValueError('missing authored table ' + variable)
    depth, start, i, records = 1, None, m.end(), []
    while i < len(s) and depth:
        if s[i] in '\"\'':
            q = s[i]; i += 1
            while i < len(s):
                if s[i] == '\\': i += 2
                elif s[i] == q: i += 1; break
                else: i += 1
            continue
        if s[i] == '{':
            depth += 1
            if depth == 2: start = i
        elif s[i] == '}':
            if depth == 2:
                rec = s[start:i+1]
                ident = re.search(r'\bid\s*=\s*"([^"]+)"', rec)
                named = re.search(r'\b' + key + r'\s*=\s*"([^"]+)"', rec)
                if ident: records.append({'id': ident[1], 'key': named[1] if named else ident[1]})
            depth -= 1
        i += 1
    if depth:
        raise ValueError('unclosed authored table ' + variable)
    return records


def xml_tags(s, tag):
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<' + tag + r'\b[^>]*>', s, re.S):
        # Game XML contains duplicate attributes; a static tag lexer is required.
        # Each named table field is checked for uniqueness before use.
        attrs = re.findall(r'([\w.:-]+)\s*=\s*"([^"]*)"', m[0])
        counts = Counter(k for k, v in attrs)
        if any(counts[k] > 1 for k in ['name', 'ui_name', 'biome_filename', 'x', 'y']):
            raise ValueError('duplicate relevant XML field')
        yield dict(attrs)


def letters(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return ''.join(c for c in s if 'a' <= c <= 'z')


def initial(s):
    s = Path(s.replace('\\', '/')).stem if s.endswith('.xml') else s
    s = re.sub(r'^\$?(?:action|perk|mat)_', '', s, flags=re.I)
    x = letters(s)
    return ord(x[0]) - 97 if x else 23


def ordered_unique(records):
    seen = set(); out = []
    for r in records:
        if r['id'] not in seen:
            out.append(r); seen.add(r['id'])
    return out


def candidates(lists):
    out = []
    for lname, records in lists.items():
        n = len(records)
        for layer in ['id', 'key']:
            chars = [initial(r[layer]) for r in records]
            offsets = list(range(n - 82)) if n >= 83 else []
            # Every complete 83-entry window; plus 0/1-based cyclic full list.
            maps = [(f'window:{o}', [(v + o) for v in range(83)]) for o in offsets]
            maps += [(f'modulo:{origin}', [(v - origin) % n for v in range(83)]) for origin in [0, 1]]
            seen = set()
            for setting, indices in maps:
                key = tuple(chars[i] for i in indices)
                if key in seen: continue
                seen.add(key)
                out.append({'list': lname, 'layer': layer, 'setting': setting,
                            'indices': indices, 'chars': key, 'n': n})
    return out


def corpus_weights(s):
    a = [ord(c)-97 for c in letters(s)]
    unigram = Counter(a); bigram = Counter(zip(a, a[1:]))
    outgoing = Counter(x for x,y in zip(a,a[1:]))
    # Fixed smoothing; log transition probability relative to corpus unigram.
    p = [(unigram[i]+.5)/(len(a)+13) for i in range(26)]
    w = [math.log((bigram[(i,j)]+.5)/(outgoing[i]+13)/p[j])
         for i in range(26) for j in range(26)]
    return w, {'letters':len(a),'sha256_normalized':sha(''.join(chr(i+97) for i in a).encode())}


def pair_counts(messages):
    c = Counter()
    for a in messages: c.update(zip(a,a[1:]))
    return [(x,y,n) for (x,y),n in c.items()]


def language_run(maps, messages, corpora, perms):
    edges = pair_counts(messages); total = sum(c for x,y,c in edges)
    weights, meta = {}, {}
    for name, text in corpora.items(): weights[name],meta[name] = corpus_weights(text)
    all_scores = []
    def score(m,p,w):
        c = m['chars']
        return sum(n*w[c[p[x]]*26+c[p[y]]] for x,y,n in edges)/total
    identity = list(range(83))
    for m in maps:
        for lang,w in weights.items():
            all_scores.append((score(m,identity,w),m,lang))
    all_scores.sort(key=lambda x:x[0],reverse=True)
    actual = all_scores[0][0]
    nulls = []
    for no,p in enumerate(perms):
        best = -float('inf')
        for m in maps:
            c = m['chars']; cc = [c[i] for i in p]
            for w in weights.values():
                v = sum(n*w[cc[x]*26+cc[y]] for x,y,n in edges)/total
                best = max(best,v)
        nulls.append(best)
        if (no+1)%50 == 0: print('S04 nulls',no+1,flush=True)
    pval = (1+sum(x>=actual for x in nulls))/(1+len(nulls))
    top = []
    for val,m,lang in all_scores[:8]:
        top.append({k:m[k] for k in ['list','layer','setting','n']} | {'corpus':lang,'score':val,
                   'message_initials_preview':[''.join(chr(m['chars'][v]+97) for v in a[:48]) for a in messages[:2]]})
    return {'status':'SIGNAL' if pval<=.01 else 'NOTHING','primary':'whole-menu maximum mean corpus bigram log-lift',
            'mapping_candidates':len(maps),'corpus_candidates':len(weights),'distinct_message_pairs':len(edges),
            'message_pair_occurrences':total,'actual_max':actual,'max_null_p':pval,'null_replicates':len(nulls),
            'null_maximum':max(nulls),'null_mean':sum(nulls)/len(nulls),'top':top,'corpora':meta}, nulls


def instruction_tables(texts, lists):
    coordinates, seed_literals, decks, reactions = [], [], [], []
    id_index = {r['id']:i for i,r in enumerate(lists['spells'])}
    for asset,s in texts.items():
        if asset.endswith('.xml'):
            clean = re.sub(r'<!--.*?-->', '', s, flags=re.S)
            for m in re.finditer(r'<[\w:-]+\b[^>]*>',clean,re.S):
                attrs = dict(re.findall(r'([\w.:-]+)\s*=\s*"([^"]*)"',m[0]))
                if re.fullmatch(r'-?\d+',attrs.get('x','')) and re.fullmatch(r'-?\d+',attrs.get('y','')):
                    coordinates.append({'asset':asset,'xy':[int(attrs['x']),int(attrs['y'])]})
                for k,v in attrs.items():
                    if 'seed' in k.lower() and re.fullmatch(r'-?\d+',v):
                        seed_literals.append({'asset':asset,'field':k,'value':int(v)})
                if 'add_these_child_actions' in attrs:
                    ids = [v.strip() for v in attrs['add_these_child_actions'].split(',') if v.strip()]
                    if len(ids)>=3 and all(v in id_index for v in ids):
                        decks.append({'asset':asset,'ids':ids,'indices':[id_index[v] for v in ids]})
        elif asset.endswith('.lua'):
            clean = lua_uncomment(s)
            for m in re.finditer(r'\bSetRandomSeed\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)',clean):
                coordinates.append({'asset':asset,'xy':[int(m[1]),int(m[2])],'type':'SetRandomSeed positional arguments'})
            for m in re.finditer(r'\b(?:world_)?seed\s*=\s*(-?\d+)\b',clean,re.I):
                seed_literals.append({'asset':asset,'field':m[0].split('=')[0].strip(),'value':int(m[1])})
            # Literal contiguous AddGunAction calls in authored procedural wand scripts.
            calls = list(re.finditer(r'\bAddGunAction\(\s*[^,]+,\s*"([^"]+)"\s*\)',clean))
            group = []
            for m in calls:
                if group and clean[group[-1].end():m.start()].strip():
                    if len(group)>=3 and all(x[1] in id_index for x in group):
                        ids=[x[1] for x in group];decks.append({'asset':asset,'ids':ids,'indices':[id_index[x] for x in ids]})
                    group=[]
                group.append(m)
            if len(group)>=3 and all(x[1] in id_index for x in group):
                ids=[x[1] for x in group];decks.append({'asset':asset,'ids':ids,'indices':[id_index[x] for x in ids]})
    materials = lists['materials']
    positions = {}
    for i,r in enumerate(materials): positions.setdefault(r['id'],[]).append(i)
    for attrs in xml_tags(texts['data/materials.xml'],'Reaction'):
        fields=['input_cell1','input_cell2','output_cell1']
        if all(attrs.get(k) in positions for k in fields):
            names=[attrs[k] for k in fields]
            # Preserve authored index multiplicity of duplicate material declarations.
            for a in positions[names[0]]:
                for b in positions[names[1]]:
                    for c in positions[names[2]]:
                        reactions.append({'names':names,'indices':[a,b,c]})
    return {'coordinates':coordinates,'seed_literals':seed_literals,'decks':decks,'reactions':reactions}


def instruction_run(messages, rows, tables, lists, perms):
    coords=Counter(tuple(x['xy']) for x in tables['coordinates'])
    nontrivial_coords=Counter({k:v for k,v in coords.items() if max(abs(k[0]),abs(k[1]))>=83})
    # Exact (input1,input2,output1) recipe triples: input cells symmetric, output fixed.
    recipes=Counter()
    for r in tables['reactions']:
        a,b,c=r['indices'];recipes[(a,b,c)]+=1
        if a!=b:recipes[(b,a,c)]+=1
    deck3=Counter()
    for r in tables['decks']:
        deck3.update(tuple(r['indices'][i:i+3]) for i in range(len(r['indices'])-2))
    material_n=len(lists['materials']);spell_n=len(lists['spells'])
    recipes_by_offset={}
    for o in list(range(material_n-82))+[-1]:
        c=Counter()
        for (a,b,d),n in recipes.items():
            v=((a-o)%material_n,(b-o)%material_n,(d-o)%material_n)
            if max(v)<83:c[v]+=n
        if c: recipes_by_offset[o]=c
    decks_by_offset={}
    for o in list(range(spell_n-82))+[-1]:
        c=Counter()
        for t,n in deck3.items():
            v=tuple((a-o)%spell_n for a in t)
            if max(v)<83:c[v]+=n
        if c:decks_by_offset[o]=c
    bases=[83,101,125]
    def evaluate(p,details=False):
        tri=Counter();quad=Counter();pairs=Counter()
        for a in messages:
            b=[p[x] for x in a]
            tri.update(zip(b,b[1:],b[2:]));quad.update(zip(b,b[1:],b[2:],b[3:]));pairs.update(zip(b,b[1:]))
        tests=[]
        for o,c in recipes_by_offset.items():
            tests.append(('recipe:'+str(o),sum(n*tri.get(t,0) for t,n in c.items())))
        for o,c in decks_by_offset.items():
            tests.append(('spell_triple:'+str(o),sum(n*tri.get(t,0) for t,n in c.items())))
        # Literal coordinates tested in both XY orientations and all independent signs.
        for swap in [False,True]:
            for sx,sy in [(1,1),(1,-1),(-1,1),(-1,-1)]:
                value=0
                for (a,b),n in pairs.items():
                    q=(sx*a,sy*b);q=q[::-1] if swap else q
                    value+=n*nontrivial_coords.get(q,0)
                tests.append((f'coord:direct:swap={swap}:sign={sx},{sy}',value))
                for base in bases:
                    value=0
                    for (a,b,c,d),n in quad.items():
                        q=(sx*(a*base+b),sy*(c*base+d));q=q[::-1] if swap else q
                        value+=n*nontrivial_coords.get(q,0)
                    tests.append((f'coord:base={base}:swap={swap}:sign={sx},{sy}',value))
        return max([v for k,v in tests]+[0]),sorted(tests,key=lambda x:x[1],reverse=True) if details else None
    actual,ranked=evaluate(list(range(83)),True)
    nulls=[evaluate(p)[0] for p in perms]
    pval=(1+sum(x>=actual for x in nulls))/(len(nulls)+1)
    # Exact row/whole-message base-5 seed comparison, no digit remapping. No source
    # seeds means unavailable, never a negative exclusion. Literal seeds kept distinct
    # from positional SetRandomSeed arguments and small numeric coincidences.
    seedset=Counter(x['value'] for x in tables['seed_literals'])
    rownums=[int(''.join(map(str,r)),5) for rs in rows for r in rs]
    whole=[int(''.join(str(x) for r in rs for x in r),5) for rs in rows]
    seed_hits=sum(seedset[x] for x in rownums+whole)
    return {'status':'SIGNAL' if pval<=.01 else 'NOTHING','primary':'whole-menu maximum multiplicity-weighted exact tuple occurrences',
            'actual_max':actual,'max_null_p':pval,'null_replicates':len(nulls),'null_maximum':max(nulls),
            'null_mean':sum(nulls)/len(nulls),'top_settings':[{'setting':k,'hits':v} for k,v in ranked[:12]],
            'tested_coordinate_records':sum(nontrivial_coords.values()),'distinct_nontrivial_coordinates':len(nontrivial_coords),
            'all_coordinate_records':sum(coords.values()),'discarded_small_coordinate_records':sum(coords.values())-sum(nontrivial_coords.values()),
            'recipe_records':len(tables['reactions']),'distinct_symmetric_recipe_triples':len(recipes),
            'recipe_offset_candidates':len(recipes_by_offset),'spell_deck_records':len(tables['decks']),
            'spell_triple_records':sum(deck3.values()),'spell_offset_candidates':len(decks_by_offset),
            'numeric_coordinate_candidates':32,'seed_literal_records':len(tables['seed_literals']),
            'row_integer_count':len(rownums),'whole_message_integer_count':len(whole),'exact_seed_hits':seed_hits,
            'seed_screen_status':'UNCLEAR: no named literal seed table' if not seedset else 'descriptive literal match count only',
            'recipe_scope':'static material reactions, two interchangeable inputs and first output; seed-generated LC/AP recipes unavailable'},nulls


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--wak',type=Path,default=Path(DEFAULT_WAK));ap.add_argument('--nulls',type=int,default=199)
    ap.add_argument('--out',type=Path,default=Path('results/tier1_game_codebooks_20261010'))
    args=ap.parse_args();root=Path(__file__).resolve().parents[1];out=root/args.out
    started=time.time();b=args.wak.read_bytes()
    if sha(b)!=WAK_SHA:raise ValueError('wrong October archive hash')
    idx=wak_index(b);texts={};source_meta={}
    def get(name):
        o,n=idx[name];raw=b[o:o+n];source_meta[name]={'bytes':n,'sha256':sha(raw)}
        texts[name]=raw.decode('utf8').replace('\r','');return texts[name]
    for name in BASE_ASSETS:get(name)
    lists={'spells':lua_records(texts[BASE_ASSETS[0]],'actions','name'),
           'perks':lua_records(texts[BASE_ASSETS[1]],'perk_list','ui_name'),
           'materials':[{'id':r['name'],'key':r.get('ui_name',r['name'])} for r in xml_tags(texts['data/materials.xml'],'CellData(?:Child)?') if 'name' in r],
           'biomes':[{'id':r['biome_filename'],'key':r['biome_filename']} for r in xml_tags(texts['data/biome/_biomes_all.xml'],'Biome') if 'biome_filename' in r]}
    for k in ['materials','biomes']:lists[k+'_unique_first_occurrence']=ordered_unique(lists[k])
    # Semantically named instruction asset selection from complete WAK index.
    selected=[n for n in idx if n.endswith('.xml') and (n.startswith('data/biome_impl/spliced/') or
              n.startswith('data/biome/_pixel_scenes') or (n.startswith('data/entities/items/') and 'wand' in n))]
    selected += [n for n in idx if n.endswith('.lua') and (n.startswith('data/scripts/biomes/') or
                 n.startswith('data/scripts/gun/procedural/wand'))]
    for n in selected:get(n)
    inp=root/'data/derived/messages.json';packet=json.loads(inp.read_text('utf8'))
    names=list(packet['messages']);messages=[packet['messages'][n]['values'] for n in names]
    rows=[packet['messages'][n]['rows'] for n in names]
    if set(x for a in messages for x in a)!=set(range(83)):raise ValueError('unexpected label support')
    corpus_paths={'english':root/'data/reference_texts/kalevala_english_pg5186.txt',
                  'finnish':root/'data/reference_texts/kalevala_finnish_pg7000.txt'}
    corpora={k:p.read_text('utf8') for k,p in corpus_paths.items()}
    rng=random.Random(SEED);perms=[]
    for _ in range(args.nulls):
        p=list(range(83));rng.shuffle(p);perms.append(p)
    maps=candidates(lists);tables=instruction_tables(texts,lists)
    print('lists', {k:len(v) for k,v in lists.items()},'maps',len(maps),'assets',len(texts),flush=True)
    s04,n04=language_run(maps,messages,corpora,perms)
    print('S04',s04['status'],s04['actual_max'],s04['max_null_p'],flush=True)
    s06,n06=instruction_run(messages,rows,tables,lists,perms)
    print('S06',s06['status'],s06['actual_max'],s06['max_null_p'],flush=True)
    generated=out/'generated';generated.mkdir(parents=True,exist_ok=True)
    write_json(generated/'ordered_lists.json',lists);write_json(generated/'instruction_tables.json',tables)
    write_json(generated/'null_maxima.json',{'S04':n04,'S06':n06})
    manifest=[]
    for p in [generated/'ordered_lists.json',generated/'instruction_tables.json',generated/'null_maxima.json']:
        raw=p.read_bytes();manifest.append({'path':str(p.relative_to(out)).replace('\\','/'),'bytes':len(raw),'sha256':sha(raw)})
    inputs={'archive':{'path':str(args.wak),'sha256':WAK_SHA,'bytes':len(b),'entry_count':len(idx)},
            'messages':{'path':'data/derived/messages.json','sha256':sha(inp.read_bytes()),'names':names,
                        'symbol_count':sum(map(len,messages)),'all_nine_previously_exposed':True,
                        'message_scope':'Complete physical-trigram messages including shared prefixes; no held-out claim'},
            'source_assets':source_meta,'corpora':{k:{'path':str(p.relative_to(root)).replace('\\','/'),'sha256':sha(p.read_bytes())} for k,p in corpus_paths.items()},
            'owned_paths':['scripts/tier1_game_codebooks.py','results/tier1_game_codebooks_20261010/RESULT.json',
                           'results/tier1_game_codebooks_20261010/INPUTS.json','results/tier1_game_codebooks_20261010/generated/**'],
            'script_sha256':sha(Path(__file__).read_bytes()),'generated_manifest':manifest,'dependency':'Python 3.12 standard library only','seed':SEED,'nulls':args.nulls,
            'regenerate':f'python scripts/tier1_game_codebooks.py --wak "{args.wak}" --nulls {args.nulls}',
            'source_order':'Lua top-level declaration order; XML declaration order; duplicate-preserving and first-occurrence unique XML lists. WAK index order only selects named assets, never supplies a codebook.',
            'absent_sources':['data/translations/common.csv (no localization table in WAK)','named authored alchemy recipe or world seed table; engine-generated recipes/seed algorithm not inspected'],
            'null_rule':'One common uniform permutation of labels 0..82 for all nine messages and every mapping/instruction candidate, independently repeated. Counts, equality/no-adjacent-repeat and message lengths preserved; same corpus/source/scoring/menu reapplied. Empirical p=(1+null maxima >= actual)/(1+nulls).',
            'decision':'Tier1 SIGNAL only if whole-menu p <= 0.01; NOTHING otherwise for tested menu; missing source tables explicitly UNCLEAR. No family exclusion.'}
    result={'tier':1,'date':'2026-10-10','list_counts':{k:len(v) for k,v in lists.items()},'S04':s04,'S06':s06,
            'elapsed_seconds':time.time()-started,'limits':['All-nine known inputs; exploratory and unblinded.',
            'Static authored order may differ from runtime registration IDs, especially duplicate XML names.',
            'Names/keys are initials only; localization text missing. Names themselves are valid words by construction and were not scored as plaintext.',
            'Bounded direct/window/modulo codebooks; no dynamic decks, translation values, seed generation or game execution.',
            'Coordinates use literal XML x/y and literal SetRandomSeed positional arguments, not evaluated Lua expressions; small coordinates discarded as nondiagnostic.',
            'Numeric packed-coordinate menu bases 83/101/125 is exploratory; 101 wand coincidence gives no prior.',
            'Recipe score includes every source record multiplicity in actual and null and treats two inputs as interchangeable, output fixed.',
            'NOTHING applies only to the specified finite menus; missing literal seed and generated alchemy tables remain UNCLEAR.']}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({'elapsed_seconds':result['elapsed_seconds'],'S04':s04['status'],'S06':s06['status']}))


if __name__=='__main__':main()
