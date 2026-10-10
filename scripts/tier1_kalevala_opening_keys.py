"""Kalevala runo-opening literal keys, reused fixed autokey/deck families.

--prepare validates the two pinned books and writes a complete opening-line and
opening-word key packet without Eye access. --run requires integrated helpers.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import gzip
import itertools
import math
import string
import json
from pathlib import Path
import re
import time
import unicodedata

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK=Path(__file__).resolve().parents[1]
OUT=WORK/'results/tier1_kalevala_opening_keys_20261010'
BOOKS=[
 dict(edition='finnish_pg7000',path=ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt',
      bytes=658382,sha256='23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
 dict(edition='english_pg5186',path=ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
      bytes=870311,sha256='e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017')]
MANIFEST=ROOT/'data/reference_texts/kalevala_manifest.json'
PRIORS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
WORD_RE=re.compile(r"[A-Za-z\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6]+(?:['\u2019-][A-Za-z\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6]+)*")
UNKNOWN='\ufffd'
ALPHABET30='ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6'
SIGNED_PALETTE=list(range(1,16))+list(range(68,83))
SIGNED_PATH=WORK/'scripts/tier1_signed_keyword_autokey.py'
PRINTABLE_PATH=WORK/'scripts/tier1_printable_keyword_autokey.py'
AUTOKEY_PATH=WORK/'scripts/tier1_keyword_autokey.py'
DECK30_PATH=ROOT/'scripts/tier1_keyword_deck.py'
DECK82_PATH=ROOT/'scripts/tier1_printable_keyword_deck.py'


def sha(data):return hashlib.sha256(data).hexdigest()


def receipt(path):
 data=path.read_bytes();return dict(path=str(path),bytes=len(data),sha256=sha(data))


def write(path,value,compact=False):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(value,ensure_ascii=False,indent=None if compact else 2,
                           separators=(',',':') if compact else None)+'\n',encoding='utf-8',newline='\n')


def normalize(literal):
 return ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',literal).upper()).split())


def roman_value(text):
 values={'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
 return sum(-values[c] if i+1<len(text) and values[c]<values[text[i+1]] else values[c]
            for i,c in enumerate(text))


def openings(raw,edition):
 # All byte offsets refer to original pinned bytes, including CRLF/indentation.
 lines=[];offset=0
 for index,chunk in enumerate(raw.splitlines(keepends=True)):
  line=chunk.decode('utf-8').rstrip('\r\n')
  if index==0:line=line.lstrip('\ufeff')
  lines.append(dict(line=index+1,byte_offset=offset,text=line));offset+=len(chunk)
 assert offset==len(raw)
 start=next(i for i,x in enumerate(lines) if x['text'].startswith('*** START OF '))
 end=max(i for i,x in enumerate(lines) if x['text'].startswith('*** END OF '))
 heads=[];toc=0
 for i in range(start+1,end):
  text=lines[i]['text']
  if edition=='english_pg5186':
   body=re.fullmatch(r'\s*RUNE ([IVXLCDM]+)\.\s*',text)
   if body:heads.append((i,roman_value(body[1])))
   elif re.match(r'\s*RUNE [IVXLCDM]+\.\s+\S',text):toc+=1
  else:
   body=re.fullmatch(r'\s*([A-Za-z\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6]+) runo\s*',text)
   if body:heads.append((i,len(heads)+1))
 assert len(heads)==50
 assert [number for _,number in heads]==list(range(1,51))
 if edition=='finnish_pg7000':
  assert lines[heads[0][0]]['text'].strip()=='Ensimm\u00e4inen runo'
  assert lines[heads[-1][0]]['text'].strip()=='Viideskymmenes runo'
 else:assert toc==50
 selected=[]
 for j,(i,number) in enumerate(heads):
  stop=heads[j+1][0] if j+1<len(heads) else end
  position=i+1
  while not lines[position]['text'].strip():position+=1
  title=None
  if edition=='english_pg5186':
   title=lines[position]['text'].strip()
   assert title.upper()==title and any(c.isalpha() for c in title)
   position+=1
   assert not lines[position]['text'].strip()
   while not lines[position]['text'].strip():position+=1
  assert position<stop
  opening=lines[position]
  assert opening['text'].strip()
  selected.append(dict(edition=edition,runo=number,heading=lines[i]['text'].strip(),
                       heading_line=lines[i]['line'],heading_byte_offset=lines[i]['byte_offset'],
                       title=title,verse_line=opening['line'],verse_byte_offset=opening['byte_offset'],
                       raw_verse_line=opening['text'],literal=opening['text'].strip()))
 return selected,dict(body_headings=len(heads),excluded_contents_entries=toc,
                      start_envelope_line=lines[start]['line'],end_envelope_line=lines[end]['line'])


def parser_fixtures():
 # Miniature headings prove that title/TOC text is distinct, without source fitting.
 assert re.fullmatch(r'\s*RUNE ([IVXLCDM]+)\.\s*','RUNE I.')
 assert not re.fullmatch(r'\s*RUNE ([IVXLCDM]+)\.\s*',' RUNE I. Birth of Wainamoinen')
 assert not re.fullmatch(r'\s*([A-Za-z\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6]+) runo\s*',"niin miks' ei runo v\u00e4syisi,")
 assert [roman_value(s) for s in ['I','IV','IX','XIX','XLIX','L']]==[1,4,9,19,49,50]
 assert normalize('  kolmisilma\u0308\n ja ')=='KOLMISILM\u00c4 JA'
 # Internal apostrophes/hyphens are retained; dangling punctuation is excluded.
 assert WORD_RE.findall("O\u2019er sea-foam, mie' minun.")==['O\u2019er','sea-foam','mie','minun']
 return dict(status='PASS',TOC_vs_body=True,roman_identifiers=True,Finnish_verse_not_heading=True,
             NFC_normalization=True,explicit_word_token_rule=True)


def prepare():
 prior_receipts={name:receipt(ROOT/name) for name in PRIORS}
 prior_text={name:(ROOT/name).read_text('utf-8') for name in PRIORS}
 assert 'keyword' in prior_text['notes/SOLVE_GOAL.md'].lower()
 json.loads(prior_text['data/research-map.json'])
 fixtures=parser_fixtures()
 manifest=json.loads(MANIFEST.read_text('utf-8'))
 manifest_by_path={x['path']:x for x in manifest}
 keys=[];by_normal={};all_openings=[];books={}
 def add(literal,origin):
  norm=normalize(literal)
  assert norm
  if norm not in by_normal:
   by_normal[norm]=len(keys)
   keys.append(dict(id=f'KV{len(keys)+1:04d}',literal=literal,normalized=norm,
                    normalized_utf8_sha256=sha(norm.encode('utf-8')),literal_aliases=[],origins=[]))
  key=keys[by_normal[norm]]
  if literal not in key['literal_aliases']:key['literal_aliases'].append(literal)
  if origin not in key['origins']:key['origins'].append(origin)
  return key['id']
 for book in BOOKS:
  raw=book['path'].read_bytes();assert len(raw)==book['bytes'] and sha(raw)==book['sha256']
  source=manifest_by_path[book['path'].relative_to(ROOT).as_posix()]
  assert source['sha256']==sha(raw) and source['size_bytes']==len(raw)
  lines,counts=openings(raw,book['edition']);books[book['edition']]=dict(source=source,receipt=receipt(book['path']),**counts)
  for opening in lines:
   base={k:v for k,v in opening.items() if k not in ['literal','raw_verse_line','title']}
   base.update(source_sha256=sha(raw),source_path=str(book['path']))
   opening['key_id']=add(opening['literal'],dict(kind='complete_runo_opening_line',**base))
   for token_index,m in enumerate(WORD_RE.finditer(opening['raw_verse_line'])):
    # Exact bytes of each word token, not reconstructed normalized text.
    token_offset=opening['verse_byte_offset']+len(opening['raw_verse_line'][:m.start()].encode('utf-8'))
    token=m[0];assert raw[token_offset:token_offset+len(token.encode('utf-8'))]==token.encode('utf-8')
    add(token,dict(kind='distinct_word_of_opening_lines',word_index=token_index,
                   word_char_span=[m.start(),m.end()],word_byte_offset=token_offset,**base))
   all_openings.append(opening)
 assert len(all_openings)==100
 origin_counts=Counter(origin['kind'] for key in keys for origin in key['origins'])
 packet=dict(schema='Kalevala_complete_runo_opening_keyword_packet_v1',date='2026-10-10',
             normalization='NFC uppercase NFC; whitespace collapsed. Preserve accents, punctuation, case-derived Unicode and internal word apostrophes/hyphens; no transliteration.',
             selection='Every genuine numbered runo first nonempty verse line after body heading/title, and every word token of those lines, from both pinned editions. Contents/front matter excluded; complete source-defined pool, not arbitrary plaintext windows.',
             word_token_pattern=WORD_RE.pattern,books=books,openings=all_openings,
             opening_line_origins=origin_counts['complete_runo_opening_line'],
             opening_word_origins=origin_counts['distinct_word_of_opening_lines'],
             unique_normalized_keys=len(keys),keys=keys,source_selected_by_Eyes=False)
 target=OUT/'generated/KEYS.json';write(target,packet,True)
 inputs=dict(tier=1,family='Kalevala opening-derived literal keys in existing signed-autokey/fixed-insertion deck families',
             phase='Complete source-defined key pool prepared before Eye access.',
             prior_receipts=prior_receipts,source_manifest=receipt(MANIFEST),source_books=books,
             exact_read_allowlist=[str(ROOT/name) for name in PRIORS]+[str(MANIFEST)]+[str(book['path']) for book in BOOKS]+
                                 [str(SIGNED_PATH),str(PRINTABLE_PATH),str(AUTOKEY_PATH),str(DECK30_PATH),str(DECK82_PATH),str(ROOT/'data/derived/messages.json')],
             duplicate_check='Prior stationary Kalevala plaintext-window exclusion is a different hypothesis. Earlier keyword packet contains game/tablet strings and eight names, not this complete runo-opening pool. No altered cipher settings or key fit.',
             parser_fixtures=fixtures,packet=receipt(target),script=receipt(Path(__file__)),
             dependencies=['Python3.12 standard library'],regeneration='python scripts/tier1_kalevala_opening_keys.py --prepare then --run',
             generated_manifest={'generated/KEYS.json':receipt(target)})
 write(OUT/'INPUTS.json',inputs)
 print(json.dumps(dict(packet=str(target),keys=len(keys),opening_lines=100,origins=origin_counts,
                       chapter_counts={k:v['body_headings'] for k,v in books.items()},sha256=receipt(target)['sha256'],bytes=receipt(target)['bytes']),ensure_ascii=True),flush=True)
 return packet




def guarded(path, functions, assignments=()):
 """Compile only exact named local definitions and constant expressions; no mains."""
 source=path.read_text('utf-8-sig'); tree=ast.parse(source)
 nodes=[];found=set()
 for node in tree.body:
  if isinstance(node,ast.FunctionDef) and node.name in functions:
   nodes.append(node);found.add(node.name)
  elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in assignments for t in node.targets):
   assert all(isinstance(t,ast.Name) and t.id in assignments for t in node.targets)
   nodes.append(node)
 assert found==set(functions),(path,found,set(functions))
 namespace=dict(Counter=Counter,re=re,unicodedata=unicodedata,itertools=itertools,string=string,UNKNOWN=UNKNOWN)
 exec(compile(ast.Module(nodes,type_ignores=[]),str(path)+' [guarded definitions]','exec'),namespace)
 selected='\n\n'.join(ast.get_source_segment(source,n) for n in nodes)
 return namespace,dict(**receipt(path),guarded_functions=list(functions),guarded_constants=list(assignments),
                       guarded_definition_utf8_sha256=sha(selected.encode('utf-8')),original_main_executed=False)


def load_helpers():
 base,bpin=guarded(AUTOKEY_PATH,['alphabet','invert','decrypt','encrypt'])
 signed,spin=guarded(SIGNED_PATH,['letter_order','show','longest','fixtures'],['INVENTORY','PALETTE','ALLOWED','KINDS','ORDERS'])
 aprobe,apin=guarded(PRINTABLE_PATH,['probe'],['EN_WORDS','FI_WORDS','EN_BIGRAMS','FI_BIGRAMS','WORDS','BIGRAMS','TOKEN_RE'])
 d30,d30pin=guarded(DECK30_PATH,['normalized_keyword','initial_deck','plaintext_order','permitted_rank','encrypt','decrypt','settings','setting_name','fixtures','verify_messages'],['ALPHABET','DISTANCES','DISTANCE_TO_POSITION'])
 d82,d82pin=guarded(DECK82_PATH,['plaintext_order','encrypt','decrypt','probe','settings','setting_name','fixtures'],['PUNCTUATION','INVENTORY','CANONICAL','PROBES','WORD_RE'])
 assert d82pin['sha256']=='5923919a12215133857f96c7ca77b84a366528b9e7a289e2fccbad4fe19e3d0c'
 assert d30pin['sha256']=='dafb4551d1746e7c2e867855a4408b57c4ed77a0cefa32b7135ae8a40937953b'
 assert apin['sha256']=='a301a99f96d0ede101dcce4503f358af5cd76aff0aef2e2627cb116508f0d0c9'
 return dict(base=base,signed=signed,aprobe=aprobe,d30=d30,d82=d82),dict(base=bpin,signed=spin,autokey_diagnostic=apin,deck30=d30pin,deck82=d82pin)


def helper_receipts():
 paths=[]
 for name in ['tier1_keyword_autokey','tier1_signed_keyword_autokey','tier1_printable_keyword_autokey']:
  paths.extend(WORK/f'results/{name}_20261010/{kind}.json' for kind in ['INPUTS','RESULT'])
 for name in ['tier1_keyword_deck','tier1_printable_keyword_deck']:
  paths.extend(ROOT/f'results/{name}_20261010/{kind}.json' for kind in ['INPUTS','RESULT'])
 receipts={str(p):receipt(p) for p in paths}
 correction=json.loads((ROOT/'results/tier1_printable_keyword_deck_20261010/INPUTS.json').read_text('utf-8-sig'))['post_run_documentation_coverage_correction']
 return receipts,correction


def known_fixtures(packet,h):
 reports=dict(signed30=h['signed']['fixtures'](packet,h['base']),
              deck30=h['d30']['fixtures'](),
              deck82=h['d82']['fixtures'](normalize,h['d30']['initial_deck']))
 assert h['signed']['PALETTE']==SIGNED_PALETTE and h['signed']['INVENTORY']==ALPHABET30
 assert h['d30']['ALPHABET']==ALPHABET30
 assert normalize(packet['keys'][0]['literal'])==packet['keys'][0]['normalized']
 # UNKNOWN display is only a glyph change from the original signed helper's '?'.
 order=h['signed']['letter_order']('NOITA','alphabetic')
 assert ''.join(dict(zip(SIGNED_PALETTE,order)).get(v,UNKNOWN) for v in [0,1,67,82])==UNKNOWN+'A'+UNKNOWN+'\u00d6'
 assert h['aprobe']['probe']('the ja')['word_tokens']==2
 assert h['aprobe']['probe']('T'+UNKNOWN+'HE')['word_tokens']==0
 assert h['d82']['probe']('JA ON EI SE')['Finnish']['word_hits']==4
 reports['local_diagnostic_and_UNKNOWN_display']=dict(status='PASS',all_slots_retained=True,no_extra_cipher_rules=True)
 return reports


def signed_settings():
 return [dict(construction=c,order=o,primer=p,sign=sign,frame=frame)
         for c in ['numeric_mixed','stable_columnar'] for o in ['alphabetic','keyword_mixed']
         for p in ['zero','first','last'] for sign in [1,-1] for frame in ['full','body16']]


def signed_case(entry,setting,frames,h):
 key=entry['normalized'];base=h['base']; sigma=base['alphabet'](key,setting['construction']);rank=base['invert'](sigma)
 order=h['signed']['letter_order'](key,setting['order']);table=dict(zip(SIGNED_PALETTE,order))
 primer={'zero':0,'first':ord(key[0])%83,'last':ord(key[-1])%83}[setting['primer']]
 decoded={};diagnostics={};unknown=validframes=maxrun=0
 for name,cards in frames[setting['frame']].items():
  values=base['decrypt'](cards,rank,primer,setting['sign'])
  assert base['encrypt'](values,sigma,primer,setting['sign'])==cards
  text=''.join(table.get(v,UNKNOWN) for v in values);invalid=[i for i,v in enumerate(values) if v not in table]
  assert len(text)==len(cards) and text.count(UNKNOWN)==len(invalid)
  fullvalid=bool(cards) and not invalid
  if fullvalid:
   encode=dict(zip(order,SIGNED_PALETTE))
   assert base['encrypt']([encode[c] for c in text],sigma,primer,setting['sign'])==cards
  longest,_=h['signed']['longest'](values);maxrun=max(maxrun,longest)
  unknown+=len(invalid);validframes+=fullvalid
  diagnostics[name]=h['aprobe']['probe'](text)
  decoded[name]=dict(plaintext=text,slots=len(cards),UNKNOWN=len(invalid),UNKNOWN_positions=invalid,
                     all_valid=fullvalid,exact_numerical_reencryption=True,exact_plaintext_reencryption=True if fullvalid else None)
 slots=sum(x['slots'] for x in decoded.values());score=sum(x['points'] for x in diagnostics.values())/max(1,slots)
 return dict(family='signed30_autokey',key_id=entry['id'],key=key,inventory=30,setting=setting,
             slots=slots,UNKNOWN=unknown,all_valid_messages=validframes,nine_message_all_valid=validframes==9,
             longest_valid_run=maxrun,diagnostic_score=score,
             diagnostic_word_hits=sum(x['word_tokens'] for x in diagnostics.values()),
             diagnostic_bigram_hits=sum(x['bigrams'] for x in diagnostics.values()),
             exact_numerical_reencryption=True,decoded=decoded,diagnostics=diagnostics)


def deck_case(entry,setting,inventory,frames,h):
 key=entry['normalized'];d=h['d30'] if inventory==30 else h['d82']
 initial=h['d30']['initial_deck'](key,setting['deck']);order=d['plaintext_order'](key,setting['rank_order'] if inventory==30 else setting['order'])
 decoded={};diagnostics={};unknown=validframes=maxrun=0
 for name,cards in frames[setting['frame']].items():
  result=d['decrypt'](cards,initial,order,setting['depth'])
  text=result['plaintext_with_UNKNOWN'] if inventory==30 else result['plaintext']
  invalid=result['invalid_positions_and_ranks'];unknown+=len(invalid);validframes+=result['all_valid']
  assert len(text)==len(cards) and text.count(UNKNOWN)==len(invalid)
  # Replay every numerical rank, including the recorded literal UNKNOWN update.
  if inventory==30:ranks=result['observed_ranks']
  else:
   invalid_ranks={x['index']:x['observed_rank'] for x in invalid}
   char_distance={c:i+1 for i,c in enumerate(order)}
   ranks=[invalid_ranks[i] if c==UNKNOWN else char_distance[c] if setting['depth']==0 else 82-char_distance[c] for i,c in enumerate(text)]
  replay=[];current=initial[:]
  for observed in ranks:
   card=current.pop(observed);replay.append(card);current.insert(setting['depth'],card)
  assert replay==cards
  run=0
  for c in text:
   run=run+1 if c!=UNKNOWN else 0;maxrun=max(maxrun,run)
  diagnostics[name]=h['d82']['probe'](text)
  decoded[name]=dict(plaintext=text,slots=len(cards),UNKNOWN=len(invalid),UNKNOWN_positions=[x['index'] for x in invalid],
                     all_valid=result['all_valid'],exact_numerical_reencryption=True,
                     exact_plaintext_reencryption=result['exact_reencryption'])
 scores={language:sum(x[language]['diagnostic'] for x in diagnostics.values())/9 for language in ['English','Finnish']}
 language=max(scores,key=scores.get);score=scores[language]
 return dict(family='fixed_insertion83_deck',key_id=entry['id'],key=key,inventory=inventory,setting=setting,
             slots=sum(x['slots'] for x in decoded.values()),UNKNOWN=unknown,all_valid_messages=validframes,
             nine_message_all_valid=validframes==9,longest_valid_run=maxrun,diagnostic_score=score,diagnostic_language=language,
             diagnostic_word_hits=sum(x[language]['word_hits'] for x in diagnostics.values()),
             diagnostic_bigram_hits=sum(x[language]['bigram_hits'] for x in diagnostics.values()),
             exact_numerical_reencryption=True,decoded=decoded,diagnostics=diagnostics)


def compact_case(case):
 return {k:v for k,v in case.items() if k not in ['decoded','diagnostics']}


def case_id(case):
 return case['family']+':'+case['key_id']+':'+str(case['inventory'])+':'+'.'.join(str(v) for v in case['setting'].values())


def keep_top(top,case):
 top.append(case)
 top.sort(key=lambda c:(-c['diagnostic_score'],case_id(c)))
 del top[12:]


def fixed_selection(case,opening_ids):
 if case['key_id'] not in opening_ids:return False
 s=case['setting']
 if case['family']=='signed30_autokey':
  return s==dict(construction='numeric_mixed',order='alphabetic',primer='zero',sign=1,frame='full')
 return s['deck']=='numericmix' and s.get('rank_order',s.get('order')) in ['alphabetic','canonical'] and s['depth']==0 and s['frame']=='full'


def regenerate_command():
 return 'python scripts/tier1_kalevala_opening_keys.py --prepare --run --keys results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json --reproduce-executed-menu --repair-completed-receipt'


def rows_write(packet,aggregates,selected,inspection=None):
 audit_path=OUT/'generated/DUPLICATE_AUDIT.json'
 prior={x['source_key_id']:x for x in json.loads(audit_path.read_text('utf-8'))['keys']} if audit_path.exists() else {}
 coverage=Counter((c['family'],c['key_id']) for c in selected)
 lines=['# Kalevala opening literal-key trials','',
        'One independently supplied normalized keyword per family/key pair; duplicate source origins retained in generated/KEYS.json.',
        'All-valid printable82 output is expected and is not evidence. Diagnostic probes only select transcripts; no p-value, training or key optimization.',
        'NOTHING covers manually inspected settings only. All unselected settings retain UNCLEAR readability; this is not a family-level exclusion.',
        '25 normalized keys overlap the prior1176 packet. Their1600 historical repeated settings are preserved and matched to old counts; they contribute0 new trials. 208 keys/13312 settings are new. Fixed-endpoint deck30 has0 Eye trials.', '',
        '| Family | Key | Literal source key (NFC uppercase) | Origins | Executed cases | New cases | Prior key/count receipt | All-valid messages | All-nine valid cases | UNKNOWN/slots | Best probe | Inspected cases | Status |',
        '|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|']
 for family in ['signed30_autokey','fixed_insertion83_deck']:
  for entry in packet['keys']:
   a=aggregates[(family,entry['id'])];n=coverage[(family,entry['id'])]
   status='NOTHING (selected only)' if inspection and n else 'UNCLEAR'
   old=prior.get(entry['id']);new_cases=0 if old else a['cases']
   crossref='-'
   if old:
    name='tier1_signed_keyword_autokey' if family=='signed30_autokey' else 'tier1_printable_keyword_deck'
    crossref='['+old['prior_key_id']+'](../'+name+'_20261010/RESULT.json)'
    status='DUPLICATE / prior scope'
   key=entry['normalized'].replace('|','&#124;').replace('`','&#96;')
   lines.append(f"| {family} | {entry['id']} | {key} | {len(entry['origins'])} | {a['cases']} | {new_cases} | {crossref} | {a['all_valid_messages']} | {a['nine_message_all_valid']} | {a['UNKNOWN']}/{a['slots']} | {a['best_diagnostic']:.9f} | {n} | {status} |")
 (OUT/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


def run(keys_path):
 keys_path=keys_path.resolve()
 (OUT/'generated').mkdir(parents=True,exist_ok=True)
 (OUT/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 started=time.time();packet_raw=keys_path.read_bytes();packet=json.loads(packet_raw)
 assert len(packet['keys'])==233 and packet['unique_normalized_keys']==233
 assert sha(packet_raw)=='fe5fd552a2f4598adac0d55f72d9f4951c13c004460541d3d0f3b2ed6c96162d'
 for key in packet['keys']:assert normalize(key['literal'])==key['normalized']
 h,pins=load_helpers();oldreceipts,correction=helper_receipts();fixtures=known_fixtures(packet,h)
 write(OUT/'generated/PRE_EYE_FIXTURES.json',fixtures)
 inputs=json.loads((OUT/'INPUTS.json').read_text('utf-8-sig'))
 opening_ids={x['key_id'] for x in packet['openings'] if x['runo'] in [1,50]}
 assert opening_ids=={'KV0001','KV0099','KV0103','KV0230'}
 inputs.update(phase='All declared rules and known-key fixtures saved before Eye access.',key_packet=receipt(keys_path),
               helper_pins=pins,prior_helper_receipts=oldreceipts,deck82_documentation_only_correction=correction,
               known_key_fixtures=fixtures,regeneration=regenerate_command(),script=receipt(Path(__file__)),
               protocol=dict(keys=233,independent_keys_per_trial=1,rank=1,
                 signed30=dict(cases_per_key=48,palette=SIGNED_PALETTE,inventory=ALPHABET30,
                    permutations=['numeric_mixed','stable_columnar'],orders=['alphabetic','keyword_mixed'],
                    primers=['0','ord(first normalized char)%83','ord(last normalized char)%83'],signs=[1,-1],
                    model='p=sign*(rank(c)-previous_ciphertext_rank) mod83. State always current ciphertext rank, including UNKNOWN.'),
                 fixed_insertion83=dict(cases_per_key=16,deck30_distances=list(h['d30']['DISTANCES']),
                    deck30_orders=['alphabetic','keywordmixed'],deck82_orders=['canonical Unicode','keywordmixed'],
                    permutations=['numericmix','columnar'],insertion_depths=[0,82],invalid_update='Pop observed card at its actual rank and insert at fixed depth even when rank/character is UNKNOWN.'),
                 frames=['full','body16'],direction='canonical forward only',reset='Same literal-key derived state reset at each of nine messages.',
                 signed_probe='Unchanged printable-autokey literal probe: (12*matched-word letters+listed contiguous bigrams-2*UNKNOWN)/all original slots, pooled across nine. UNKNOWN displayed as U+FFFD instead of prior signed helper question mark; no slots removed.',
                 deck_probe='Unchanged printable-deck literal probe for both inventories: per message/language (8*whole-word hits+listed within-token bigrams)/all original slots; mean across nine and max of English/Finnish. Invalid slots stay in denominator.',
                 inspection='Top12 cases per family over its complete unchanged menu, deterministic case-id ties, plus the four independently source-defined opening1/final-runo keys under numericmix/alphabetic-or-canonical, primer0/sign+ or insertiondepth0, full-frame. Deck fixed cases cover printable82 only; deck30 skipped by independent necessary-condition preflight.',
                 fixed_opening_ids=sorted(opening_ids),all_valid_printable82_is_automatic_not_signal=True,
                 success='Substantive coherent English/Finnish under one fixed key/rule across messages with exact plaintext re-encryption. Tiny words, longest runs and probes are diagnostic only.',
                 no_null_or_pvalue=True,no_source_selected_after_Eye=True,no_unknown_key_solver_or_fitting=True))
 inputs['pre_eye_declared_scope_correction']=dict(requested_by='root before Eye access',skipped='All deck30 Eye trials',reason='Fixed endpoint insertion requires 59 distinct repeated-card distances full and 56 body16, independent of initial deck or keyword, versus unchanged 30-distance palette. Parent geometry compatibility proof/helper witness; not reproduced or treated as new trials here.',scope='Only fixed endpoint insertion0/82 and the inherited30-distance palette; no interior insertion or new masks/settings.',skipped_cases=3728,actual_cases=14912)
 inputs['exact_read_allowlist']+=list(oldreceipts)
 write(OUT/'INPUTS.json',inputs)
 print('Known-key fixtures PASS; fixed 233-key/14,912-case protocol saved. Opening Eyes now.',flush=True)
 eye_path=ROOT/'data/derived/messages.json';eye=json.loads(eye_path.read_text('utf-8-sig'));h['d30']['verify_messages'](eye)
 messages={name:message['values'] for name,message in eye['messages'].items()}
 frames={'full':messages,'body16':{name:values[16:] for name,values in messages.items()}}
 inputs['Eye_input']=receipt(eye_path);inputs['message_lengths']={name:len(cards) for name,cards in messages.items()};write(OUT/'INPUTS.json',inputs)
 top={'signed30_autokey':[],'fixed_insertion83_deck':[]};fixed=[];aggregates={};totals={}
 counts_path=OUT/'generated/CASE_COUNTS.jsonl';settings_signed=signed_settings();assert len(settings_signed)==48
 with counts_path.open('w',encoding='utf-8',newline='\n') as stream:
  for entry in packet['keys']:
   for family in top:
    aggregates[(family,entry['id'])]=dict(cases=0,all_valid_messages=0,nine_message_all_valid=0,UNKNOWN=0,slots=0,best_diagnostic=-math.inf,longest_valid_run=0)
   cases=[('signed30_autokey',30,s) for s in settings_signed]
   cases += [('fixed_insertion83_deck',82,s) for s in h['d82']['settings']()]
   for family,inventory,setting in cases:
    case=signed_case(entry,setting,frames,h) if family=='signed30_autokey' else deck_case(entry,setting,inventory,frames,h)
    a=aggregates[(family,entry['id'])]
    a['cases']+=1
    for name in ['all_valid_messages','nine_message_all_valid','UNKNOWN','slots']:a[name]+=case[name]
    a['best_diagnostic']=max(a['best_diagnostic'],case['diagnostic_score']);a['longest_valid_run']=max(a['longest_valid_run'],case['longest_valid_run'])
    group=family+':'+str(inventory)
    if group not in totals:totals[group]=dict(cases=0,message_decryptions=0,all_valid_messages=0,nine_message_all_valid=0,UNKNOWN=0,slots=0,longest_valid_run=0,numerical_reencryption_cases=0)
    t=totals[group];t['cases']+=1;t['message_decryptions']+=9;t['numerical_reencryption_cases']+=1
    for name in ['all_valid_messages','nine_message_all_valid','UNKNOWN','slots']:t[name]+=case[name]
    t['longest_valid_run']=max(t['longest_valid_run'],case['longest_valid_run'])
    stream.write(json.dumps(compact_case(case),ensure_ascii=False,separators=(',',':'))+'\n')
    keep_top(top[family],case)
    if fixed_selection(case,opening_ids):fixed.append(case)
   if int(entry['id'][2:])%40==0:print('Completed '+entry['id'],flush=True)
 selected={}
 for family,cases in top.items():
  for case in cases:
   cid=case_id(case);selected[cid]=dict(case,selection_reasons=['top12_fixed_probe'])
 for case in fixed:
  cid=case_id(case)
  if cid in selected:selected[cid]['selection_reasons'].append('source_defined_first_or_final_runo_fixed_setting')
  else:selected[cid]=dict(case,selection_reasons=['source_defined_first_or_final_runo_fixed_setting'])
 selected_cases=list(selected.values())
 write(OUT/'generated/SELECTED_TRANSCRIPTS.json',dict(UNKNOWN_glyph=UNKNOWN,preserved_case_punctuation_and_slots=True,
           human_inspection_pending=True,selected=selected_cases))
 aggregate_rows=[dict(family=f,key_id=k,**v) for (f,k),v in aggregates.items()]
 write(OUT/'generated/KEY_COUNTS.json',aggregate_rows,True)
 rows_write(packet,aggregates,selected_cases)
 manifest={p.relative_to(OUT).as_posix():receipt(p) for p in [keys_path,OUT/'generated/PRE_EYE_FIXTURES.json',counts_path,OUT/'generated/SELECTED_TRANSCRIPTS.json',OUT/'generated/KEY_COUNTS.json']}
 result=dict(status='UNCLEAR',reason='Literal-key numerical run complete; bounded selected full transcripts await human inspection.',
             keys=233,family_key_pairs=466,deck30_Eye_trials=0,deck30_skipped_cases=3728,source_openings=dict(finnish=50,English=50,line_origins=100,word_origins=371),
             totals=totals,total_cases=sum(x['cases'] for x in totals.values()),
             total_message_decryptions=sum(x['message_decryptions'] for x in totals.values()),
             exact_numerical_reencryption=True,selected_transcript_cases=len(selected_cases),selected_message_frames=9*len(selected_cases),
             selected_key_counts={f:len({c['key_id'] for c in selected_cases if c['family']==f}) for f in top},
             inspection=None,unselected_readability='UNCLEAR; no exclusion of other settings, arbitrary keys or cipher family.',
             nulls=0,p_value=None,optimization=False,dependencies=['Python3.12 standard library'],regeneration=regenerate_command(),
             generated_manifest=manifest,script=receipt(Path(__file__)),elapsed_seconds=time.time()-started,
             limits=['Both cached public editions are concrete source choices, not established developer-selected editions.',
                     'Only the complete first-verse-line/word key pool from these editions and inherited finite cipher settings were tried.',
                     'Diagnostic words/bigrams are fixed untrained inspection selectors; validity and small words are not signal.',
                     'Known-key fixtures and numerical re-encryption verify implementation, not unknown-key recovery.',
                     'All-nine facts are known; no blinding or held-out claim.'])
 assert result['total_cases']==14912 and result['total_message_decryptions']==134208
 write(OUT/'RESULT.json',result)
 print(json.dumps(dict(status=result['status'],keys=233,total_cases=result['total_cases'],totals=totals,
                       selected_transcripts=len(selected_cases),selected_keys=result['selected_key_counts'],elapsed=result['elapsed_seconds']),ensure_ascii=True),flush=True)


def finalize_no_readable():
 result=json.loads((OUT/'RESULT.json').read_text('utf-8-sig'))
 transcripts=json.loads((OUT/'generated/SELECTED_TRANSCRIPTS.json').read_text('utf-8-sig'))['selected']
 packet=json.loads((OUT/'generated/KEYS.json').read_text('utf-8-sig'))
 aggregates={(x['family'],x['key_id']):{k:v for k,v in x.items() if k not in ['family','key_id']} for x in json.loads((OUT/'generated/KEY_COUNTS.json').read_text('utf-8-sig'))}
 inspection=dict(method='Assistant inspected the exact full nine-message transcripts for every preselected case, preserving case, punctuation and U+FFFD UNKNOWN.',
                 substantive_readable_passages=0,coherent_nine_message_candidates=0,
                 scope='NOTHING for inspected cases only; unselected transcript readability remains UNCLEAR.',
                 selected_cases=len(transcripts),selected_message_frames=9*len(transcripts),
                 selected_case_ids=[case_id(c) for c in transcripts],
                 by_family={f:dict(new_key_pool=208,duplicate_keys_not_new=25,cases=sum(c['family']==f for c in transcripts),
                                   distinct_keys=len({c['key_id'] for c in transcripts if c['family']==f}),
                                   unselected_keys=233-len({c['key_id'] for c in transcripts if c['family']==f}),
                                   new_keys_not_selected=208-len({c['key_id'] for c in transcripts if c['family']==f})) for f in ['signed30_autokey','fixed_insertion83_deck']})
 write(OUT/'generated/INSPECTION.json',inspection)
 result.update(status='NOTHING',reason='No substantive coherent Finnish/English in the bounded selected transcripts; all unselected readability remains UNCLEAR.',inspection=inspection)
 result['generated_manifest']['generated/INSPECTION.json']=receipt(OUT/'generated/INSPECTION.json')
 result['script']=receipt(Path(__file__))
 result['regeneration']=regenerate_command()
 inputs=json.loads((OUT/'INPUTS.json').read_text('utf-8'))
 inputs['post_run_receipt_repairs']['current_source']=receipt(Path(__file__))
 inputs['post_run_receipt_repairs']['scope']='Only relative-path handling, duplicate cross-references, rows/inspection coverage and receipt regeneration changed after execution; ciphertext rules, probes and selected transcripts unchanged.'
 inputs['regeneration']=regenerate_command()
 write(OUT/'INPUTS.json',inputs)
 rows_write(packet,aggregates,transcripts,inspection)
 result['compact_receipts']={'INPUTS.json':receipt(OUT/'INPUTS.json'),'KEY_TRIAL_ROWS.md':receipt(OUT/'KEY_TRIAL_ROWS.md')}
 result['regeneration_with_human_inspection']=regenerate_command()+'; inspect generated/SELECTED_TRANSCRIPTS.json, then python scripts/tier1_kalevala_opening_keys.py --finalize-no-readable only if no substantive passage appears.'
 write(OUT/'RESULT.json',result)
 print(json.dumps(dict(status='NOTHING',cases=result['total_cases'],keys=233,inspection=inspection['by_family']),ensure_ascii=True))




def duplicate_audit(packet):
 old_path=ROOT/'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
 old=old_path.read_bytes();assert len(old)==765762 and sha(old)=='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
 prior={k['normalized']:k['id'] for k in json.loads(old)['keys']}
 overlap={k['id']:prior[k['normalized']] for k in packet['keys'] if k['normalized'] in prior}
 assert len(overlap)==25
 signed_path=ROOT/'results/tier1_signed_keyword_autokey_20261010/generated/KEY_CASE_COUNTS.json'
 deck_path=ROOT/'results/tier1_printable_keyword_deck_20261010/generated/case_counts.jsonl.gz'
 signed_raw=signed_path.read_bytes();deck_raw=deck_path.read_bytes()
 assert sha(signed_raw)=='1e59ca8938d63501754061d9ca8cf3f79babe638111c6ee78c8f219833cbb8f5'
 assert sha(deck_raw)=='928c05801442f60d8d285bb8427432370cfa6c0f5a581e6746c2af7ed346163c'
 old_signed={k['key_id']:k for k in json.loads(signed_raw)['keys']}
 old_deck={}
 for line in gzip.decompress(deck_raw).splitlines():
  c=json.loads(line);old_deck[(c['key_id'],tuple(c['setting'].values()))]=c
 inspected=json.loads((ROOT/'results/tier1_printable_keyword_deck_20261010/RESULT.json').read_text('utf-8-sig'))['manual_inspection']['literal_keys_with_full_transcript_inspection']
 prior_inspected={k['id']:k['framed_cases_inspected'] for k in inspected}
 comparisons=Counter();entries=[]
 for line in (OUT/'generated/CASE_COUNTS.jsonl').read_text('utf-8').splitlines():
  c=json.loads(line)
  if c['key_id'] not in overlap:continue
  oldid=overlap[c['key_id']];s=c['setting']
  if c['family']=='signed30_autokey':
   index=(['numeric_mixed','stable_columnar'].index(s['construction']),['alphabetic','keyword_mixed'].index(s['order']),['zero','first','last'].index(s['primer']),s['sign'],['full','body16'].index(s['frame']))
   prior_case=next(x for x in old_signed[oldid]['cases'] if tuple(x[:5])==index)
   assert c['slots']==prior_case[7] and c['UNKNOWN']==prior_case[7]-prior_case[6]
   assert c['longest_valid_run']==prior_case[9]
   assert c['all_valid_messages']==prior_case[8].bit_count()
  else:
   prior_case=old_deck[(oldid,tuple(s.values()))]
   assert c['slots']==prior_case['events'] and c['UNKNOWN']==prior_case['UNKNOWN']
   assert c['all_valid_messages']==prior_case['all_valid_messages']
   assert c['nine_message_all_valid']==prior_case['all_nine_valid']
   assert abs(c['diagnostic_score']-max(prior_case['joint_probe_diagnostic_only'].values()))<1e-15
  comparisons[c['family']]+=1
 for key in packet['keys']:
  if key['id'] in overlap:
   oldid=overlap[key['id']]
   entries.append(dict(source_key_id=key['id'],prior_key_id=oldid,normalized=key['normalized'],
                       repeated_cases=dict(signed30_autokey=48,printable82_deck=16),
                       prior_signed_inspection='Bounded starter diagnostics inspected' if oldid in ['K0006','K0007','K0008'] else 'Full readability coverage not established by the prior compact receipt; preserve UNCLEAR.',
                       prior_deck_full_transcript_cases_inspected=prior_inspected.get(oldid,0),
                       prior_deck_remaining_settings_readability='UNCLEAR',new_cryptographic_trials=0))
 assert comparisons==dict(signed30_autokey=1200,fixed_insertion83_deck=400)
 audit=dict(known_after_completed_run=True,reason='Parent supplied exact old packet/count artifact allowlist and duplicate correction after the numerical run completed. Repeated cases are retained honestly, not erased or counted as new.',
            source_keys=233,overlap_keys=25,new_keys=208,new_family_key_pairs=416,duplicate_family_key_pairs=50,
            repeated_settings=1600,new_settings=13312,matched_prior_case_counts=dict(comparisons),
            prior_input_pins=[receipt(old_path),receipt(signed_path),receipt(deck_path)],keys=entries)
 write(OUT/'generated/DUPLICATE_AUDIT.json',audit)
 return audit


def repair_completed_receipt():
 # No Eye or plaintext decryption here: summarize already-saved completed counts.
 packet=json.loads((OUT/'generated/KEYS.json').read_text('utf-8'))
 audit=duplicate_audit(packet);overlap={k['source_key_id'] for k in audit['keys']}
 selected=json.loads((OUT/'generated/SELECTED_TRANSCRIPTS.json').read_text('utf-8'))['selected']
 totals={};novelty={kind:dict(cases=0,message_decryptions=0,all_valid_messages=0,nine_message_all_valid=0,UNKNOWN=0,slots=0) for kind in ['new','repeated']}
 for line in (OUT/'generated/CASE_COUNTS.jsonl').read_text('utf-8').splitlines():
  c=json.loads(line);group=c['family']+':'+str(c['inventory'])
  if group not in totals:totals[group]=dict(cases=0,message_decryptions=0,all_valid_messages=0,nine_message_all_valid=0,UNKNOWN=0,slots=0,longest_valid_run=0,numerical_reencryption_cases=0)
  t=totals[group];v=novelty['repeated' if c['key_id'] in overlap else 'new']
  for obj in [t,v]:
   obj['cases']+=1;obj['message_decryptions']+=9
   for name in ['all_valid_messages','nine_message_all_valid','UNKNOWN','slots']:obj[name]+=c[name]
  t['longest_valid_run']=max(t['longest_valid_run'],c['longest_valid_run']);t['numerical_reencryption_cases']+=1
 assert sum(t['cases'] for t in totals.values())==14912 and novelty['new']['cases']==13312
 paths=[OUT/'generated'/n for n in ['KEYS.json','PRE_EYE_FIXTURES.json','CASE_COUNTS.jsonl','SELECTED_TRANSCRIPTS.json','KEY_COUNTS.json','EXECUTED_SOURCE.py','DUPLICATE_AUDIT.json']]
 result=dict(status='UNCLEAR',reason='Completed count receipt repaired without any new Eye access/decryption; selected full transcripts await bounded manual inspection.',
             keys=233,new_keys=208,overlap_keys=25,family_key_pairs=466,new_family_key_pairs=416,duplicate_family_key_pairs=50,
             source_openings=dict(finnish=50,English=50,line_origins=100,word_origins=371),
             totals=totals,total_cases=14912,total_message_decryptions=134208,new_cases=13312,repeated_cases=1600,novelty_counts=novelty,
             exact_numerical_reencryption=True,deck30_Eye_trials=0,deck30_skipped_cases=3728,
             selected_transcript_cases=len(selected),selected_message_frames=9*len(selected),
             selected_key_counts={f:len({c['key_id'] for c in selected if c['family']==f}) for f in ['signed30_autokey','fixed_insertion83_deck']},
             duplicate_audit=audit,inspection=None,unselected_readability='UNCLEAR; no exclusion of other settings, arbitrary keys or cipher family.',
             nulls=0,p_value=None,optimization=False,dependencies=['Python3.12 standard library'],regeneration=regenerate_command(),
             regeneration_scope='Exact historical executed233-key menu, including25 overlap keys now explicitly labeled as1600 repeated settings. No further actual run was performed after identifying overlap.',
             generated_manifest={p.relative_to(OUT).as_posix():receipt(p) for p in paths},script=receipt(Path(__file__)),elapsed_seconds=None,
             limits=['Cached public editions are concrete source choices, not established developer-selected editions.',
                     'Only the complete first-verse-line/word pool and inherited finite cipher rules were tried.',
                     '25 normalized keywords were already tested; only208 keys/13312 settings count as new.',
                     'Fixed endpoint deck30 skipped due to independently reported necessary repeat-distance condition; no rescue settings.',
                     'Diagnostic words/bigrams select inspection; validity and tiny words are not signal.',
                     'Known-key fixtures/numerical re-encryption check implementation, not unknown-key recovery.',
                     'All-nine facts known; no blinding or held-out claim.'])
 inputs=json.loads((OUT/'INPUTS.json').read_text('utf-8'))
 inputs['post_run_receipt_repairs']=dict(reason='The numerical run finished; receipt-only Path.relative_to failed on a relative --keys argument after all counts/transcripts were saved. Current source resolves keys paths. No Eye rerun or rule/probe/output alteration.',
                                       original_executed_source=receipt(OUT/'generated/EXECUTED_SOURCE.py'),current_source=receipt(Path(__file__)),
                                       duplicate_correction=audit,regeneration_scope=result['regeneration_scope'])
 inputs['exact_read_allowlist']+= [x['path'] for x in audit['prior_input_pins']]
 inputs['regeneration']=regenerate_command()
 write(OUT/'INPUTS.json',inputs);write(OUT/'RESULT.json',result)
 print(json.dumps(dict(status='UNCLEAR',totals=totals,new_cases=13312,repeated_cases=1600,selected=len(selected)),ensure_ascii=True))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--prepare',action='store_true');parser.add_argument('--run',action='store_true')
 parser.add_argument('--keys',type=Path,default=OUT/'generated/KEYS.json')
 parser.add_argument('--finalize-no-readable',action='store_true')
 parser.add_argument('--repair-completed-receipt',action='store_true')
 parser.add_argument('--reproduce-executed-menu',action='store_true',help='Artifact regeneration only: explicitly includes25 historical duplicate keys; no new-trial claim.')
 args=parser.parse_args()
 if args.run and not args.reproduce_executed_menu:parser.error('The historical run includes25 duplicate keys. Exact artifact regeneration requires --reproduce-executed-menu; do not count these as new trials.')
 if args.prepare:prepare()
 if args.run:run(args.keys)
 if args.repair_completed_receipt:repair_completed_receipt()
 if args.finalize_no_readable:finalize_no_readable()
 if not (args.prepare or args.run or args.finalize_no_readable or args.repair_completed_receipt):parser.print_help()
