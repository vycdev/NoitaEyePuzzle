#!/usr/bin/env python3
"""Direct83 running-book key: fixed catalog, exact opening cribs, all source offsets.
Own standard-library code only; no old source imports or execution.
"""
import argparse
import gzip
import hashlib
import json
import pathlib
import re
import sys
import time
import unicodedata
from collections import Counter
from datetime import datetime, timezone

FRAME='c0_opaque_metadata_c1_event0_header15_body_clock15_common_source_offset_reset'
ACTUAL_BUDGET_SECONDS=2700
META=[
 'AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md',
 'results/plaintext_alphabets_20261011/ALPHABETS.json',
 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/sentence_case_opening_cribs_20261011/GUESSES.json',
 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/kalevala_opening_cribs_20261011/RESULT.json',
 'results/grimm_opening_cribs_20261011/INPUTS.json',
 'scripts/tier1_kalevala_running_key.py',
 'results/tier1_kalevala_running_key_20261010/RESULT.json']
BOOKS=[
 ('FI7000','results/kalevala_opening_cribs_20261011/generated/INPUT_15_kalevala_finnish_pg7000.txt',658382,'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
 ('EN5186','results/kalevala_opening_cribs_20261011/generated/INPUT_16_kalevala_english_pg5186.txt',870311,'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
 ('FI45046','results/tier1_fairy_titles_20261010/generated/pg45046.txt',539923,'b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2')]
FIXED_PINS={
 META[7]:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 META[8]:'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027',
 META[9]:'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 META[10]:'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
 META[11]:'1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10',
 META[12]:'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820'}
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
REQUIRED_KEY_LENGTH=max(LENGTHS)-1
GROUPS={'G24':(['east1','west1','east2'],24),'G20':(['east4','west4','east5'],20)}
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILMÄN SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
RULE={
 'equation':'c[t]=(index_P(p[t])+index_P(B[offset+t]))mod83; inverse p=P[(c-k)mod83]',
 'coordinates':'literal canonical ciphertext integers0..82, all30 fixed P83 inventories/orders',
 'complete_key':'P, cached book, fixed source version, exact normalized-codepoint offset; one same offset reset per original message',
 'known_crib':'required literal key K[t]=P[(c[t+1]-index_P(crib[t]))mod83], every unchanged whole crib coordinate, no free entries',
 'source_normalization':'decode UTF8 strictly, retaining any BOM; NFC(original), or NFC(uppercase(NFC(original))); every Unicode whitespace run becomes one SPACE; NO STRIP, whole cached file incl headers/footers',
 'unsupported_source':'invalid characters remain in source; split valid runs; never delete/substitute/repair',
 'occurrences':'ALL exact literal substring occurrences, overlapping included; no first-only/word-anchor/offset guesses',
 'capacity':'a matched prefix identifies no usable all-nine key unless136 supported source symbols remain; short/unsupported window UNKNOWN, no continuation or partial decoding',
 'frame':FRAME,'reading':'canonical forward','reset':'same source version/offset/key clock0 per original message',
 'header':'15 decoded plaintext symbols c1..c15; c0 opaque metadata; body c16 uses source offset+15, no reset',
 'alias':'sameP/frame and EXACT COMPLETE normalized source remainder, not equality of finite136-symbol prefix; retain all source/offset/origin aliases',
 'menu':'598 unchanged group/text origins SOC/GEN/CASE two groups,KOC/GRM declared group;3 books x2 source cases; no phrase repair or trimming',
 'success':'literal book occurrence is compatibility; coherent uncribbed FI/EN plus ordinary full/body text reencryption is SIGNAL',
 'limits':'not Noita authored, no universal no-repeat/isomorph/flatness/mod101 claim; all9 exposed; shared starts duplicate constraints, not independent confirmation',
 'prior':'different from old mod82 nonzero-gap conjugated channel/8 words/first whole-word anchors/unsupported-to-SPACE; no old code run',
 'budget_seconds':ACTUAL_BUDGET_SECONDS,'no_random_seed_optimizer_scorer_null_pvalue':True}


def sha(raw): return hashlib.sha256(raw).hexdigest()


def pin(path,rel=None):
 raw=path.read_bytes(); p={'path':rel or str(path),'bytes':len(raw),'sha256':sha(raw)}
 if path.suffix!='.gz': p['canonical_LF_sha256']=sha(raw.replace(b'\r\n',b'\n'))
 return p


def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path,value):
 path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def gzip_dump(path,value):
 with path.open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as z:
   z.write((json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))


def gzip_load(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)


def normalize(text,upper=False):
 nfc=unicodedata.normalize('NFC',text)
 stage=unicodedata.normalize('NFC',nfc.upper()) if upper else nfc
 return re.sub(r'\s+',' ',stage)


def runs_summary(text,allowed,required=136):
 longest=0; current=0; runs=0; starts=0; invalid=0
 for ch in text:
  if ch in allowed:current+=1
  else:
   if current:longest=max(longest,current);runs+=1;starts+=max(0,current-required+1)
   current=0;invalid+=1
 if current:longest=max(longest,current);runs+=1;starts+=max(0,current-required+1)
 return {'valid_runs':runs,'longest_valid_run':longest,'supported136_window_starts':starts,
         'unsupported_source_characters':invalid,'total_characters':len(text)}


def occurrences(text,needle):
 if not needle:raise ValueError('empty crib key cannot identify a source offset')
 at=text.find(needle)
 while at>=0:
  yield at
  at=text.find(needle,at+1)


def classify_window(text,offset,allowed,required=136):
 part=text[offset:offset+required]
 invalid=[{'key_position':i,'source_position':offset+i,'character':c,'codepoint':'U+%04X'%ord(c)}
          for i,c in enumerate(part) if c not in allowed]
 status='UNKNOWN_SHORT_SOURCE' if len(part)<required else ('UNKNOWN_UNSUPPORTED_WINDOW' if invalid else 'COMPLETE_SOURCE_KEY')
 return {'status':status,'source_characters_remaining':len(text)-offset,
         'required_key_length':required,'window_length':len(part),'unsupported_positions':invalid}


def encode(values,key):
 if len(key)<len(values):raise ValueError('source key too short')
 if not all(type(v)is int and 0<=v<83 for v in values+key):raise ValueError('invalid index')
 return [(p+key[t])%83 for t,p in enumerate(values)]


def decode(values,key):
 if len(key)<len(values):raise ValueError('source key too short')
 if not all(type(v)is int and 0<=v<83 for v in values+key):raise ValueError('invalid index')
 return [(c-key[t])%83 for t,c in enumerate(values)]


def required_literal(plain,cipher,chars):
 if len(plain)!=len(cipher):raise ValueError('whole-crib length mismatch')
 return ''.join(chars[(cipher[t]-chars.index(p))%83] for t,p in enumerate(plain))


def ordinary_checks(text,chars,cipher,key):
 p=[chars.index(ch) for ch in text]
 return {'ordinary_full_from_text':encode(p,key)==cipher,
         'ordinary_header_from_text':encode(p[:15],key[:15])==cipher[:15],
         'ordinary_carried_body_from_text':encode(p[15:],key[15:])==cipher[15:],
         'body_source_clock':15}


def controls(alphabets):
 chars=next(a['characters'] for a in alphabets if a['id']=='P83-015'); allowed=set(chars)
 offsets=[7,11,19,23]; mvalues=[13,17,19,24]; snow=chr(0x2603)
 base=['THIS IS A KNOWN MESSAGE. HYVÄÄ PÄIVÄÄ! ',
       'TÄMÄ ON TUNNETTU VIESTI. HELLO! ',
       'HYVÄÄ PÄIVÄÄ, ETSIJÄ! A KNOWN CONTROL. ',
       'WELCOME TO THE WORLD. TUNNETTU TESTI. ']
 totals=Counter();fixtures=[]
 for ci,offset in enumerate(offsets,1):
  keytext=''.join(chars[(i*i+7*i+13*ci)%83] for i in range(136))
  source=snow*offset+keytext+snow
  assert normalize(source)==source
  key=[chars.index(c) for c in keytext]
  template=(base[ci-1]+chars)*3
  ptext=template[:136]; p=[chars.index(ch) for ch in ptext]
  # Independent forward oracle builds a full substitution row for each source symbol.
  cipher=[]
  for t,ch in enumerate(ptext):
   table=[(v+chars.index(source[offset+t]))%83 for v in range(83)]
   cipher.append(table[chars.index(ch)])
  m=mvalues[ci-1]; literal=required_literal(ptext[:m],cipher[:m],chars)
  assert literal==keytext[:m]
  found=list(occurrences(source,literal))
  complete=[i for i in found if classify_window(source,i,allowed)['status']=='COMPLETE_SOURCE_KEY']
  assert complete==[offset] and offset in found
  recovered_key=[chars.index(ch) for ch in source[complete[0]:complete[0]+136]]
  assert recovered_key==key and decode(cipher,recovered_key)==p
  assert encode(p,key)==cipher
  checks=ordinary_checks(ptext,chars,cipher,key)
  assert all(checks[k] for k in ('ordinary_full_from_text','ordinary_header_from_text','ordinary_carried_body_from_text'))
  for name,length in zip(NAMES,LENGTHS):
   plain=p[:length-1]; enc=encode(plain,key)
   assert decode(enc,key)==plain and ordinary_checks(''.join(chars[v] for v in plain),chars,enc,key)['ordinary_carried_body_from_text']
   totals['fresh_message_fulltext_recoveries']+=1
  corrupt=cipher[:m];corrupt[0]=(corrupt[0]+1)%83
  assert not list(occurrences(source,required_literal(ptext[:m],corrupt,chars)))
  fixtures.append({'control':ci,'alphabet':'P83-015','source':source,'expected_offset':offset,
   'all_matching_offsets':found,'complete_offsets':complete,'required_literal':literal,
   'key_text':keytext,'key_indices':key,'full_plaintext':ptext,'cipher':cipher,'checks':checks})
  totals['fresh_complete_source_offset_recoveries']+=1
  totals['fresh_exact_fulltexts']+=1;totals['ordinary_full_from_text']+=1;totals['ordinary_carried_body_from_text']+=1
 assert list(occurrences('ABABA','ABA'))==[0,2]
 assert classify_window('ABC',0,allowed)['status']=='UNKNOWN_SHORT_SOURCE'
 assert classify_window('A'*50+snow+'B'*90,0,allowed)['status']=='UNKNOWN_UNSUPPORTED_WINDOW'
 assert 'AB' not in 'A'+snow+'B'
 assert runs_summary('A'+snow+'B',allowed)['longest_valid_run']==1
 assert normalize('  A\r\n\tB  ')==' A B '
 assert normalize('a\u0308\tß\nX')=='ä ß X'
 assert normalize('a\u0308\tß\nX',True)=='Ä SS X'
 assert encode([],[])==decode([],[])==[]
 for p in range(83):
  k=(p*31+7)%83; wire=encode([p],[k])
  possible=[i for i in range(83) if (i+k)%83==wire[0]]
  assert possible==[p] and decode(wire,[k])==[p]
  totals['independent_single_symbol_inverse_checks']+=1
 for fn,args in ((encode,([1,2],[1])),(decode,([1,2],[1])),(occurrences,('abc',''))):
  try:list(fn(*args))
  except ValueError:pass
  else:raise AssertionError('short key/empty search accepted')
 totals['overlapping_duplicate_occurrence_fixture']=1
 totals['short_and_unsupported_window_fixtures']=2
 totals['normalization_no_strip_NFC_upper_whitespace_fixtures']=3
 totals['empty_and_short_key_search_fixtures']=4
 return {'status':'PASS','counts':dict(totals),'offsets':offsets,'crib_lengths':mvalues,
  'alphabet':'P83-015','controls_are_not_actual_source_cribs':True,
  'key_alias_policy':'full normalized remainder only; synthetic prefix repetition does not identify continuation',
  'independent_oracle':'83-entry substitution row plus enumerated inverse possibilities; no old source execution'},fixtures

# These checks extend the interrupted implementation before any canonical access.
_initial_controls=controls

def controls(alphabets):
 receipt,fixtures=_initial_controls(alphabets)
 chars=next(a['characters'] for a in alphabets if a['id']=='P83-015')
 for f in fixtures:
  p=[chars.index(c) for c in f['full_plaintext']]; key=f['key_indices']
  assert decode(f['cipher'][15:],key[15:])==p[15:]
  assert decode(f['cipher'][15:],key)!=p[15:]
  reset_source=f['key_text']+chars[0]*136
  second_message_key=[chars.index(c) for c in reset_source[136:272]]
  assert encode(p,key)==f['cipher'] and encode(p,second_message_key)!=f['cipher']
  continuation=key[15:]+key[:15]
  assert encode(p,continuation)!=f['cipher']
  assert ''.join(chars[v] for v in decode(f['cipher'],key))==f['full_plaintext']
 assert 'ABCX'[0:3]=='ABCY'[0:3] and 'ABCX'!='ABCY'
 assert list(occurrences('ABCXABCY','ABC'))==[0,4]
 # An equal finite prefix cannot identify the complete source continuation.
 assert 'ABCXABCY'[0:]!='ABCXABCY'[4:]
 receipt['counts'].update({'explicit_body_carry_vs_reset_checks':4,'common_source_offset_reset_checks':4,
                          'corruption_rejections':4,'finite_prefix_nonalias_fixture':1})
 receipt['before_canonical_access']=True
 return receipt,fixtures


def alphabet_packet(main):
 rows=load(main/META[7])['alphabets']+load(main/META[8])['alphabets']
 assert [r['id'] for r in rows]==['P83-%03d'%i for i in range(1,31)]
 for row in rows:
  assert len(row['characters'])==len(set(row['characters']))==83
  assert row.get('UTF8_sha256',sha(row['characters'].encode()))==sha(row['characters'].encode())
 return rows


def crib_packet(main):
 rows=[]
 def add(kind,ident,text,group,origin):
  assert group in GROUPS and 0<len(text)
  rows.append({'id':kind+':'+ident+':'+group,'kind':kind,'origin_id':ident,'group':group,
               'text':text,'length_codepoints':len(text),'UTF8_sha256':sha(text.encode()),'origin':origin})
 for r in load(main/META[9])['cribs']:
  for group in GROUPS:add('SOC',r['id'],r['text'],group,r)
 for ident,text in GEN:
  for group in GROUPS:add('GEN',ident,text,group,{'provenance':'unchanged historical guess; not a sourced quote'})
 for r in load(main/META[10])['cribs']:add('KOC',r['id'],r['text'],r['group'],r)
 for r in load(main/META[11])['guesses']:
  for group in GROUPS:add('CASE',r['id'],r['text'],group,r)
 for r in load(main/META[12])['cribs']:add('GRM',r['id'],r['text'],r['group'],r)
 assert Counter(r['kind'] for r in rows)=={'SOC':76,'GEN':16,'KOC':288,'CASE':32,'GRM':186}
 assert len(rows)==598 and len({r['id'] for r in rows})==598
 return rows


def manifest(out):
 files=[]
 # Enumeration is limited to this newly owned generated package, never older result/raw trees.
 for p in sorted((out/'generated').iterdir()):
  if p.is_file():files.append(pin(p,p.relative_to(out).as_posix()))
 dump(out/'GENERATED_MANIFEST.json',{'schema':'raw_file_manifest_v1','files':files})
 return files


def write_commands(out):
 script='scripts/tier1_crib_running_book83.py'
 text='''Running-book83 reproducibility (Python3 standard library; no network or downloaded code).

Use this final script with a fresh, nonexistent or empty output package:
python scripts/tier1_crib_running_book83.py --stage prepare --main-root . --out results/tier1_crib_running_book83_fresh
python scripts/tier1_crib_running_book83.py --stage run --main-root . --out results/tier1_crib_running_book83_fresh
python scripts/tier1_crib_running_book83.py --stage verify --main-root . --out results/tier1_crib_running_book83_fresh

Prepare uses only exact allowlisted metadata/books and synthetic controls. Run opens canonical messages once only after verifying controls, source and every input snapshot. Verify reads only this output package and this own script, never canonical inputs, and performs no cipher search. Never use --run on a completed package; output receipts are immutable after its single run. The interrupted source snapshot belongs only to the recovered original run and is not necessary for fresh regeneration.

All offsets are zero-based Unicode character positions in the COMPLETE normalized source, including cached Gutenberg headers/footers. Original UTF8 bytes remain pinned. Whitespace runs become SPACE, without strip; NFC and optional NFC uppercase are the only source transforms. Source remainder equality, rather than136-symbol equality, is the sole key alias rule. Unsupported symbols block windows. No generated plaintext is claimed read by this program; any nonempty candidate output is a handoff for actual reading.
'''
 (out/'REPRODUCE.md').write_text(text,encoding='utf-8',newline='\n')


def prepare(main,out):
 g=out/'generated'
 if (out/'INPUTS.json').exists():raise ValueError('prepare cannot overwrite an existing receipt')
 out.mkdir(parents=True,exist_ok=True);g.mkdir(exist_ok=True)
 before=pin(pathlib.Path(__file__).resolve(),'scripts/tier1_crib_running_book83.py')
 inputs=[]
 for i,rel in enumerate(META):
  p=main/rel; raw=p.read_bytes(); r=pin(p,rel)
  if rel in FIXED_PINS:assert r['sha256']==FIXED_PINS[rel],rel
  saved=g/('INPUT_%02d_'%i+p.name);saved.write_bytes(raw)
  r['snapshot']=saved.relative_to(out).as_posix();inputs.append(r)
 alphabets=alphabet_packet(main); cribs=crib_packet(main)
 control,fixtures=controls(alphabets)
 assert control['status']=='PASS' and control['counts']['fresh_complete_source_offset_recoveries']==4
 dump(out/'CONTROL.json',control);dump(g/'CONTROL_FIXTURES.json',fixtures)
 dump(g/'ALPHABETS.json',alphabets);gzip_dump(g/'CRIBS.json.gz',cribs)
 books=[]
 for ident,rel,size,expected in BOOKS:
  p=main/rel;raw=p.read_bytes();assert len(raw)==size and sha(raw)==expected,rel
  saved=g/(ident+'_RAW.txt');saved.write_bytes(raw)
  rawpin=pin(p,rel);rawpin['snapshot']=saved.relative_to(out).as_posix();inputs.append(rawpin)
  rawtext=raw.decode('utf-8',errors='strict')
  for upper in (False,True):
   version=ident+(':NFC_UPPERCASE' if upper else ':NFC_ORIGINAL')
   text=normalize(rawtext,upper);normalized=g/(version.replace(':','_')+'.txt')
   normalized.write_text(text,encoding='utf-8',newline='\n')
   support=[]
   for a in alphabets:
    allowed=set(a['characters']); summary=runs_summary(text,allowed)
    invalid=Counter(c for c in text if c not in allowed)
    summary.update({'alphabet':a['id'],'unsupported_by_codepoint':[
      {'character':c,'codepoint':'U+%04X'%ord(c),'count':n} for c,n in sorted(invalid.items())]})
    support.append(summary)
   books.append({'id':version,'book':ident,'raw_source_pin':rawpin,'source_case':'NFC_UPPERCASE' if upper else 'NFC_ORIGINAL',
                 'normalization':RULE['source_normalization'],'offset_units':'zero-based normalized Unicode character index',
                 'normalized_characters':len(text),'normalized_pin':pin(normalized,normalized.relative_to(out).as_posix()),
                 'alphabet_support':support,'provenance':'exact cached pinned edition; author use and publication/version date unestablished'})
 dump(out/'BOOKS.json',books)
 (g/'EXECUTED_SOURCE.py').write_bytes(pathlib.Path(__file__).resolve().read_bytes())
 access={'status':'READY_NOT_ACCESSED','unexamined_prediction':'whether any whole-crib-derived literal key occurs at any exact cached normalized-source offset with136 supported characters remaining; then whether the same complete key yields readable uncribbed all-nine text',
         'prior_all_nine_information':'all nine already exposed; integer0..82 range, known message lengths and G24/G20 openings/framing reused; no independent/blind claim',
         'expected_canonical_pin':{'path':EYE,'bytes':834847,'sha256':EYE_SHA},'controls_complete':True}
 dump(out/'ACCESS_INTENT.json',access)
 interrupted=g/'INTERRUPTED_SOURCE.py'
 receipt={'schema':'tier1_running_book83_inputs_v1','rules':RULE,'input_allowlist':META+[b[1] for b in BOOKS]+[EYE],
  'precanonical_inputs':inputs,'canonical_accessed':False,'script':before,
  'executed_source_snapshot':pin(g/'EXECUTED_SOURCE.py','generated/EXECUTED_SOURCE.py'),
  'interrupted_source_snapshot':pin(interrupted,'generated/INTERRUPTED_SOURCE.py') if interrupted.exists() else None,
  'runtime':{'python':sys.version,'Unicode':unicodedata.unidata_version,'dependencies':'standard library only','random_seeds':None},
  'counts':{'alphabets':len(alphabets),'group_crib_records':len(cribs),'source_versions':len(books),'nominal_searches':len(alphabets)*len(cribs)*len(books)},
  'created_UTC':datetime.now(timezone.utc).isoformat()}
 assert pin(pathlib.Path(__file__).resolve())['sha256']==before['sha256']
 dump(out/'INPUTS.json',receipt);write_commands(out);manifest(out)
 print(json.dumps({'stage':'prepare','status':'PASS','canonical_reads':0,'controls':control['counts'],'source':before,'menu':receipt['counts']}))


def verify(out):
 inputs=load(out/'INPUTS.json'); expected=load(out/'GENERATED_MANIFEST.json')['files'];checked=[]
 for r in expected:
  p=out/r['path']; actual=pin(p,r['path'])
  assert actual['bytes']==r['bytes'] and actual['sha256']==r['sha256'],r['path']
  checked.append(r['path'])
 assert pin(pathlib.Path(__file__).resolve())['sha256']==inputs['script']['sha256']
 assert (out/'generated/EXECUTED_SOURCE.py').read_bytes()==pathlib.Path(__file__).resolve().read_bytes()
 if (out/'RESULT.json').exists():
  result=load(out/'RESULT.json'); rows=gzip_load(out/'generated/TRIALS.json.gz')
  assert len(rows)==30*598
  assert sum(len(r['searches']) for r in rows)==107640
  candidates=gzip_load(out/'generated/COMPLETE_KEYS.json.gz'); outputs=gzip_load(out/'generated/DECRYPTIONS.json.gz')
  assert len(candidates)==result['counts']['unique_complete_key_identities']
  assert len(outputs)==len(candidates)*9==result['counts']['full_message_outputs']
  assert result['reading']['read_outputs']==0
  assert sum(r['status']=='UNKNOWN_CAP' for row in rows for r in row['searches'])==result['counts']['UNKNOWN_CAP']
 return {'status':'PASS','verified_generated_files':len(checked),'source_unchanged':True,'canonical_reaccess':False,'experiment_rerun':False}


def run(main,out):
 if (out/'RESULT.json').exists() or (out/'ACTUAL_ACCESS.json').exists():raise ValueError('single actual run already begun/completed; use a fresh --out')
 verified=verify(out);inputs=load(out/'INPUTS.json');control=load(out/'CONTROL.json')
 assert control['status']=='PASS' and control['counts']['fresh_complete_source_offset_recoveries']==4
 for r in inputs['precanonical_inputs']:
  assert pin(main/r['path'])['sha256']==r['sha256'],r['path']
 alphabets=load(out/'generated/ALPHABETS.json');cribs=gzip_load(out/'generated/CRIBS.json.gz');bookrows=load(out/'BOOKS.json')
 books=[(b,(out/b['normalized_pin']['path']).read_text(encoding='utf-8')) for b in bookrows]
 start=time.monotonic(); began=datetime.now(timezone.utc).isoformat()
 dump(out/'ACTUAL_ACCESS.json',{'started_UTC':began,'controls':'PASS4/4','script':inputs['script'],
  'source_unchanged_before_access':True,'preaccess_snapshot_manifest_check':verified,
  'access_intent':load(out/'ACCESS_INTENT.json'),'actual_input_read_count':1})
 # First and only canonical read happens HERE, after all controls and snapshot checks.
 raw=(main/EYE).read_bytes();assert len(raw)==834847 and sha(raw)==EYE_SHA
 (out/'generated/CANONICAL_MESSAGES.json').write_bytes(raw)
 payload=json.loads(raw.decode('utf-8-sig'));assert isinstance(payload,dict) and isinstance(payload['messages'],dict)
 assert set(payload['messages'])==set(NAMES)
 messages={name:payload['messages'][name]['values'] for name in NAMES}
 for name,length in zip(NAMES,LENGTHS):
  values=messages[name];assert isinstance(values,list) and len(values)==length
  assert all(type(v)is int and 0<=v<83 for v in values)
 groupchecks=[]
 for group,(names,capacity) in GROUPS.items():
  prefixes=[messages[n][1:1+capacity] for n in names];assert all(p==prefixes[0] for p in prefixes)
  assert len({tuple(messages[n][1:2+capacity]) for n in names})>1
  groupchecks.append({'group':group,'members':names,'shared_length':capacity,'cipher_prefix':prefixes[0],
                      'different_next_symbols':True,'independent_key_confirmation':False})
 counts=Counter();rows=[];matches=[];candidates={};decoded=[];suffix_alias={};groupcounts=Counter();alphabetcounts=Counter()
 for a in alphabets:
  chars=a['characters'];allowed=set(chars)
  for crib in cribs:
   unsupported=[{'position':i,'character':c,'codepoint':'U+%04X'%ord(c)} for i,c in enumerate(crib['text']) if c not in allowed]
   row={'alphabet':a['id'],'crib_id':crib['id'],'kind':crib['kind'],'group':crib['group'],'text':crib['text'],
        'unsupported_crib_positions':unsupported,'required_literal':None,'required_indices':None,'searches':[]}
   capacity_gap=len(crib['text'])>GROUPS[crib['group']][1]
   row['declared_group_capacity']=GROUPS[crib['group']][1]
   row['ineligible_capacity']=capacity_gap
   if not unsupported and not capacity_gap:
    anchor=GROUPS[crib['group']][0][0]; cipher=messages[anchor][1:1+len(crib['text'])]
    literal=required_literal(crib['text'],cipher,chars);row['required_literal']=literal
    row['required_indices']=[chars.index(c) for c in literal];counts['whole_crib_key_derivations']+=1
    # Each other identical opening repeats, rather than independently confirms, these constraints.
    assert all(required_literal(crib['text'],messages[n][1:1+len(crib['text'])],chars)==literal for n in GROUPS[crib['group']][0])
   for b,text in books:
    search={'source_version':b['id'],'matches':[]}
    if capacity_gap:search['status']='INELIGIBLE_CRIB_CAPACITY'
    elif unsupported:search['status']='INELIGIBLE_UNSUPPORTED_CRIB'
    elif time.monotonic()-start>ACTUAL_BUDGET_SECONDS:search['status']='UNKNOWN_CAP'
    else:
     offsets=list(occurrences(text,literal));counts['all_offset_literal_searches']+=1
     search['status']='NO_EXACT_LITERAL_MATCH' if not offsets else 'LITERAL_OCCURRENCES'
     for offset in offsets:
      info=classify_window(text,offset,allowed);info.update({'alphabet':a['id'],'crib_id':crib['id'],
       'group':crib['group'],'source_version':b['id'],'source_offset':offset,
       'offset_units':'zero-based normalized Unicode character index','required_literal':literal})
      matches.append(info);search['matches'].append(info);counts['exact_literal_occurrences']+=1
      counts[info['status']]+=1
      if info['status']!='COMPLETE_SOURCE_KEY':continue
      keyid=a['id']+':'+b['id']+':'+str(offset);keytext=text[offset:offset+REQUIRED_KEY_LENGTH]
      key=[chars.index(c) for c in keytext]
      if keyid not in candidates:
       suffix=text[offset:];skey=(a['id'],suffix)
       representative=suffix_alias.get(skey);suffix_alias.setdefault(skey,keyid)
       candidates[keyid]={'key_id':keyid,'alphabet':a['id'],'source_version':b['id'],'source_offset':offset,
        'offset_units':info['offset_units'],'book_pin':b['raw_source_pin'],'normalized_source_pin':b['normalized_pin'],
        'complete_source_remainder_characters':len(suffix),'complete_source_remainder_UTF8_sha256':sha(suffix.encode()),
        'complete_remainder_alias_of':representative,'key_text136':keytext,'key_indices136':key,'crib_origins':[],'frame':FRAME}
       for name in NAMES:
        wire=messages[name]; cipher=wire[1:];ptext=''.join(chars[v] for v in decode(cipher,key))
        checks=ordinary_checks(ptext,chars,cipher,key)
        assert all(checks[k] for k in ('ordinary_full_from_text','ordinary_header_from_text','ordinary_carried_body_from_text'))
        decoded.append({'key_id':keyid,'name':name,'opaque_metadata_c0':wire[0],'full_text':ptext,
         'header_text':ptext[:15],'body_text':ptext[15:],'reencryption':checks,'record_replay_with_verbatim_metadata':[wire[0]]+encode([chars.index(c) for c in ptext],key)==wire})
      candidates[keyid]['crib_origins'].append(crib['id'])
      assert all(next(d['full_text'] for d in decoded if d['key_id']==keyid and d['name']==n).startswith(crib['text']) for n in GROUPS[crib['group']][0])
    counts[search['status']]+=1;groupcounts[crib['group']+':'+search['status']]+=1;alphabetcounts[a['id']+':'+search['status']]+=1
    row['searches'].append(search)
   rows.append(row)
 assert len(rows)==17940 and sum(len(r['searches']) for r in rows)==107640
 counts['nominal_searches']=107640;counts['alphabet_crib_pairs']=17940;counts['unique_complete_key_identities']=len(candidates)
 counts['full_message_outputs']=len(decoded);counts['ordinary_full_reencryptions']=len(decoded);counts['ordinary_body_reencryptions']=len(decoded)
 for k in ['UNKNOWN_CAP','UNKNOWN_SHORT_SOURCE','UNKNOWN_UNSUPPORTED_WINDOW','exact_literal_occurrences','COMPLETE_SOURCE_KEY']:counts[k]+=0
 result={'schema':'tier1_running_book83_result_v1','date':'2026-10-12','tier':1,'rules':RULE,
  'status':'AWAITING_ACTUAL_READING' if candidates else ('UNCLEAR' if counts['UNKNOWN_CAP'] or counts['UNKNOWN_SHORT_SOURCE'] or counts['UNKNOWN_UNSUPPORTED_WINDOW'] else 'NOTHING'),
  'reason':'Exact complete source/offset candidates require actual reading; imposed cribs provide no uncribbed reading credit.' if candidates else 'No complete crib-compatible book/offset key; zero plaintext outputs and zero reading credit.',
  'counts':dict(counts),'per_group':dict(groupcounts),'per_alphabet':dict(alphabetcounts),'group_checks':groupchecks,
  'reading':{'read_outputs':0,'unread_outputs':len(decoded),'read_body_slots':0,'unread_body_slots':sum(len(d['body_text']) for d in decoded),'coherent_uncribbed_FI_EN':None if candidates else 0},
  'source_pin':inputs['script'],'source_unchanged_after_canonical':pin(pathlib.Path(__file__).resolve())['sha256']==inputs['script']['sha256'],
  'actual_pin':{'path':EYE,'bytes':len(raw),'sha256':sha(raw)},'actual_read_count':1,'elapsed_seconds':time.monotonic()-start,
  'scope':'only exact fixed30 orders/unchanged598 group cribs/three cached wholebooks/two declared normalizations/additive83/c1 headercarry frame; no family exclusion or independent all-nine confirmation',
  'new_prior_result_reuses':0,'experiment_source_changed_after_access':False}
 assert result['source_unchanged_after_canonical']
 gzip_dump(out/'generated/TRIALS.json.gz',rows);gzip_dump(out/'generated/MATCHES.json.gz',matches)
 gzip_dump(out/'generated/COMPLETE_KEYS.json.gz',list(candidates.values()));gzip_dump(out/'generated/DECRYPTIONS.json.gz',decoded)
 dump(out/'ACCOUNTING.json',{'counts':dict(counts),'group_counts':dict(groupcounts),'alphabet_counts':dict(alphabetcounts),
  'nominal_partition':'unsupported + overcapacity crib searches + all_offset_literal_searches + UNKNOWN_CAP =107640',
  'sum':counts['INELIGIBLE_UNSUPPORTED_CRIB']+counts['INELIGIBLE_CRIB_CAPACITY']+counts['all_offset_literal_searches']+counts['UNKNOWN_CAP'],
  'count_warning':'source searches and repeated group starts are work counts, not independent evidence'})
 assert counts['INELIGIBLE_UNSUPPORTED_CRIB']+counts['INELIGIBLE_CRIB_CAPACITY']+counts['all_offset_literal_searches']+counts['UNKNOWN_CAP']==107640
 dump(out/'RESULT.json',result);manifest(out)
 print(json.dumps({'stage':'run','status':result['status'],'counts':dict(counts),'elapsed_seconds':result['elapsed_seconds'],'source_unchanged':True}))
 if candidates:print('STOP: nonempty all-nine outputs await actual uncribbed reading handoff; no readability claim.')


def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',choices=['prepare','run','verify'],required=True)
 p.add_argument('--main-root',type=pathlib.Path,default=pathlib.Path('.'));p.add_argument('--out',type=pathlib.Path,required=True)
 args=p.parse_args();root=args.main_root.resolve();out=args.out.resolve()
 if args.stage=='prepare':prepare(root,out)
 elif args.stage=='run':run(root,out)
 else:print(json.dumps({'stage':'verify',**verify(out)}))

if __name__=='__main__':main()
