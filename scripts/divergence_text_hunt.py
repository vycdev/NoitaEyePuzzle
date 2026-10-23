"""Bounded divergence diagnostics and local text-only structural hunt; no key fits.

Python 3.12 standard library. All extracted texts and bulk candidate data stay
in results/divergence_text_hunt_20261023/generated/. No game code is executed.
MANIFEST.json records the complete ordered regeneration commands, including
coverage supplements, the full output-pair screen and its labelled follow-up.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
from html import unescape
from html.parser import HTMLParser
import io
import itertools
import json
import math
from pathlib import Path
import random
import re
import struct
import sys
import unicodedata
import xml.etree.ElementTree as ET

from historical_wak_source import read_index
from class_xgak import make_key, encode as class_encode

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/divergence_text_hunt_20261023'
GEN = OUT / 'generated'
GAME = Path('C:/Program Files (x86)/Steam/steamapps/common/Noita')
ARCHIVES = {
    'october2020': ROOT / 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak',
    'installed_wak': GAME / 'data/data.wak',
}
HISTORICAL_CSV = ROOT / 'results/historical_runtime_translations_20261016/generated/payload-2326595580679356504-retry3/data/translations/common_new.csv'
REFS = [
    'data/reference_texts/kalevala_finnish_pg7000.txt',
    'data/reference_texts/kalevala_english_pg5186.txt',
    'data/reference_texts/newton_ms28_english_tablet.txt',
    'data/reference_texts/newton_ms28_latin_tablet.txt',
    'data/reference_texts/newton_ms28_latin_commentarium.txt',
    'data/raw/gutenberg_45046_finnish.txt',
    'data/raw/emerald_tablet_wiki.html',
    'data/raw/glyph_lore_wiki.html',
]
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
SHORT = dict(zip(NAMES, ['E1','W1','E2','W2','E3','W3','E4','W4','E5']))
TEXT_EXT = {'.csv','.xml','.lua','.txt','.json','.md','.html','.htm','.ini','.cfg','.vert','.frag','.glsl','.fnt','.dat'}
BINARY_EXT = {'.png','.jpg','.jpeg','.gif','.bmp','.tga','.dds','.psd','.plz','.wav','.ogg','.mp3','.bank','.ttf','.otf','.exe','.dll','.pak','.wak','.zip','.7z','.pdf','.ico','.cur','.bin','.pdb','.pyc','.o','.obj'}
MODES = ['literal', 'upper_space', 'upper_letters']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=True, indent=2) + '\n', encoding='utf8')


def load(name):
    return json.loads((OUT / name).read_text(encoding='utf8'))


def now():
    return datetime.now(timezone.utc).isoformat()


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a),len(b)))


def runs(bits, value=True, start=0):
    out = []
    for v, group in itertools.groupby(enumerate(bits), lambda z: z[1]):
        pos = [i for i, _ in group]
        if v == value and pos[-1] >= start:
            out.append([max(start,pos[0]),pos[-1]+1])
    return out


def dilation(edits, w):
    return [any(edits[max(0,t-w+1):t+1]) for t in range(len(edits))]


def inverse_window(mask, w):
    """Minimize accidental equal outputs, then plaintext substitutions.

    mask True means ciphertext difference. A different window may collide; an
    identical window must emit equal. DP state is the preceding w-1 edit bits.
    This is a structural bound, never inferred letters or fitted cipher keys.
    """
    states = {0: (0,0,[])}
    keep = (1 << (w-1)) - 1
    for t, different in enumerate(mask):
        nxt = {}
        for state, (collisions, changes, path) in states.items():
            for bit in (0,1):
                active = bool(state or bit)
                if different and not active:
                    continue
                ns = ((state << 1) | bit) & keep
                candidate = (collisions + int(active and not different), changes+bit, path+[bit])
                if ns not in nxt or candidate[:2] < nxt[ns][:2]:
                    nxt[ns] = candidate
        states = nxt
    best = min(states.values(), key=lambda z:z[:2])
    active = dilation(best[2],w)
    return {'minimum_equal_output_collisions':best[0], 'minimum_edits_at_that_collision_bound':best[1],
            'one_minimum_edit_position_set':[i for i,v in enumerate(best[2]) if v],
            'required_collision_positions':[i for i,(a,b) in enumerate(zip(active,mask)) if a and not b],
            'collision_free_possible':best[0] == 0,
            'conditional_independent_hash_log10_factor':-best[0]*math.log10(83)}


def cancellation_window(mask,w):
    """Abstract mask witness for c[t]=k[t]+sum(p[t-j],j=0..w-1) mod83.

    Differences -1,0,1 are realizable by two binary plaintext streams. Every
    isolated single edit changes exactly w outputs, yet overlapping edits can
    cancel. Numeric Eye labels and unknown keys/letters are never used.
    """
    states={(0,)*(w-1):(0,[])}
    for different in mask:
        nxt={}
        for state,(cost,path) in states.items():
            for delta in [-1,0,1]:
                total=sum(state)+delta
                if bool(total)!=different:continue
                ns=(state+(delta,))[1:] if w>1 else ()
                candidate=(cost+int(delta!=0),path+[delta])
                if ns not in nxt or candidate[0]<nxt[ns][0]:nxt[ns]=candidate
        states=nxt
        if not states:return {'possible':False}
    cost,path=min(states.values(),key=lambda z:z[0])
    assert [sum(path[max(0,t-w+1):t+1])!=0 for t in range(len(path))]==mask
    return {'possible':True,'minimum_nonzero_binary_input_differences':cost,
            'abstract_delta_sequence':path,'changed_positions':[i for i,d in enumerate(path) if d]}


def binomial_tail(n, k, p):
    return min(1.0, sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1)))


def profiles():
    raw = (ROOT/'data/derived/messages.json').read_bytes()
    src = json.loads(raw)['messages']
    messages = {n:src[n]['values'][1:] for n in NAMES}
    pairs = []
    for a,b in itertools.combinations(NAMES,2):
        x,y = messages[a],messages[b]
        eq = [u==v for u,v in zip(x,y)]
        first = lcp(x,y)
        row = {'a':a,'b':b,'length':len(eq),'common_prefix':first,
               'equality_mask_full':' '.join(''.join('1' if z else '0' for z in eq[i:i+10]) for i in range(0,len(eq),10)),
               'post_divergence_mask':''.join('1' if z else '0' for z in eq[first:]),
               'equal_runs_after_divergence':runs(eq,True,first),
               'different_runs_after_divergence':runs(eq,False,first),
               'matches_after_divergence':sum(eq[first:]),
               'post_divergence_positions':len(eq)-first}
        for start,stop in [(0,25),(1,26),(1,25),(30,None)]:
            selected=eq[first+start:first+stop if stop else None]
            row[f'offset_{start}_{stop}']={'equal':sum(selected),'positions':len(selected)}
        pairs.append(row)
    focus = [r for r in pairs if (r['a'],r['b']) in [('east1','west1'),('east4','east5')]]
    windows=[]
    for w in range(1,7):
        cases=[]
        for row in focus:
            a,b=row['a'],row['b']
            # Truncate before the late mostly-different suffix as well as full.
            for endpoint in [49 if a=='east1' else 42,row['length']]:
                mask=[x!=y for x,y in zip(messages[a][:endpoint],messages[b][:endpoint])]
                cases.append({'pair':[a,b],'end_exclusive':endpoint,**inverse_window(mask,w),
                              'linear_cancellation_control':cancellation_window(mask,w)})
        windows.append({'w':w,'cases':cases,
                        'joint_early_min_collisions':sum(z['minimum_equal_output_collisions'] for z in cases[::2]),
                        'joint_full_min_collisions':sum(z['minimum_equal_output_collisions'] for z in cases[1::2])})
    lag=[]
    for k in range(1,21):
        selections={}
        for label,offset in [('full_with_marker',0),('body',1),('tail_after_original_40',40),('tail_after_original_50',50)]:
            hits=[]; n=0
            for name in NAMES:
                values=src[name]['values'][offset:]
                hits.extend([{'message':name,'left_original_index':i+offset,'right_original_index':i+offset+k}
                             for i in range(len(values)-k) if values[i]==values[i+k]])
                n+=max(0,len(values)-k)
            selections[label]={'matches':len(hits),'positions':n,'uniform_expected':n/83,'hits':hits}
        lag.append({'lag':k,**selections})
    def aggregate(which, exclude=()):
        rows=[r for r in pairs if (r['a'],r['b']) not in exclude]
        return {'pair_count':len(rows),'equal':sum(r[which]['equal'] for r in rows),
                'positions':sum(r[which]['positions'] for r in rows)}
    coin={which:aggregate(which) for which in ['offset_0_25','offset_1_26','offset_1_25','offset_30_None']}
    coin['exclude_entire_E1W1_E4E5']={which:aggregate(which,[('east1','west1'),('east4','east5')]) for which in coin.copy()}
    dump('PROFILES.json',{'created_utc':now(),'input_sha256':sha(raw),'lengths':{n:len(messages[n]) for n in NAMES},
                         'marker_values':{n:src[n]['values'][0] for n in NAMES},'mask_legend':'1=equal, 0=different; body index 0=original c1; half-open intervals',
                         'pairs':pairs,'finite_window_inverse_support':windows,'coincidence_selection_sensitivities':coin})
    dump('LAGS.json',{'lags':lag,'limits':'Raw repeated-symbol counts are within messages, not between-message divergence masks. Twenty exploratory lags and three overlapping selections; no fresh significance claim.'})
    print(json.dumps({'pairs':len(pairs),'focus':focus,'finite_windows':windows,'coincidences':coin},ensure_ascii=True))


class TextHTML(HTMLParser):
    def __init__(self):
        super().__init__();self.parts=[];self.hidden=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.hidden+=1
        if tag in ('p','br','div','li','h1','h2','h3','tr'):self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.hidden=max(0,self.hidden-1)
        if tag in ('p','div','li','tr'):self.parts.append('\n')
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)


def html_text(text):
    p=TextHTML();p.feed(text);return ''.join(p.parts)


def human(text):
    words=re.findall(r'[^\W\d_]+',text,re.UNICODE)
    return len(text)>=20 and len(words)>=2 and sum(map(len,words))>=12


def clean_escapes(text):
    return unescape(text.replace('\\n','\n').replace('\\r','\r').replace('\\t','\t').replace('\\"','"').replace("\\'","'"))


def records_from_text(source,text):
    suffix=Path(source['path']).suffix.lower()
    base={k:source[k] for k in ('version','path')}
    output=[]; stats=Counter(); errors=[]
    def add(value,location,language='unlabelled',kind='string'):
        value=clean_escapes(value)
        if not human(value):return
        output.append({**base,'location':location,'language':language,'kind':kind,'text':value})
    if suffix=='.csv':
        try:
            rows=list(csv.reader(io.StringIO(text,newline='')))
            if not rows:return [],{},[]
            header=rows[0];translation=('en' in header or source['path'].endswith('translation.csv'))
            stats['csv_rows']=max(0,len(rows)-1)
            stats['translation_tables']=int(translation)
            if translation:
                stats['finnish_columns']=sum(x.strip().lower() in ('fi','finnish') for x in header)
                stats['english_columns']=sum(x.strip().lower()=='en' for x in header)
            for ordinal,row in enumerate(rows[1:],2):
                for col,value in enumerate(row):
                    if translation and col==0:continue
                    language=header[col] if translation and col<len(header) else 'unlabelled'
                    if source['version']=='installed_mod_fi' and not language:language='fi_mod'
                    add(value,f'csv:{ordinal}:{col}:{row[0] if row else ""}',language,'translation' if translation else 'csv')
        except csv.Error as e:errors.append(str(e))
    elif suffix=='.xml':
        try:
            tree=ET.fromstring(text)
            for i,node in enumerate(tree.iter()):
                for key,value in node.attrib.items():add(value,f'node:{i}:{node.tag}@{key}',kind='xml_attribute')
                if node.text:add(node.text,f'node:{i}:text',kind='xml_text')
                if node.tail:add(node.tail,f'node:{i}:tail',kind='xml_tail')
        except ET.ParseError as e:
            errors.append(str(e))
            for i,match in enumerate(re.finditer(r'(["\'])(.*?)\1',text,re.S)):
                add(match[2],f'lexical_attribute:{i}',kind='xml_lexical_fallback')
    elif suffix=='.lua':
        # Lexical strings only; never evaluate game expressions or load Lua.
        pattern=r'\[(=*)\[(.*?)\]\1\]|"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\''
        for i,m in enumerate(re.finditer(pattern,text,re.S)):
            add(next(x for x in m.groups()[1:] if x is not None),f'lua_string:{i}',kind='lua_string')
        for i,line in enumerate(text.splitlines()):
            if '--' in line:add(line.split('--',1)[1],f'line:{i+1}:comment',kind='lua_comment')
    else:
        if suffix in ('.html','.htm'):text=html_text(text)
        add(text,'document',kind='document')
        for i,para in enumerate(re.split(r'\n\s*\n',text)):add(para,f'paragraph:{i}',kind='paragraph')
        for i,line in enumerate(text.splitlines()):add(line,f'line:{i+1}',kind='line')
    # Retain whole values and additional natural sentence/paragraph starts.
    extras=[]
    for row in output:
        for i,part in enumerate(re.split(r'(?:\n\s*\n|(?<=[.!?])\s+)',row['text'])):
            if part!=row['text'] and human(part):extras.append({**row,'text':part,'location':row['location']+f':sentence:{i}','kind':'sentence'})
    return output+extras,dict(stats),errors


def decode_text(raw):
    if b'\0' in raw[:8192] and not raw.startswith((b'\xff\xfe',b'\xfe\xff')):return None,None
    for encoding in (['utf-16'] if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else ['utf-8-sig','cp1252']):
        try:
            text=raw.decode(encoding)
            if text and sum(c.isprintable() or c in '\r\n\t' for c in text)/len(text)>=0.97:
                return text,encoding
        except UnicodeError:pass
    return None,None


def extract():
    GEN.mkdir(parents=True,exist_ok=True)
    sources=[]; counts=Counter(); errors=[]; archive_meta={};stat=Counter()
    recfile=(GEN/'TEXT_RECORDS.jsonl').open('w',encoding='utf8',newline='\n')
    def process(version,name,raw,origin):
        suffix=Path(name).suffix.lower()
        if suffix in BINARY_EXT:
            counts[version+':known_binary_skipped']+=1;return
        text,encoding=decode_text(raw)
        if text is None:
            counts[version+':nontext']+=1;return
        if suffix not in TEXT_EXT and not re.search(r'[A-Za-z]{3,}.*[A-Za-z]{3,}',text,re.S):
            counts[version+':unrecognized_without_words']+=1;return
        target=GEN/'extracted'/version/name
        assert target.resolve().is_relative_to((GEN/'extracted').resolve())
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        src={'version':version,'path':name,'origin':origin,'bytes':len(raw),'sha256':sha(raw),'encoding':encoding}
        records,stats,parse_errors=records_from_text(src,text)
        counts[version+':text_files']+=1;counts[version+':records']+=len(records)
        for key,value in stats.items():stat[version+':'+key]+=value
        if parse_errors:errors.append({'version':version,'path':name,'errors':parse_errors})
        src['candidate_records']=len(records);src['candidate_record_languages']=dict(Counter(r['language'] for r in records));src['csv_stats']=stats;sources.append(src)
        for row in records:recfile.write(json.dumps(row,ensure_ascii=True)+'\n')
    for version,path in ARCHIVES.items():
        with path.open('rb') as f:
            header=f.read(16);count=struct.unpack('<4I',header)[1];f.seek(0)
            _,entries=read_index(f,path.stat().st_size,count)
            for name,entry in sorted(entries.items()):
                if Path(name).suffix.lower() in BINARY_EXT:
                    counts[version+':known_binary_skipped']+=1;continue
                f.seek(entry['offset']);raw=f.read(entry['bytes']);assert len(raw)==entry['bytes']
                process(version,name,raw,str(path))
        with path.open('rb') as f:hash_value=hashlib.file_digest(f,'sha256').hexdigest()
        archive_meta[version]={'path':str(path),'bytes':path.stat().st_size,'sha256':hash_value,'entries':count}
    old_csv=HISTORICAL_CSV.read_bytes()
    assert len(old_csv)==1011269 and sha(old_csv)=='8400cf5323efce4b12ad4e9d1e8203ed838326f93cb3fac92b157f13479b9524'
    process('october2020_loose','data/translations/common_new.csv',old_csv,str(HISTORICAL_CSV))
    # Current loose data can override archived source; retain both as versions.
    for path in sorted((GAME/'data').rglob('*')):
        if path.is_file() and path.suffix.lower() not in BINARY_EXT:
            process('installed_loose',path.relative_to(GAME).as_posix(),path.read_bytes(),str(path))
    mod=GAME/'mods/translation_fi/translation.csv'
    if mod.is_file():process('installed_mod_fi','mods/translation_fi/translation.csv',mod.read_bytes(),str(mod))
    for name in REFS:
        path=ROOT/name
        if not path.is_file():
            errors.append({'reference_missing':name});continue
        raw=path.read_bytes();text,encoding=decode_text(raw)
        assert text is not None
        process('reference',name,raw,str(path))
    recfile.close()
    source_inventory=GEN/'SOURCE_FILES.jsonl'
    source_inventory.write_text(''.join(json.dumps(row,ensure_ascii=True)+'\n' for row in sources),encoding='utf8')
    parse_file=GEN/'PARSE_ERRORS.json'
    parse_file.write_text(json.dumps(errors,ensure_ascii=True,indent=2)+'\n',encoding='utf8')
    dump('EXTRACTION.json',{'created_utc':now(),'archives':archive_meta,'counts':dict(counts),'csv_stats':dict(stat),
                            'parse_error_count':len(errors),'parse_errors_first_eight':errors[:8],
                            'source_file_count':len(sources),
                            'reference_sources':[r for r in sources if r['version']=='reference'],
                            'translation_sources':[r for r in sources if r.get('csv_stats',{}).get('translation_tables')],
                            'full_inventory':{'path':source_inventory.relative_to(ROOT).as_posix(),'bytes':source_inventory.stat().st_size,'sha256':sha(source_inventory.read_bytes())},
                            'parse_errors':{'path':parse_file.relative_to(ROOT).as_posix(),'bytes':parse_file.stat().st_size,'sha256':sha(parse_file.read_bytes())},
                            'limits':'XML parse failures use quoted-value lexical fallback. Lua strings/comments are lexical; expressions are not evaluated. Numeric, path and short labels remain in extracted source but may not meet human-text candidate criteria. Official tables and installed Finnish mod remain separately attributed. Loose data may be modified. No OCR, binary executable/resource string mining or runtime-generated concatenations.'})
    print(json.dumps({'counts':dict(counts),'stats':dict(stat),'errors':len(errors),'sources':len(sources)}))


def normalize(text, mode):
    if mode=='literal':return text
    text=text.upper()
    if mode=='upper_letters':return ''.join(c for c in text if c.isalpha())
    return ' '.join(''.join(c if c.isalpha() else ' ' for c in text).split())


def source_language(row):
    if row['version']=='reference':
        p=row['path']
        return 'fi' if ('finnish' in p or '45046' in p) else ('la' if 'latin' in p else 'en')
    if row['version']=='installed_mod_fi':return row['language'].lower().strip() or 'unlabelled'
    language=row['language'].lower().strip()
    if language in ('en','fi'):return language
    return language or 'unlabelled'


def load_pools(include_supplement=False):
    pools=defaultdict(list)
    for filename in (['TEXT_RECORDS.jsonl','SUPPLEMENT_RECORDS.jsonl'] if include_supplement else ['TEXT_RECORDS.jsonl']):
        path=GEN/filename
        if not path.is_file():continue
        for line in path.open(encoding='utf8'):
            row=json.loads(line)
            lang=source_language(row)
            # Separate language labels. Unlabelled literals/comments have their own pool.
            group=('reference' if row['version']=='reference' else ('mod' if row['version']=='installed_mod_fi' else 'game'))+':'+lang
            pools[group].append(row)
    return pools


def supplement():
    """Complete lexical text-node/comment and unspaced CJK candidate coverage."""
    out=(GEN/'SUPPLEMENT_RECORDS.jsonl').open('w',encoding='utf8',newline='\n');counts=Counter()
    for line in (GEN/'SOURCE_FILES.jsonl').open(encoding='utf8'):
        source=json.loads(line);version=source['version'];name=source['path']
        if version=='reference':continue
        path=GEN/'extracted'/version/name
        text=path.read_bytes().decode(source['encoding'])
        suffix=Path(name).suffix.lower()
        values=[]
        if suffix=='.xml':
            # This supplements both valid and engine-permissive malformed XML.
            for i,m in enumerate(re.finditer(r'>([^<>]+)<|<!--(.*?)-->',text,re.S)):
                value=m[1] if m[1] is not None else m[2]
                if human(value):values.append({'version':version,'path':name,'location':f'supplement_xml_text:{i}',
                                               'language':'unlabelled','kind':'xml_text_comment','text':clean_escapes(value)})
        elif suffix=='.csv':
            rows=list(csv.reader(io.StringIO(text,newline='')))
            if not rows:continue
            header=rows[0]
            for i,row in enumerate(rows[1:],2):
                for j,value in enumerate(row):
                    # The primary two-word heuristic omits some unspaced text.
                    cjk=sum(0x3040<=ord(c)<=0x30ff or 0x3400<=ord(c)<=0x9fff or 0xac00<=ord(c)<=0xd7af for c in value)
                    if len(value)>=20 and cjk>=12:
                        values.append({'version':version,'path':name,'location':f'supplement_csv:{i}:{j}:{row[0] if row else ""}',
                                       'language':header[j] if j<len(header) else 'unlabelled','kind':'unspaced_translation','text':clean_escapes(value)})
        for row in values:
            out.write(json.dumps(row,ensure_ascii=True)+'\n');counts[version+':'+row['language']]+=1
    out.close()
    dump('SUPPLEMENT.json',{'created_utc':now(),'counts':dict(counts),'candidate_records':sum(counts.values()),
                            'reason':'Primary two-word heuristic is unsuitable for unspaced Japanese/Chinese/Korean. XML lexical text nodes/comments supplement both valid and malformed XML; all source bytes were already extracted.',
                            'search_pools':['game:unlabelled','game:jp','game:zh-cn','game:ko'],
                            'limits':'This supplement broadens candidate coverage; it does not establish stock installation authenticity or evaluate runtime concatenations.'})
    print(json.dumps({'counts':dict(counts),'records':sum(counts.values())}))


def roles_needed():
    return load('PROFILES.json')['lengths']


def match_three(children, roles, need):
    """Distinct next-symbol branches for three differently sized leaf roles."""
    choices={role:[] for role in roles}
    for char,items in children.items():
        for role in roles:
            eligible=[p for p in items if p['remaining']>=need[role]]
            if eligible:choices[role].append((char,len(eligible),eligible[0]))
    count=0;example=None
    for a,b,c in itertools.product(*(choices[role] for role in roles)):
        if len({a[0],b[0],c[0]})<3:continue
        count+=a[1]*b[1]*c[1]
        if example is None:example={role:x[2] for role,x in zip(roles,(a,b,c))}
    return count,example


def structural_tree(candidates, ratio, need):
    """Exact target LCP tree by counted source-start assignments, not key fits.

    Prefix trie is represented only at the five observed fork depths. Equal
    source versions/identical text starts have already been deduplicated.
    """
    depth={k:int(k*ratio) for k in [2,5,9,20,24]}
    A={};D={};C={};B={};root_rows=[]
    def groups(level):
        by=defaultdict(lambda:defaultdict(list))
        for p in candidates:
            text=p['prefix']
            if len(text)>level:by[text[:level]][text[level]].append(p)
        return by
    for target,level,roles in [(A,depth[24],['east1','west1','east2']), (D,depth[20],['east4','west4','east5'])]:
        for prefix,children in groups(level).items():
            if len(children)<3:continue
            n,example=match_three(children,roles,need)
            if n:target[prefix]=(n,example)
    # C: E3 versus the E4/W4/E5 subtree, at depth 9.
    gc=groups(depth[9])
    for dp,(dn,de) in D.items():
        pre=dp[:depth[9]];dc=dp[depth[9]]
        for char,items in gc.get(pre,{}).items():
            if char==dc:continue
            allowed=[p for p in items if p['remaining']>=need['east3']]
            if not allowed:continue
            n=dn*len(allowed);example={**de,'east3':allowed[0]}
            if pre not in C:C[pre]=[0,None,0]
            C[pre][0]+=n;C[pre][2]+=1
            if C[pre][1] is None:C[pre][1]=example
    # B: W2, W3, and C must occupy three distinct branches at depth 5.
    gb=groups(depth[5])
    for cp,(cn,ce,cgroups) in C.items():
        pre=cp[:depth[5]];cc=cp[depth[5]]
        choices={role:[] for role in ['west2','west3']}
        for char,items in gb.get(pre,{}).items():
            if char==cc:continue
            for role in choices:
                eligible=[p for p in items if p['remaining']>=need[role]]
                if eligible:choices[role].append((char,len(eligible),eligible[0]))
        for x,y in itertools.product(choices['west2'],choices['west3']):
            if x[0]==y[0]:continue
            n=cn*x[1]*y[1];example={**ce,'west2':x[2],'west3':y[2]}
            if pre not in B:B[pre]=[0,None,0]
            B[pre][0]+=n;B[pre][2]+=cgroups
            if B[pre][1] is None:B[pre][1]=example
    # Root: A and B must differ at depth 2.
    grouped_A=defaultdict(list)
    for ap,(an,ae) in A.items():grouped_A[ap[:depth[2]]].append((ap,an,ae))
    total=0
    root_groups=0
    for bp,(bn,be,bgroups) in B.items():
        for ap,an,ae in grouped_A.get(bp[:depth[2]],[]):
            if ap[depth[2]]==bp[depth[2]]:continue
            n=an*bn;total+=n;root_groups+=1
            if len(root_rows)<200:
                root_rows.append({'assignment_count':n,'score_exact_lcp_constraints':36,
                                  'prefixes':{'A':ap,'B':bp},'example':{**ae,**be}})
    return {'exact_nine_source_start_assignments':total,'root_skeletons':root_rows,
            'A_three_way_24_groups':len(A),'D_three_way_20_groups':len(D),
            'C_four_leaf_groups':len(C),
            'B_six_leaf_groups':len(B),'root_prefix_group_combinations':root_groups,
            'candidate_record':'All exact source-start assignments have prefix score 36/36. They are counted by factored subtree products; only the first 200 representative root examples are materialized. This is not a list of every combinatorial assignment.',
            'A_examples':[{'prefix':p,'assignments':v[0],'example':v[1]} for p,v in sorted(A.items())],
            'D_examples':[{'prefix':p,'assignments':v[0],'example':v[1]} for p,v in sorted(D.items())]}


def make_candidates(rows,mode,ratio,all_offsets=False):
    lengths=roles_needed();need={n:math.ceil(v*ratio) for n,v in lengths.items()}
    minlen=min(need.values());maxprefix=int(24*ratio)+1
    unique={}; aliases=0
    # Deduplicate identical complete normalized values, preserving representative
    # attribution; archived copies never supply extra branches by multiplicity.
    for ordinal,row in enumerate(rows):
        text=normalize(row['text'],mode)
        if len(text)<minlen:continue
        if text in unique:aliases+=1;continue
        unique[text]={'row':ordinal,'source':{k:v for k,v in row.items() if k!='text'}}
    candidates=[];textmap={}
    for ordinal,(text,info) in enumerate(unique.items()):
        offsets=range(len(text)-minlen+1) if all_offsets else [0]
        textmap[ordinal]=text
        for offset in offsets:
            candidates.append({'prefix':text[offset:offset+maxprefix], 'remaining':len(text)-offset,
                               'text_id':ordinal,'offset':offset,'source':info['source']})
    return candidates,textmap,need,aliases


def pair_mask_search(candidates,textmap,ratio,w,end=49,linear_alphabet=None,target_override=None,divergence_override=None):
    """Top complete fixed-budget E1/W1 early-profile matches, no cipher key.

    For ratio 1, compare observed difference support with plaintext substitutions
    dilated w. For ratio 2, each ciphertext site covers two characters (any
    differing character marks that input block). For ratio .5, repeat each
    character twice; this is a declared fixed-boundary toy framing only.
    """
    divergence=24 if divergence_override is None else divergence_override
    target=target_override if target_override is not None else [not (i<24 or 28<=i<32 or 36<=i<49) for i in range(end)]
    target_bits=sum(1<<i for i,v in enumerate(target) if v);clip=(1<<end)-1
    groups=defaultdict(list);need=math.ceil(end*ratio)
    for p in candidates:
        if p['remaining']>=need:groups[p['prefix'][:int(divergence*ratio)]].append(p)
    best=[];examined=0;exact=0;length_hist=Counter();cap_groups=0
    for prefix,items in groups.items():
        # Identical compared spans are one candidate; source aliases retained
        # through the text/source manifest. No cap on compared pair counts.
        spans={}
        for p in items:
            span=textmap[p['text_id']][p['offset']:p['offset']+need]
            # Literal HTML whitespace and arbitrary indentation are not prose
            # candidates. Keep normalized letter-only spans and all readable
            # game/corpus phrases, without requiring a guessed word boundary.
            letters=sum(c.isalpha() for c in span)
            if letters<min(12,len(span)) or letters<0.4*len(span) or not any(c.isalpha() for c in prefix):continue
            spans.setdefault(span,p)
        branch_spans=defaultdict(list)
        for span,p in spans.items():
            branch=span[int(divergence*ratio):math.ceil((divergence+1)*ratio)]
            branch_spans[branch].append((span,p))
        pairs=(pair for left,right in itertools.combinations(branch_spans.values(),2) for pair in itertools.product(left,right))
        for (a,pa),(b,pb) in pairs:
            if ratio==1:edits=[x!=y for x,y in zip(a,b)]
            elif ratio==2:edits=[a[2*i:2*i+2]!=b[2*i:2*i+2] for i in range(end)]
            else:edits=[a[i//2]!=b[i//2] for i in range(end)]
            if not edits[divergence]:continue
            if linear_alphabet:
                index={c:i for i,c in enumerate(linear_alphabet)}
                if not all(c in index for c in a+b):continue
                deltas=[index[x]-index[y] for x,y in zip(a,b)]
                pred=[sum(deltas[max(0,t-w+1):t+1])%83!=0 for t in range(end)]
                pred_bits=sum(1<<i for i,v in enumerate(pred) if v)
            else:
                edit_bits=sum(1<<i for i,v in enumerate(edits) if v)
                pred_bits=0
                for shift in range(w):pred_bits|=edit_bits<<shift
                pred_bits&=clip
            score=end-(pred_bits^target_bits).bit_count()
            examined+=1;exact+=score==end;length_hist[score]+=1
            if len(best)>=20 and score<=best[-1]['score_correct_mask_sites']:continue
            pred=[bool(pred_bits & (1<<i)) for i in range(end)]
            entry={'score_correct_mask_sites':score,'mask_sites':end,'plaintext_changed_sites':[i for i,e in enumerate(edits) if e],
                   'predicted_difference_mask':''.join('1' if x else '0' for x in pred),
                   'a':pa,'b':pb,'text_a':a,'text_b':b}
            if len(best)<20 or score>best[-1]['score_correct_mask_sites']:
                best.append(entry);best.sort(key=lambda z:(-z['score_correct_mask_sites'],len(z['plaintext_changed_sites']),z['text_a'],z['text_b']));best=best[:20]
    return {'w':w,'ratio':str(ratio),'mechanism':'linear_sum_mod83' if linear_alphabet else 'boolean_window_support',
            'alphabet':linear_alphabet,'pairs_examined':examined,'exact_early_mask_pairs':exact,
            'score_histogram':dict(sorted(length_hist.items())),'best':best}


def cancellation_search(selected=None):
    pools=load_pools(bool(selected));summary=[]
    bulk=(GEN/('SUPPLEMENT_CANCELLATION_SEARCH_DETAILS.jsonl' if selected else 'CANCELLATION_SEARCH_DETAILS.jsonl')).open('w',encoding='utf8',newline='\n')
    for pool in ['game:en','game:unlabelled','mod:en','mod:fi','reference:en','reference:fi','reference:la']:
        if pool not in pools:continue
        if selected and pool not in selected:continue
        rows=pools[pool];alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if pool.endswith(':fi') else '')+' '
        for mode in ['upper_space','upper_letters']:
            for all_offsets in ([False] if pool=='game:unlabelled' else [False,True]):
                use_rows=[r for r in rows if r['kind']=='document'] if all_offsets and pool.startswith('reference:') else rows
                candidates,textmap,need,aliases=make_candidates(use_rows,mode,Fraction(1),all_offsets)
                pairs=[pair_mask_search(candidates,textmap,Fraction(1),w,linear_alphabet=alphabet) for w in range(2,7)]
                config={'pool':pool,'mode':mode,'all_offsets':all_offsets,'ratio':'1','candidate_starts':len(candidates),'alphabet':alphabet}
                bulk.write(json.dumps({**config,'pair_masks':pairs},ensure_ascii=True)+'\n');bulk.flush()
                compact={**config,'pairs':[{k:v for k,v in p.items() if k not in ('best','score_histogram')} | {'best_score':p['best'][0]['score_correct_mask_sites'] if p['best'] else None} for p in pairs]}
                summary.append(compact);print(json.dumps(compact),flush=True)
    bulk.close();dump('SUPPLEMENT_CANCELLATION_TEXT_SEARCH.json' if selected else 'CANCELLATION_TEXT_SEARCH.json',{'created_utc':now(),'runs':summary,
        'model':'c[t]=k[t]+sum(p[t-j], j=0..w-1) mod83, fixed displayed EN27/FI30 alphabet and common position stream. Search equality masks only; no keystream, original key or Eye plaintext was fitted.',
        'scope':'Primary ratio one, widths2..6, same 49-site E1/W1 early mask and prose filter. Literal punctuated strings omitted because the authorized small alphabets do not contain them. Unsupported normalized letters reject a pair without position deletion.'})


def fractionated_search():
    """Necessary full-pair mask for one plaintext unit -> two output symbols.

    Entire output pairs, rather than individual components, are injective in
    the plaintext/window. Different letters may share either one component.
    The full 98-symbol E1/W1 comparison becomes49 output-pair equalities.
    """
    data=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    a=data['east1']['values'][1:99];b=data['west1']['values'][1:99]
    target=[a[i:i+2]!=b[i:i+2] for i in range(0,98,2)]
    pools=load_pools(True);summary=[]
    bulk=(GEN/'FRACTIONATED_SEARCH_DETAILS.jsonl').open('w',encoding='utf8',newline='\n')
    for pool in ['game:en','game:unlabelled','mod:en','mod:fi','reference:en','reference:fi','reference:la']:
        rows=pools.get(pool,[])
        for mode in MODES:
            for offsets in ([False] if pool=='game:unlabelled' else [False,True]):
                use=[r for r in rows if r['kind']=='document'] if offsets and pool.startswith('reference:') else rows
                candidates,textmap,need,aliases=make_candidates(use,mode,Fraction(1,2),offsets)
                tests=[pair_mask_search(candidates,textmap,Fraction(1),w,end=49,target_override=target,divergence_override=12) for w in range(1,7)]
                config={'pool':pool,'mode':mode,'all_offsets':offsets,'ratio':'1/2','ciphertext_symbols_compared':98,'output_pairs_compared':49,'candidate_starts':len(candidates)}
                bulk.write(json.dumps({**config,'pair_masks':tests},ensure_ascii=True)+'\n');bulk.flush()
                row={**config,'tests':[{k:v for k,v in t.items() if k not in ('best','score_histogram')} | {'best_score':t['best'][0]['score_correct_mask_sites'] if t['best'] else None} for t in tests]}
                summary.append(row);print(json.dumps(row),flush=True)
    bulk.close();dump('FRACTIONATED_TEXT_SEARCH.json',{'created_utc':now(),'runs':summary,'required_output_pair_difference_mask':target,
        'scope':'Full shorter E1/W1 comparison:98 ciphertext symbols ->49 plaintext units. Different plaintext units may coincide in one ciphertext component; equal output pairs imply equal input/window under the declared collision-free tuple rule. Widths1..6 count plaintext units.',
        'limits':'Necessary tuple-equality masks only; not a fitted encoder, all-nine witness or exclusion of arbitrary fractionating ciphers. Row pair scores count output PAIRS rather than individual ciphertext positions.'})


def kalevala_followup():
    source=ROOT/'data/reference_texts/kalevala_english_pg5186.txt';raw=source.read_bytes()
    text=normalize(raw.decode('utf-8-sig'),'upper_letters')
    data=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    fixed=[481277,576179];prefix=text[fixed[0]:fixed[0]+12]
    assert text[fixed[1]:fixed[1]+12]==prefix
    left=data['east1']['values'][1:];right=data['west1']['values'][1:]
    pair_score=sum((left[2*i:2*i+2]==right[2*i:2*i+2])==(text[fixed[0]+i]==text[fixed[1]+i]) for i in range(49))
    assert pair_score==49
    rows=[];seen=set()
    for record in load_pools()['reference:en']:
        if record['kind']!='document':continue
        normalized=normalize(record['text'],'upper_letters')
        if normalized in seen:continue
        seen.add(normalized);start=0
        while True:
            i=normalized.find(prefix,start)
            if i<0:break
            start=i+1
            if len(normalized)-i<59 or normalized[i+12] in {text[j+12] for j in fixed}:continue
            clip=normalized[i:i+59];orientations=[]
            for order in [fixed,fixed[::-1]]:
                cases=[]
                for name,index in zip(['east1','west1'],order):
                    c=data[name]['values'][1:];e=data['east2']['values'][1:];n=min(len(c),len(e))//2
                    expected=[c[2*t:2*t+2]==e[2*t:2*t+2] for t in range(n)]
                    actual=[text[index+t]==clip[t] for t in range(n)]
                    bad=[t for t,(a,b) in enumerate(zip(actual,expected)) if a!=b]
                    cases.append({'pair':[name,'east2'],'score':n-len(bad),'sites':n,'failed_units':bad})
                orientations.append({'east1_offset':order[0],'west1_offset':order[1],'cases':cases,'joint_pass':all(not c['failed_units'] for c in cases)})
            rows.append({'east2_source':record['path'],'east2_offset':i,'next_plain_unit':normalized[i+12],
                         'orientations':orientations,'any_joint_pass':any(o['joint_pass'] for o in orientations)})
    result={'created_utc':now(),'candidate':'Kalevala English upper_letters; one plaintext unit per two output symbols',
            'source_sha256':sha(raw),'fixed_pair_offsets':fixed,'shared_plain_prefix':prefix,'fixed_pair_full_output_pair_score':f'{pair_score}/49',
            'reference_english_documents_scanned':len(seen),'third_branch_candidates':len(rows),
            'joint_three_message_extensions':sum(r['any_joint_pass'] for r in rows),'east2_candidates':rows,
            'premise':'Common reset and a position-dependent injective whole-output-pair map of each plaintext unit. Whole tuple equality iff plaintext unit equality. Both E1/W1 orientations and every eligible E2 occurrence in the reference English document pool are checked.',
            'selection':'Exploratory follow-up selected after the full tuple screen; no new significance claim, numeric output fitting, cipher key fitting or gate credit.',
            'limits':'No arbitrary stateful/fractionating-family exclusion. The two starts cut the words PASSES and DISEASES; individual output components are unspecified.'}
    dump('KALEVALA_PAIR_FOLLOWUP.json',result);print(json.dumps(result))


def search(selected=None):
    pools=load_pools(bool(selected));summary=[];filename='SUPPLEMENT_SEARCH_DETAILS.jsonl' if selected else 'SEARCH_DETAILS.jsonl'
    bulk=(GEN/filename).open('w',encoding='utf8',newline='\n')
    for pool,rows in sorted(pools.items()):
        if selected and pool not in selected:continue
        for mode in MODES:
            for ratio in [Fraction(1),Fraction(2),Fraction(1,2)]:
                # Reference paragraphs/lines already permit starts; additionally
                # search every normalized character offset in full documents.
                for all_offsets in ([False,True] if pool.startswith('reference:') or pool in ('game:en','mod:fi','mod:en') else [False]):
                    use_rows=[r for r in rows if r['kind']=='document'] if all_offsets and pool.startswith('reference:') else rows
                    candidates,textmap,need,aliases=make_candidates(use_rows,mode,ratio,all_offsets)
                    tree=structural_tree(candidates,ratio,need)
                    config={'pool':pool,'mode':mode,'ratio':str(ratio),'all_offsets':all_offsets,
                            'input_records':len(use_rows),'deduplicated_texts':len(textmap),'candidate_starts':len(candidates),
                            'duplicate_text_values':aliases,'minimum_role_lengths':need}
                    # Each candidate skeleton is recorded, even if only partial.
                    pairs=[]
                    if pool.endswith((':en',':fi',':la',':fi_mod',':unlabelled')):
                        for w in [1,2,3,4,5,6]:pairs.append(pair_mask_search(candidates,textmap,ratio,w))
                    detail={**config,'tree':tree,'pair_masks':pairs}
                    bulk.write(json.dumps(detail,ensure_ascii=True)+'\n');bulk.flush()
                    row={**config,**{k:v for k,v in tree.items() if k not in ('root_skeletons','A_examples','D_examples')},
                         'best_pair_scores':[{k:v for k,v in p.items() if k not in ('best','score_histogram')} | {'best_score':p['best'][0]['score_correct_mask_sites'] if p['best'] else None} for p in pairs]}
                    summary.append(row)
                    print(json.dumps(row),flush=True)
    bulk.close();dump('SUPPLEMENT_TEXT_SEARCH.json' if selected else 'TEXT_SEARCH.json',{'created_utc':now(),'runs':summary,
        'normalizations':{'literal':'Semantic extracted string exactly, no case/spacing edit; source escapes/XML entities decoded.',
                          'upper_space':'Uppercase Unicode letters; all other characters become spaces, collapse/strip spaces.',
                          'upper_letters':'Uppercase Unicode letters only; all nonletters discarded; no accent transliteration.'},
        'ratios':'Plaintext characters per body ciphertext symbol. Fork depths scaled by floor. Ratio 2 and .5 are heuristic block framings, not injectivity claims.',
        'length_rule':'Each selected source suffix must be at least its assigned complete message length times ratio. Extra source suffix is allowed; no artificial concatenation of unrelated entries.',
        'candidate_rule':'At least 20 source characters, two alphabetic words and twelve letters. All-offset reference search uses complete documents; game English and mod English/Finnish additionally use every character start. Unlabelled code literals/comments use document/line/paragraph/sentence starts only, avoiding arbitrary indentation offsets.',
        'pair_score':'Correct predicted binary mask sites out of 49, including the prespecified 24-site shared prefix. Exact=49/49; this is an early profile test, not full-message validation. Compared spans need twelve letters, at least forty percent letters, and a prefix containing a letter; whitespace-only/indentation artifacts are not prose candidates.',
        'limits':'Template UI strings, code comments, wiki boilerplate and duplicate editions can fit structures without being authored plaintext. Source candidates and complete subtree witnesses stay ignored. No cipher verification or original-key fitting.'})


PUBLIC_PAIRS=[
 ('en_one_letter','the cat sleeps near the old tower while the keeper waits beside the blue gate.','the bat sleeps near the old tower while the keeper waits beside the blue gate.'),
 ('en_one_word','the wise keeper watches the blue gate while the northern wind rises over the mountain.','the wise keeper watches the gold gate while the northern wind rises over the mountain.'),
 ('en_more','the wise keeper watches the blue gate while the northern wind rises over the mountain.','the wise keeper watches the gold door while the southern rain falls upon the valley.'),
 ('fi_one_letter','tuo kala on veden alla ja vanha tietäjä katsoo veden pintaa hiljaa koko aamun ajan.','tuo pala on veden alla ja vanha tietäjä katsoo veden pintaa hiljaa koko aamun ajan.'),
 ('fi_one_word','vanha tietäjä katsoo veden pintaa ja odottaa auringonnousua korkean vuoren takaa.','vanha tietäjä katsoo lumen pintaa ja odottaa auringonnousua korkean vuoren takaa.'),
 ('fi_more','vanha tietäjä katsoo veden pintaa ja odottaa auringonnousua korkean vuoren takaa.','vanha tietäjä katsoo lumen pintaa ja kuulee kaukaisen laulun pimeän metsikön takaa.'),
 ('en_two_letters_eight_apart','at dawn by the gate the cat sat on the old wooden box and watched the keeper wait.','at dawn by the gate the bat sat in the old wooden box and watched the keeper wait.'),
 ('en_two_four_letter_words','the old keeper sees the wolf in fire and hears the distant keeper call at dawn.','the old keeper sees the deer in snow and hears the distant keeper call at dawn.'),
]


def sparse_encode(deck,base,read,pt):
    d=deck[:];out=[]
    hold=82
    for a in pt:
        p=read[a];d[hold],d[p]=d[p],d[hold]
        d=[d[q] for q in base];out.append(d[hold])
    return out


def stream_encode(pt,key,kind):
    out=[];cursor=0
    for t,a in enumerate(pt):
        if kind=='plain':c=(a+key[t])%83
        elif kind=='rank_skip':
            r=(a+key[t])%82;prev=out[-1] if out else 82
            c=r+int(r>=prev)
        else:
            while True:
                c=(a+key[cursor])%83;cursor+=1
                if not out or c!=out[-1]:break
        out.append(c)
    return out


def simulations():
    alphabet='abcdefghijklmnopqrstuvwxyzåäö '
    idx={a:i for i,a in enumerate(alphabet)}
    synthetic=[];seed=202610231135;trials=600
    for pair_id,(label,left,right) in enumerate(PUBLIC_PAIRS):
        a=[idx[c] for c in left if c in idx];b=[idx[c] for c in right if c in idx]
        n=min(len(a),len(b));a=a[:n];b=b[:n];first=lcp(a,b);edits=[x!=y for x,y in zip(a,b)]
        model_stats={}
        for kind in ['stream','rank_skip','cursor_skip','class_same','class_random','deck_general','deck_sparse']+[f'window_{w}' for w in range(2,7)]:
            matches=[];maxruns=[];exact_ideal=0;no_double=0;full_masks=Counter()
            for trial in range(trials):
                rng=random.Random(seed+pair_id*100000+trial)
                key=[rng.randrange(83) for _ in range(4*n+100)]
                if kind in ['stream','rank_skip','cursor_skip']:
                    mode='plain' if kind=='stream' else kind
                    x=stream_encode(a,key,mode);y=stream_encode(b,key,mode)
                elif kind.startswith('window_'):
                    w=int(kind.split('_')[1]);values={}
                    def enc(pt):
                        result=[]
                        for t in range(n):
                            token=(t,tuple(pt[max(0,t-w+1):t]))
                            # Given the previous w-1 plaintext units, current
                            # letters have distinct readouts: a decoder exists.
                            if token not in values:values[token]=rng.sample(range(83),len(alphabet))
                            result.append(values[token][pt[t]])
                        return result
                    x=enc(a);y=enc(b)
                elif kind=='deck_sparse':
                    deck=rng.sample(range(83),83);rest=rng.sample(range(82),82);base=rest+[82]
                    read=rng.sample(range(82),len(alphabet))
                    x=sparse_encode(deck,base,read,a);y=sparse_encode(deck,base,read,b)
                else:
                    if kind=='class_same':
                        # Union letters exchanged at the aligned edited sites;
                        # synthetic partition constructed for a semantic control,
                        # never used on actual text or treated as evidence.
                        parent=list(range(len(alphabet)))
                        def find(v):
                            while parent[v]!=v:v=parent[v]
                            return v
                        for u,v in zip(a,b):parent[find(u)]=find(v)
                        roots={r:i for i,r in enumerate(sorted({find(i) for i in range(len(alphabet))}))}
                        # Merge components into at most 3, retaining every union.
                        classes=[roots[find(i)]%3 for i in range(len(alphabet))]
                    elif kind=='class_random':classes=[rng.randrange(3) for _ in alphabet]
                    else:classes=list(range(len(alphabet)))
                    key2=make_key(83,classes,seed+pair_id*100000+trial)
                    x=class_encode(key2,a);y=class_encode(key2,b)
                eq=[u==v for u,v in zip(x,y)]
                matches.append(sum(eq[first+1:first+26]));maxruns.append(max([q-p for p,q in runs(eq,True,first+1)] or [0]))
                ideal=dilation(edits,int(kind.split('_')[1])) if kind.startswith('window_') else edits
                exact_ideal+=all(e != d for e,d in zip(eq,ideal))
                no_double+=all(u!=v for z in [x,y] for u,v in zip(z,z[1:]))
                full_masks[''.join('1' if z else '0' for z in eq[first:])]+=1
            model_stats[kind]={'trials':trials,'mean_equal_in_25_after_first_plaintext_difference':sum(matches)/trials,
                               'mean_longest_equal_run_in_suffix':sum(maxruns)/trials,'max_equal_run':max(maxruns),
                               'exact_ideal_support_trials':exact_ideal,'both_streams_without_doubles':no_double,
                               'most_common_masks':full_masks.most_common(2)}
        synthetic.append({'label':label,'left':left,'right':right,'normalization':'lowercase letters from the literal declared alphabet and SPACE; punctuation omitted',
                          'length_compared':n,'first_difference':first,'plaintext_difference_runs':runs(edits),
                          'models':model_stats})
    # Isolated-edit theorem: an ideal w-window mechanism changes w outputs but
    # need not have a lag-w output coincidence. Independent random tables make
    # c[t] and c[t+w] agree with probability 1/83 for EVERY w, including four.
    lag_control=[]
    for w in range(2,7):
        rng=random.Random(seed+w);total=hits=0
        for trial in range(2000):
            pt=[rng.randrange(30) for _ in range(120)]
            # Independent position/window lookup: each position is unique.
            ct=[rng.randrange(83) for _ in pt]
            total+=len(ct)-4;hits+=sum(ct[t]==ct[t+4] for t in range(len(ct)-4))
        lag_control.append({'w':w,'lag':4,'matches':hits,'comparisons':total,'expected':total/83})
    dump('SIMULATIONS.json',{'created_utc':now(),'seed':seed,'trials_per_pair_model':trials,'alphabet':alphabet,
                            'public_sentence_pairs':synthetic,'finite_window_lag4_controls':lag_control,
                            'limits':'Fixed illustrative sentences, random public keys/tables. Window tables are injective in the current letter given its context. Cursor-skip is an illustrative rejection encoder only; a unique decoder has not been established for that variant. Not natural-language prior probabilities or fitted likelihoods for Eye data. Constructed class_same partition is a positive semantic control only. No actual Eye keys or plaintext guesses.'})
    print(json.dumps({'sentence_pairs':len(synthetic),'trials':len(synthetic)*12*trials,'lag_controls':lag_control}))


def coincidence_null():
    """Exact observed prefix tree, shared nodes and no doubles; random labels.

    This controls dependent pair scores under a uniform mixing construction,
    not a null for all deck ciphers or natural plaintexts.
    """
    src=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    profile=load('PROFILES.json');pair_rows=profile['pairs']
    trie={};children=[[]];paths={}
    max_needed=max(r['common_prefix']+25 for r in pair_rows)
    for name in NAMES:
        prefix=();parent=0;path=[]
        for symbol in src[name]['values'][1:1+max_needed]:
            prefix=prefix+(symbol,)
            if prefix not in trie:
                trie[prefix]=len(children);children.append([]);children[parent].append(trie[prefix])
            parent=trie[prefix];path.append(parent)
        paths[name]=path
    selected=[];selected_excluded=[]
    for r in pair_rows:
        cells=[(paths[r['a']][i],paths[r['b']][i]) for i in range(r['common_prefix'],r['common_prefix']+25)]
        selected.extend(cells)
        if (r['a'],r['b']) not in [('east1','west1'),('east4','east5')]:selected_excluded.extend(cells)
    rng=random.Random(202610231236);trials=20000;hist=Counter();hist_excluded=Counter();maxrun=Counter()
    for trial in range(trials):
        labels=[0]*len(children)
        for parent,kids in enumerate(children):
            used=set()
            for child in kids:
                while True:
                    if parent:
                        v=rng.randrange(82);v+=v>=labels[parent]
                    else:v=rng.randrange(83)
                    if v not in used:break
                labels[child]=v;used.add(v)
        hist[sum(labels[a]==labels[b] for a,b in selected)]+=1
        hist_excluded[sum(labels[a]==labels[b] for a,b in selected_excluded)]+=1
    result={'created_utc':now(),'seed':202610231236,'trials':trials,'trie_nodes':len(children)-1,
            'all_pairs':{'observed':56,'comparisons':900,'null_mean':sum(k*v for k,v in hist.items())/trials,
                         'exceedances':sum(v for k,v in hist.items() if k>=56),'histogram':dict(sorted(hist.items()))},
            'exclude_entire_E1W1_E4E5':{'observed':28,'comparisons':850,'null_mean':sum(k*v for k,v in hist_excluded.items())/trials,
                         'exceedances':sum(v for k,v in hist_excluded.items() if k>=28),'histogram':dict(sorted(hist_excluded.items()))},
            'limits':'Uniform Markov no-double labels, distinct sibling labels, exact shared-prefix tree. Pair dependence is retained. Window/exclusions were selected historically and are exploratory, so add-one tails are diagnostic, not fresh selection-corrected discovery p-values. This is not a null for sparse or class-preserving deck updates.'}
    for key in ['all_pairs','exclude_entire_E1W1_E4E5']:
        result[key]['add_one_tail']=(result[key]['exceedances']+1)/(trials+1)
    dump('COINCIDENCE_NULL.json',result);print(json.dumps(result))


def discrepancy_checks():
    src=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    cases=[]
    for a,b,start,end in [('east1','west1',25,32),('east1','west1',33,49),('east1','west1',25,49),
                           ('east1','west1',33,98),('east4','east5',21,42),('east4','east5',21,27)]:
        f={};inv={};conflicts=[];mapping=[]
        for t in range(start,end):
            x=src[a]['values'][t+1];y=src[b]['values'][t+1]
            if x in f and f[x][0]!=y:conflicts.append({'direction':'forward','label':x,'old':f[x],'new':[y,t]})
            if y in inv and inv[y][0]!=x:conflicts.append({'direction':'inverse','label':y,'old':inv[y],'new':[x,t]})
            f[x]=(y,t);inv[y]=(x,t);mapping.append([t,x,y])
        moved={v for _,x,y in mapping if x!=y for v in (x,y)}
        cases.append({'a':a,'b':b,'span':[start,end],'partial_mapping':mapping,'bijection_conflicts':conflicts,
                      'nonfixed_label_support_lower_bound':len(moved),'fixed_discrepancy_possible':not conflicts,
                      'conditional_sparse_3cycle_prior_edit_lower_bound':math.ceil(len(moved)/3) if not conflicts else None})
    long_run=src['east1']['values'][37:50];distinct=len(set(long_run))
    dump('DISCREPANCY_CHECKS.json',{'created_utc':now(),'cases':cases,
        'long_equal_run_benchmark':{'body_span':[36,49],'positions':13,'distinct_labels':distinct,
            'iid_per_position_equality_probability':83**-13,
            'uniform_fixed_discrepancy_probability_for_prespecified_distinct_labels':1/math.prod(83-i for i in range(distinct)),
            'limits':'The latter assumes one uniform random label permutation independent of the prespecified visited labels. Repeated visits are dependent. Neither number is a calibrated likelihood for the actual deck/key/plaintext or historically selected window.'},
        'premise':'Both messages use identical plaintext actions throughout each named span, under a fixed read-site/right-permutation deck model. Common actions preserve the label discrepancy. This premise is not established by ciphertext alone.',
        'interpretation':'Conflicts reject only the named unchanged-plaintext span, not all deck ciphers. Sparse 3-cycle support can be checked only after fixing read/update timing; the site immediately after the differing read-before-update action may have a changed state.'})
    print(json.dumps(cases))


def inspect_candidates():
    pools=load_pools(True);lengths=roles_needed();normalized_cache={}
    lookup={tuple(row.get(k,'') for k in ['version','path','location','language','kind']):row['text']
            for rows in pools.values() for row in rows}
    def text_for(p,mode,length):
        key=tuple(p['source'].get(k,'') for k in ['version','path','location','language','kind'])
        if (key,mode) not in normalized_cache:normalized_cache[key,mode]=normalize(lookup[key],mode)
        return normalized_cache[key,mode][p['offset']:p['offset']+length]
    details=[]
    for name in ['SEARCH_DETAILS.jsonl','SUPPLEMENT_SEARCH_DETAILS.jsonl','CANCELLATION_SEARCH_DETAILS.jsonl','SUPPLEMENT_CANCELLATION_SEARCH_DETAILS.jsonl','FRACTIONATED_SEARCH_DETAILS.jsonl']:
        path=GEN/name
        if path.is_file():
            for line in path.open(encoding='utf8'):
                detail=json.loads(line);detail['source_detail_file']=name;details.append(detail)
    pair_views=[];root_views=[];config_rows=[]
    targets={pair:[x!=y for x,y in zip(json.loads((ROOT/'data/derived/messages.json').read_text())['messages'][pair[0]]['values'][1:1+end],
                                      json.loads((ROOT/'data/derived/messages.json').read_text())['messages'][pair[1]]['values'][1:1+end])]
             for pair,end in [(('east1','west1'),49),(('east4','east5'),42)]}
    root_file=(GEN/'SCORED_ROOT_REPRESENTATIVES.jsonl').open('w',encoding='utf8',newline='\n')
    for detail in details:
        config={k:detail[k] for k in ['pool','mode','ratio','all_offsets']}
        if 'tree' in detail:
            tree=detail['tree'];config_rows.append({**config,'exact_source_start_assignments':str(tree['exact_nine_source_start_assignments']),
                                                    'prefix_score':36,'root_prefix_groups':tree['root_prefix_group_combinations'],
                                                    'A_groups':tree['A_three_way_24_groups'],'D_groups':tree['D_three_way_20_groups']})
            ratio=Fraction(detail['ratio'])
            for root_example in tree['root_skeletons']:
                texts={n:text_for(p,detail['mode'],math.ceil(lengths[n]*ratio)) for n,p in root_example['example'].items()}
                scores=[]
                for w in range(1,7):
                    total=0
                    for (a,b),target in targets.items():
                        if ratio==1:edits=[x!=y for x,y in zip(texts[a][:len(target)],texts[b][:len(target)])]
                        elif ratio==2:edits=[texts[a][2*i:2*i+2]!=texts[b][2*i:2*i+2] for i in range(len(target))]
                        else:edits=[texts[a][i//2]!=texts[b][i//2] for i in range(len(target))]
                        total+=sum(x==y for x,y in zip(dilation(edits,w),target))
                    scores.append(total)
                view={**config,'prefix_score':36,'joint_early_mask_score_max':max(scores),'joint_early_mask_sites':91,
                      'joint_scores_w1_to_w6':scores,'example':root_example['example'],'texts':texts,
                      'letter_fraction':sum(c.isalpha() for text in texts.values() for c in text)/max(1,sum(map(len,texts.values())))}
                root_file.write(json.dumps(view,ensure_ascii=True)+'\n');root_views.append(view)
        for test in detail.get('pair_masks',[]):
            for pair in test['best']:
                pair_views.append({**config,'score_unit':'output_pairs' if detail['source_detail_file']=='FRACTIONATED_SEARCH_DETAILS.jsonl' else 'ciphertext_sites',
                                   'mechanism':test.get('mechanism','boolean_window_support'),'w':test['w'],
                                   **pair})
    root_file.close()
    # Mechanical ranking only orders reading; it does not authenticate text.
    pair_views.sort(key=lambda r:(-r['score_correct_mask_sites'],r['ratio']!='1',r['pool'],r['mode'],r['w']))
    roots=sorted((r for r in root_views if r['letter_fraction']>=0.4),key=lambda r:(r['ratio']!='1',-r['joint_early_mask_score_max'],-r['letter_fraction'],r['pool']))
    selected_pairs=[];seen=set()
    for pool in sorted({r['pool'] for r in pair_views}):
        view=next(r for r in pair_views if r['pool']==pool)
        key=(view['pool'],view['text_a'],view['text_b'])
        seen.add(key);selected_pairs.append(view)
    for view in pair_views:
        key=(view['pool'],view['text_a'],view['text_b'])
        if key in seen:continue
        seen.add(key);selected_pairs.append(view)
        if len(selected_pairs)>=35:break
    selected_roots=[];seen=set()
    for view in roots:
        group=(view['pool'],view['ratio'],view['mode'])
        if group in seen:continue
        seen.add(group);selected_roots.append(view)
        if len(selected_roots)>=8:break
    (GEN/'READING_VIEWS.json').write_text(json.dumps({'pairs':selected_pairs,'root_sets':selected_roots},ensure_ascii=True,indent=2)+'\n',encoding='utf8')
    dump('CANDIDATE_COUNTS.json',{'created_utc':now(),'configurations':config_rows,
         'counting':'Every source-start assignment in each row has exact prefix score36/36. Counts are factored, not enumerated; different normalizations/configurations overlap. All materialized representative root sets receive both detailed early-mask scores in the ignored scored JSONL.',
         'materialized_root_sets_scored':len(root_views),'selected_pair_views_for_reading':len(selected_pairs),'selected_root_set_views_for_reading':len(selected_roots)})
    print(json.dumps({'materialized_roots':len(root_views),'selected_pairs':len(selected_pairs),'selected_roots':len(selected_roots),
                      'top_pairs':[{'pool':r['pool'],'mode':r['mode'],'ratio':r['ratio'],'w':r['w'],'score':r['score_correct_mask_sites'],
                                    'a':r['text_a'],'b':r['text_b'],'a_source':r['a'],'b_source':r['b']} for r in selected_pairs],
                      'root_sets':selected_roots},ensure_ascii=True))


def summary():
    primary=load('TEXT_SEARCH.json')['runs'];supp=load('SUPPLEMENT_TEXT_SEARCH.json')['runs']
    key=lambda r:tuple(r[k] for k in ['pool','mode','ratio','all_offsets'])
    effective={key(r):r for r in primary}
    effective.update({key(r):r for r in supp})
    configs=list(effective.values())
    tree_groups=defaultdict(lambda:{'configs':0,'positive_configs':0,'source_start_assignments':0})
    for r in configs:
        group=tree_groups[r['pool']+':ratio'+r['ratio']]
        group['configs']+=1;group['positive_configs']+=r['exact_nine_source_start_assignments']>0
        group['source_start_assignments']+=r['exact_nine_source_start_assignments']
    for group in tree_groups.values():group['source_start_assignments']=str(group['source_start_assignments'])
    hits=[]
    for r in configs:
        for t in r['best_pair_scores']:
            if t['exact_early_mask_pairs']:hits.append({k:r[k] for k in ['pool','mode','ratio','all_offsets']} | {'w':t['w'],'exact_early_pairs':t['exact_early_mask_pairs']})
    linear=load('CANCELLATION_TEXT_SEARCH.json')['runs'];lin_sup=load('SUPPLEMENT_CANCELLATION_TEXT_SEARCH.json')['runs']
    linear_effective={(r['pool'],r['mode'],r['all_offsets']):r for r in linear}
    linear_effective.update({(r['pool'],r['mode'],r['all_offsets']):r for r in lin_sup})
    fraction=load('FRACTIONATED_TEXT_SEARCH.json')['runs']
    result={'created_utc':now(),'baseline_commit':'fb442bb','primary_configs':len(primary),'supplement_configs':len(supp),'effective_configs':len(configs),
            'candidate_starts_across_effective_configs':sum(r['candidate_starts'] for r in configs),
            'tree_assignments_by_pool_ratio':dict(tree_groups),'exact_early_pair_hits':hits,
            'primary_ratio1_exact_early_pairs':sum(t['exact_early_mask_pairs'] for r in configs if r['ratio']=='1' for t in r['best_pair_scores']),
            'support_window_pair_comparisons':sum(t['pairs_examined'] for r in configs for t in r['best_pair_scores']),
            'linear_configs':len(linear_effective),'linear_pair_comparisons':sum(t['pairs_examined'] for r in linear_effective.values() for t in r['pairs']),
            'linear_exact_early_pairs':sum(t['exact_early_mask_pairs'] for r in linear_effective.values() for t in r['pairs']),
            'two_output_configs':len(fraction),'two_output_pair_comparisons':sum(t['pairs_examined'] for r in fraction for t in r['tests']),
            'two_output_exact_full_pairs':sum(t['exact_early_mask_pairs'] for r in fraction for t in r['tests']),
            'coarse_kalevala_pair_followup':{k:load('KALEVALA_PAIR_FOLLOWUP.json')[k] for k in ['third_branch_candidates','joint_three_message_extensions','reference_english_documents_scanned']} if (OUT/'KALEVALA_PAIR_FOLLOWUP.json').is_file() else None,
            'synthetic_pair_model_trials':57600,'unknown_key_fits':0,'original_key_gate_credit':0,'actual_cipher_decryptions':0,
            'limits':'Counts across normalization, offsets, widths and pools overlap and are executed comparisons, not independent hypotheses. Effective configs replace primary unlabelled/CJK rows with their supplemental rerun. Prefix-only combinations are factored counts, not individually read sets.'}
    dump('SUMMARY.json',result);print(json.dumps(result))


def manifest():
    paths=[p for p in GEN.rglob('*') if p.is_file() and p.name!='FILE_MANIFEST.jsonl' and p.suffix not in ('.log','.err')]
    files=[]
    for p in sorted(paths):
        with p.open('rb') as f:hash_value=hashlib.file_digest(f,'sha256').hexdigest()
        files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hash_value})
    full=GEN/'FILE_MANIFEST.jsonl'
    full.write_text(''.join(json.dumps(r,ensure_ascii=True)+'\n' for r in files),encoding='utf8')
    dump('MANIFEST.json',{'created_utc':now(),'python':sys.version,'script_sha256':sha(Path(__file__).read_bytes()),
                          'imported_script_hashes':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in ['class_xgak.py','historical_wak_source.py']},
                          'dependencies':'Python 3.12 standard library; existing historical_wak_source.read_index and class_xgak.make_key/encode',
                          'regeneration':[f'python scripts/divergence_text_hunt.py {phase}' for phase in ['profiles','extract','validate','search','simulations','coincidence_null','discrepancy_checks','cancellation_search','supplement','search --pools game:unlabelled game:jp game:zh-cn game:ko','cancellation_search --pools game:unlabelled','fractionated_search','kalevala_followup','inspect_candidates','summary','manifest']],
                          'seeds':{'simulation':202610231135,'coincidence_null':202610231236},
                          'generated_files':len(files),'generated_total_bytes':sum(x['bytes'] for x in files),
                          'omissions':'Incidental stdout/stderr .log/.err files are not canonical artifacts or hash targets. The full file manifest omits itself to avoid a hash cycle.',
                          'bulk_and_administrative_files':[x for x in files if '/extracted/' not in x['path']],
                          'full_file_manifest':{'path':full.relative_to(ROOT).as_posix(),'bytes':full.stat().st_size,'sha256':sha(full.read_bytes())}})
    print(json.dumps({'generated_files':len(files),'bytes':sum(x['bytes'] for x in files)}))


def validate():
    brute_checks=0
    for n in range(1,9):
        for mask in itertools.product([False,True],repeat=n):
            for w in range(1,7):
                brute=None
                for edits in itertools.product([0,1],repeat=n):
                    active=dilation(edits,w)
                    if any(d and not a for d,a in zip(mask,active)):continue
                    cost=(sum(a and not d for d,a in zip(mask,active)),sum(edits))
                    if brute is None or cost<brute:brute=cost
                got=inverse_window(mask,w)
                assert brute==(got['minimum_equal_output_collisions'],got['minimum_edits_at_that_collision_bound'])
                brute_checks+=1
    cancellation_checks=0
    for n in range(1,7):
        for w in range(1,7):
            costs={}
            for delta in itertools.product([-1,0,1],repeat=n):
                pattern=tuple(sum(delta[max(0,t-w+1):t+1])!=0 for t in range(n))
                cost=sum(d!=0 for d in delta)
                costs[pattern]=min(cost,costs.get(pattern,n+1))
            for mask in itertools.product([False,True],repeat=n):
                result=cancellation_window(list(mask),w)
                assert result['possible']==(mask in costs)
                if result['possible']:assert result['minimum_nonzero_binary_input_differences']==costs[mask]
                cancellation_checks+=1
    prefixes={n:'AB'+('X' if n in ('east1','west1','east2') else 'Y') for n in NAMES}
    for n in NAMES:
        if n in ('east1','west1','east2'):
            prefixes[n]=prefixes[n].ljust(24,'a')+{'east1':'b','west1':'c','east2':'d'}[n]
        else:
            prefixes[n]=prefixes[n].ljust(5,'e')+('f' if n=='west2' else 'g' if n=='west3' else 'h')
            if n not in ('west2','west3'):
                prefixes[n]=prefixes[n].ljust(9,'i')+('j' if n=='east3' else 'k')
                if n!='east3':prefixes[n]=prefixes[n].ljust(20,'l')+{'east4':'m','west4':'n','east5':'o'}[n]
        prefixes[n]=prefixes[n].ljust(150,'z')
    candidates=[{'prefix':text[:25],'remaining':len(text),'text_id':i,'offset':0,'source':{'fixture_role':n}} for i,(n,text) in enumerate(prefixes.items())]
    result=structural_tree(candidates,Fraction(1),{n:1 for n in NAMES})
    assert result['exact_nine_source_start_assignments']==72,result
    expected={(r['a'],r['b']):r['common_prefix'] for r in load('PROFILES.json')['pairs']}
    example=result['root_skeletons'][0]['example']
    text_lookup={p['text_id']:text for p,text in zip(candidates,prefixes.values())}
    for a,b in itertools.combinations(NAMES,2):
        assert lcp(text_lookup[example[a]['text_id']],text_lookup[example[b]['text_id']])==expected[a,b]
    negative=structural_tree(candidates[:-1],Fraction(1),{n:1 for n in NAMES})
    assert negative['exact_nine_source_start_assignments']==0
    too_long=structural_tree(candidates,Fraction(1),{n:151 for n in NAMES})
    assert too_long['exact_nine_source_start_assignments']==0
    planted_a='A'*49;planted_b=list(planted_a);planted_b[24]='B';planted_b[32]='C';planted_b=''.join(planted_b)
    fake=[{'prefix':x[:25],'remaining':49,'text_id':i,'offset':0,'source':{}} for i,x in enumerate([planted_a,planted_b])]
    pair=pair_mask_search(fake,{0:planted_a,1:planted_b},Fraction(1),4)
    assert pair['exact_early_mask_pairs']==1
    dump('VALIDATION.json',{'created_utc':now(),'inverse_dp_exhaustive_binary_masks':brute_checks,'maximum_mask_length':8,
                            'cancellation_dp_exhaustive_masks':cancellation_checks,'cancellation_maximum_mask_length':6,
                            'widths':list(range(1,7)),'tree_fixture_assignments':72,'all_36_expected_lcps_checked':True,
                            'missing_leaf_and_insufficient_length_negative_controls':2,'planted_E1W1_window4_pair':True,
                            'limits':'Algorithm checks only; no unknown-original-key recovery or gate credit.'})
    print(json.dumps({'brute_dp_checks':brute_checks,'tree_assignments':72,'negative_controls':2,'pair_mask_control':True}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('phase',choices=['profiles','extract','search','simulations','manifest','validate','coincidence_null','discrepancy_checks','cancellation_search','supplement','inspect_candidates','fractionated_search','summary','kalevala_followup'])
    parser.add_argument('--pools',nargs='*');args=parser.parse_args()
    if args.phase in ('search','cancellation_search'):globals()[args.phase](args.pools)
    else:globals()[args.phase]()
