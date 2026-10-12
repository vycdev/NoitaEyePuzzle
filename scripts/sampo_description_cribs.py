#!/usr/bin/env python3
"""Source-only Sampo description prefixes; no Eye input/cipher/key operations."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import pathlib
import re
import struct
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone

CSV_PATH=pathlib.Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/translations/common.csv')
CSV_BYTES=1538604
CSV_SHA='65bf2afded9ffaccb402eeae58685378448cf605c00ec0217d6da19869e9bc06'
ARCHIVE='results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
ARCHIVE_BYTES=34614072
ARCHIVE_SHA_REUSED='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
INDEX_BYTES=654784
INDEX_SHA='a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83'
MEMBER='data/entities/animals/boss_centipede/sampo_init.lua'
MEMBER_BYTES=824
MEMBER_SHA='66dda18274d21990cd08d040c3c46b57efbe818303695e09790fd1830c598eb2'
KEYS=['itemdesc_mcguffin_'+str(i) for i in range(14)]
GROUPS={'G24':24,'G20':20}
META=[
 'AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md',
 'notes/DEV_STATEMENTS.md','notes/UNCLEAR_TRIAGE.md','notes/GAME_MECHANISMS_LOCAL.md',
 'notes/SOURCED_OPENING_CRIBS.md','notes/OCTOBER_LOCALIZATION_ACCESS_20261012.md',
 'results/tier1_mythology_sources_20261010/INPUTS.json','results/tier1_mythology_sources_20261010/RESULT.json',
 'results/plaintext_alphabets_20261011/ALPHABETS.json',
 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/sentence_case_opening_cribs_20261011/GUESSES.json',
 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json']
PINS={
 META[14]:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 META[15]:'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027',
 META[16]:'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 META[17]:'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
 META[18]:'1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10',
 META[19]:'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820'}
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILM\u00c4N SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
RULES={
 'source':'current installed English CSV only; source key selector is pinned October2020 gameplay Lua',
 'edition_limit':'current CSV mtime previously2025-06-14; build unverified, not authenticated October wording; no author-use claim',
 'selection':'ALL declarations of exact itemdesc_mcguffin_0..13; complete source-defined orb-count range; no names or14/33',
 'CSV':'strict utf-8-sig; CSV grammar consumes file BOM only and quoting delimiters; first unnamed column is key, unique en column must be second; no strip of cells or keys',
 'duplicates':'every matching physical declaration retained; no assumed first/last/runtime duplicate winner',
 'missing_empty':'missing key or English column remains MISSING; genuine empty English cell remains EMPTY; neither filled',
 'cases':['NFC_ORIGINAL','NFC_UPPERCASE_NFC'],
 'uppercase':'NFC(NFC(raw_English_cell).upper()), whole field including literal placeholders/escapes; hypothesis not source quotation',
 'literal_policy':'retain whitespace,punctuation,literal placeholders and backslash forms; no escape/markup/template interpretation, substitution or repair',
 'prefix':'source offset0, first min(length,24) forG24 or min(length,20) forG20 Unicode codepoints; no word-boundary filter',
 'alias':'dedup exact(group,text), preserving all declaration/case origins; exact prior598 aliases get0 novelty; strict extensions/restrictions recorded separately',
 'alphabet':'same original29 plus P030 exact inventories/orders; eligibility only, no alphabet enumeration or fullCSV character count',
 'result':'READY source hypotheses, not verified Eye plaintext or SIGNAL; zero Eye/cipher/key/check/reading credit',
 'safeguards':'no canonical/private/truth/scratch/broad search, source fetch, game/Lua execution, old-module import, scorer/null, reviewer/freeze/map/children'}


def sha(raw):return hashlib.sha256(raw).hexdigest()
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def pin(p,rel=None):
 raw=p.read_bytes();return {'path':rel or str(p),'bytes':len(raw),'sha256':sha(raw),'canonical_LF_sha256':sha(raw.replace(b'\r\n',b'\n'))}
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def gzwrite(p,v):
 with p.open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write((json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n').encode())
def gzread(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return json.load(f)
def case_text(text,upper):
 n=unicodedata.normalize('NFC',text)
 return unicodedata.normalize('NFC',n.upper()) if upper else n


def csv_records(raw):
 # raw byte boundaries use exactly CR/LF, the newline grammar counted by csv.reader.
 boundaries=[0]+[m.end() for m in re.finditer(br'\r\n|\r|\n',raw)]
 reader=csv.reader(io.StringIO(raw.decode('utf-8-sig',errors='strict'),newline=''),strict=True)
 records=[]; previous_line=0
 for number,fields in enumerate(reader):
  first_line=previous_line+1;last_line=reader.line_num;previous_line=last_line
  start=boundaries[first_line-1]
  end=boundaries[last_line] if last_line<len(boundaries) else len(raw)
  records.append({'record_zero_based':number,'fields':fields,'physical_lines_one_based':[first_line,last_line],
                  'raw_byte_range':[start,end],'raw_record_bytes_sha256':sha(raw[start:end])})
 return records


def select(records,keys):
 if not records:raise ValueError('CSV has no header')
 header=records[0]['fields'];assert header and header[0]=='' and header.count('en')==1 and header.index('en')==1
 en=header.index('en');selected=[];seen=Counter()
 for r in records[1:]:
  fields=r['fields']
  if not fields or fields[0] not in keys:continue
  key=fields[0];seen[key]+=1
  selected.append({**{k:v for k,v in r.items() if k!='fields'},'key':key,'matching_declaration_number':seen[key],
   'raw_English_cell':fields[en] if len(fields)>en else None,
   'status':'MISSING_ENGLISH_COLUMN' if len(fields)<=en else ('EMPTY_ENGLISH_CELL' if fields[en]=='' else 'SOURCE_FIELD'),
   'CSV_field_count':len(fields)})
 return header,selected,[key for key in keys if not seen[key]]


def prior_index(records):
 exact={}
 for r in records:exact.setdefault((r['group'],r['text']),[]).append(r['id'])
 return exact

def prior_relations(group,text,records):
 return {'exact':[r['id'] for r in records if r['group']==group and r['text']==text],
  'strict_longer_extensions':[r['id'] for r in records if r['group']==group and len(r['text'])<len(text) and text.startswith(r['text'])],
  'strict_shorter_restrictions':[r['id'] for r in records if r['group']==group and len(text)<len(r['text']) and r['text'].startswith(text)]}


def controls():
 fixtures=[];counts=Counter()
 # Manual source strings and expected cells are independent of the parser/normalizer.
 cases=[
  ('quoting_comma','',b',en\r\nk0,"He said ""HELLO"", traveller."\r\n',['He said "HELLO", traveller.']),
  ('multiline_CRLF','',b',en\r\nk0,"Line one\r\nLine two"\r\n',['Line one\r\nLine two']),
  ('duplicates_empty_missing','',b',en\nk0,First literal.\nk0,Second literal.\nk0,\nk1\n',['First literal.','Second literal.','',None]),
  ('literal_markers_NFC','',(',en\nk0,"  a\u0308 %s \\n <tag> \u00df  "\n').encode(),['  a\u0308 %s \\n <tag> \u00df  '])]
 for name,_,raw,expected in cases:
  records=csv_records(raw);header,selected,missing=select(records,['k0','k1','absent'])
  assert [r['raw_English_cell'] for r in selected]==expected
  assert 'absent' in missing
  for r in records:assert sha(raw[slice(*r['raw_byte_range'])])==r['raw_record_bytes_sha256']
  if name=='multiline_CRLF':assert selected[0]['physical_lines_one_based']==[2,3] and selected[0]['raw_byte_range']==[5,len(raw)]
  if name=='duplicates_empty_missing':
   assert [r['matching_declaration_number'] for r in selected[:3]]==[1,2,3]
   assert selected[2]['status']=='EMPTY_ENGLISH_CELL' and selected[3]['status']=='MISSING_ENGLISH_COLUMN'
  fixtures.append({'name':name,'raw_UTF8':raw.decode(),'expected_cells':expected,'parsed':selected,'missing_keys':missing})
  counts['independent_manual_CSV_fixture_sets']+=1
 raw=cases[-1][2];cell=select(csv_records(raw),['k0'])[1][0]['raw_English_cell']
 assert case_text(cell,False)=='  \u00e4 %s \\n <tag> \u00df  '
 assert case_text(cell,True)=='  \u00c4 %S \\N <TAG> SS  '
 assert case_text(cell,False)[0]==' ' and case_text(cell,False)[-1]==' '
 assert len(case_text('\u00df',True))==2
 assert csv_records(b'\xef\xbb\xbf,en\nk0,x\n')[0]['fields']==['','en']
 for bad in (b',en\nk0,"unterminated',b',en\nk0,\xff\n'):
  try:csv_records(bad)
  except (csv.Error,UnicodeDecodeError):pass
  else:raise AssertionError('malformed/invalid-UTF8 fixture accepted')
 old=[{'id':'old1','group':'G20','text':'abc'},{'id':'old2','group':'G20','text':'abcde'},{'id':'old3','group':'G24','text':'abc'}]
 assert prior_relations('G20','abc',old)=={'exact':['old1'],'strict_longer_extensions':[],'strict_shorter_restrictions':['old2']}
 assert prior_relations('G20','abcd',old)=={'exact':[],'strict_longer_extensions':['old1'],'strict_shorter_restrictions':['old2']}
 assert prior_index(old)[('G20','abc')]==['old1']
 assert '0123456789abcdefghijklmnopqrstu'[:24]=='0123456789abcdefghijklmn'
 assert '0123456789abcdefghijklmnopqrstu'[:20]=='0123456789abcdefghij'
 assert ''[:20]=='' and 'short'[:24]=='short'
 counts.update({'NFC_wholecase_placeholder_escape_whitespace_controls':4,'CSV_BOM_control':1,
  'malformed_quote_and_UTF8_rejections':2,'exact_group_alias_extension_restriction_controls':3,'prefix_empty_short20_24_controls':4})
 return {'status':'PASS','counts':dict(counts),'before_CSV_payload_access':True,'independent_oracle':'manually declared source bytes and literal cells/Unicode expectations; no old code'},fixtures


def selector(main):
 p=main/ARCHIVE;assert p.stat().st_size==ARCHIVE_BYTES
 with p.open('rb') as f:
  head=f.read(16);version,count,first,padding=struct.unpack('<4I',head)
  assert version==padding==0 and count==12144 and first==INDEX_BYTES
  index=head+f.read(first-16);assert len(index)==first and sha(index)==INDEX_SHA
  cursor=16;seen=set();found=None
  for _ in range(count):
   assert cursor+12<=first
   offset,size,n=struct.unpack_from('<3I',index,cursor);cursor+=12
   assert cursor+n<=first and offset>=first and offset+size<=ARCHIVE_BYTES
   name=index[cursor:cursor+n].decode('utf-8');cursor+=n
   assert name.startswith('data/') and '..' not in name.split('/') and name not in seen;seen.add(name)
   if name==MEMBER:found=(offset,size)
  assert cursor==first and found and found[1]==MEMBER_BYTES
  f.seek(found[0]);raw=f.read(found[1]);assert len(raw)==MEMBER_BYTES and sha(raw)==MEMBER_SHA
 text=raw.decode('utf-8')
 assert re.search(r'local\s+MAX_ORB_NAMES\s*=\s*13\b',text)
 assert '"$itemdesc_mcguffin_" .. tostring(orb_count)' in text
 assert 'if( orb_count < 0 ) then orb_count = 0 end' in text
 assert 'if( orb_count > MAX_ORB_NAMES ) then orb_count = MAX_ORB_NAMES end' in text
 assert '"ui_description", orb_desc' in text
 return {'archive_path':ARCHIVE,'archive_bytes':ARCHIVE_BYTES,'full_archive_SHA256_reused_not_recomputed':ARCHIVE_SHA_REUSED,
  'header_index_bytes':INDEX_BYTES,'header_index_sha256':INDEX_SHA,'member':MEMBER,'member_offset':found[0],
  'member_bytes':len(raw),'member_sha256':sha(raw),'literal_reference_prefix':'$itemdesc_mcguffin_',
  'CSV_key_prefix':'itemdesc_mcguffin_','range_inclusive':[0,13],'keys':KEYS,
  'only_header_index_and_named_member_read':True,'source_executed':False},index,raw


def existing(main):
 records=[]
 def add(kind,ident,text,group):records.append({'id':kind+':'+ident+':'+group,'group':group,'text':text})
 for r in readj(main/META[16])['cribs']:
  for g in GROUPS:add('SOC',r['id'],r['text'],g)
 plan=(main/'notes/CRIB_ATTACK_PLAN.md').read_text(encoding='utf-8')
 for ident,text in GEN:
  assert text in plan
  for g in GROUPS:add('GEN',ident,text,g)
 for r in readj(main/META[17])['cribs']:add('KOC',r['id'],r['text'],r['group'])
 for r in readj(main/META[18])['guesses']:
  for g in GROUPS:add('CASE',r['id'],r['text'],g)
 for r in readj(main/META[19])['cribs']:add('GRM',r['id'],r['text'],r['group'])
 assert len(records)==598 and Counter(r['id'].split(':')[0] for r in records)=={'SOC':76,'GEN':16,'KOC':288,'CASE':32,'GRM':186}
 return records


def make_manifest(out):
 rows=[pin(p,p.relative_to(out).as_posix()) for p in sorted((out/'generated').iterdir()) if p.is_file()]
 dump(out/'MANIFEST.json',{'schema':'raw_manifest_v1','files':rows})
 return rows


def prepare(main,out):
 if out.exists():
  allowed_top={'generated','PREPARATION_HISTORY.json'}
  if {p.name for p in out.iterdir()}!=allowed_top:raise ValueError('fresh --out required; existing package never overwritten')
  if {p.name for p in (out/'generated').iterdir()}!={'FAILED_CONTROL_SOURCE.py'}:raise ValueError('only failed-control preseed may be resumed')
  prior=readj(out/'PREPARATION_HISTORY.json')['failed_source']
  assert pin(out/prior['path'])['sha256']==prior['sha256']
 startpin=pin(pathlib.Path(__file__).resolve(),'scripts/sampo_description_cribs.py')
 control,fixtures=controls();assert control['status']=='PASS'
 out.mkdir(parents=True,exist_ok=True);g=out/'generated';g.mkdir(exist_ok=True)
 inputs=[]
 for i,rel in enumerate(META):
  p=main/rel;r=pin(p,rel)
  if rel in PINS:assert r['sha256']==PINS[rel],rel
  saved=g/('INPUT_%02d_'%i+p.name);saved.write_bytes(p.read_bytes());r['snapshot']=saved.relative_to(out).as_posix();inputs.append(r)
 catalog=readj(main/META[14])['alphabets']+readj(main/META[15])['alphabets']
 assert [r['id'] for r in catalog]==['P83-%03d'%i for i in range(1,31)]
 for row in catalog:assert len(row['characters'])==len(set(row['characters']))==83
 prior=existing(main)
 source,index,raw=selector(main);(g/'OCTOBER_WAK_INDEX.bin').write_bytes(index);(g/'sampo_init.lua').write_bytes(raw)
 (g/'EXECUTED_SOURCE.py').write_bytes(pathlib.Path(__file__).resolve().read_bytes())
 dump(g/'ALPHABET_CATALOG.json',catalog);gzwrite(g/'EXISTING598.json.gz',prior);dump(g/'CONTROL_FIXTURES.json',fixtures)
 dump(out/'CONTROL.json',control)
 dump(out/'INPUTS.json',{'schema':'sampo_crib_inputs_v1','rules':RULES,'prepared_UTC':datetime.now(timezone.utc).isoformat(),
  'source_script':startpin,'prepare_context_inputs':inputs,'selector':source,'CSV_expected_pin':{'path':str(CSV_PATH),'bytes':CSV_BYTES,'sha256':CSV_SHA},
  'CSV_payload_read_before_prepare':False,'input_allowlist':META+[ARCHIVE+' [header/index and ONLY '+MEMBER+']',str(CSV_PATH)],
  'runtime':{'Python':sys.version,'Unicode':unicodedata.unidata_version,'dependencies':'standard library only','seeds':None},
  'old_module_import_execution':False,'Eye_inputs':0,'cipher_checks':0,'key_derivations':0})
 (out/'REPRODUCE.md').write_text('Python3 standard library only; no network or old-module execution. Use a fresh output folder:\n\npython scripts/sampo_description_cribs.py --stage prepare --root . --out results/sampo_description_cribs_FRESH\npython scripts/sampo_description_cribs.py --stage extract --root . --out results/sampo_description_cribs_FRESH\npython scripts/sampo_description_cribs.py --stage verify --out results/sampo_description_cribs_FRESH\n\nPrepare controls/source-selector verification precede any installed CSV read. Extract refuses a changed CSV pin and never opens canonical inputs. Verify checks only this owned package/source; it does not re-read source inputs or rerun extraction. Original bytes, selected fields and source snapshots are in ignored generated/ with raw manifest pins. Cases are exact declared whole-field transforms; placeholders/escapes remain literal. Current wording is unverified-October.\n',encoding='utf-8',newline='\n')
 make_manifest(out)
 assert pin(pathlib.Path(__file__).resolve())['sha256']==startpin['sha256']
 print(json.dumps({'stage':'prepare','status':'PASS','controls':control['counts'],'selector':source,'CSV_reads':0,'source_script':startpin}))


def verify(out):
 inputs=readj(out/'INPUTS.json');rows=readj(out/'MANIFEST.json')['files']
 for r in rows:
  p=out/r['path'];assert p.stat().st_size==r['bytes'] and sha(p.read_bytes())==r['sha256'],r['path']
 assert pin(pathlib.Path(__file__).resolve())['sha256']==inputs['source_script']['sha256']
 assert (out/'generated/EXECUTED_SOURCE.py').read_bytes()==pathlib.Path(__file__).resolve().read_bytes()
 if (out/'RESULT.json').exists():
  result=readj(out/'RESULT.json');packet=readj(out/'COMPACT_PREFIXES.json');origins=readj(out/'SOURCE_INSTANCES.json')
  assert len(packet['cribs'])==result['counts']['distinct_group_text_hypotheses']
  assert len(origins['instances'])==result['counts']['source_group_case_instances']
  assert sum(len(r['source_instance_ids']) for r in packet['cribs'])==len(origins['instances'])
  assert result['counts']['Eye_inputs']==result['counts']['cipher_checks']==result['counts']['key_derivations']==0
 return {'status':'PASS','generated_files_verified':len(rows),'source_unchanged':True,'CSV_reaccess':False,'extraction_rerun':False}


def extract(main,out):
 if (out/'CSV_ACCESS.json').exists() or (out/'RESULT.json').exists():raise ValueError('extraction already begun/completed; use a fresh --out')
 verified=verify(out);inputs=readj(out/'INPUTS.json');assert readj(out/'CONTROL.json')['status']=='PASS'
 for rel,expected in PINS.items():assert sha((main/rel).read_bytes())==expected,rel
 dump(out/'CSV_ACCESS.json',{'time_UTC':datetime.now(timezone.utc).isoformat(),'control':'PASS','preaccess_verify':verified,'expected_pin':inputs['CSV_expected_pin'],'payload_read_count':1})
 # FIRST CSV PAYLOAD READ; raw pin is checked before UTF8/CSV/value access.
 raw=CSV_PATH.read_bytes()
 if len(raw)!=CSV_BYTES or sha(raw)!=CSV_SHA:raise ValueError('CSV pin mismatch: stop, never repin')
 g=out/'generated';(g/'CURRENT_COMMON_RAW.csv').write_bytes(raw)
 records=csv_records(raw);header,fields,missing=select(records,KEYS)
 assert header.count('en')==1 and header[1]=='en'
 prior=gzread(g/'EXISTING598.json.gz');catalog=readj(g/'ALPHABET_CATALOG.json')
 field_counts=Counter(f['key'] for f in fields);instances=[];unique={};counts=Counter();eligible_counts=Counter()
 for fi,f in enumerate(fields,1):
  f['id']='SDF%03d'%fi;f['column']='en';f['CSV_source_pin']=inputs['CSV_expected_pin'];f['source_selector_pin']=inputs['selector']['member_sha256']
  counts['matched_CSV_declarations']+=1;counts[f['status']]+=1
  cell=f['raw_English_cell']
  if cell is None:continue
  f['raw_English_UTF8_sha256']=sha(cell.encode());f['raw_English_codepoints']=len(cell)
  f['literal_backslash_forms']=dict(Counter(re.findall(r'\\(?:.|$)',cell)))
  f['literal_percent_marker_forms']=re.findall(r'%[A-Za-z0-9$+.#-]*',cell)
  f['case_variants']={}
  for upper in (False,True):
   case='NFC_UPPERCASE_NFC' if upper else 'NFC_ORIGINAL';text=case_text(cell,upper)
   f['case_variants'][case]={'text':text,'codepoints':len(text),'UTF8_sha256':sha(text.encode())}
   for group,capacity in GROUPS.items():
    prefix=text[:capacity];si='SDI%03d'%(len(instances)+1)
    instance={'id':si,'field_id':f['id'],'localization_key':f['key'],'CSV_record_zero_based':f['record_zero_based'],
     'CSV_physical_lines_one_based':f['physical_lines_one_based'],'raw_byte_range':f['raw_byte_range'],
     'raw_record_bytes_sha256':f['raw_record_bytes_sha256'],'case':case,'group':group,'capacity':capacity,
     'full_variant_codepoints':len(text),'full_variant_UTF8_sha256':sha(text.encode()),'prefix':prefix,
     'prefix_codepoints':len(prefix),'prefix_UTF8_sha256':sha(prefix.encode()),'status':'EMPTY_SOURCE_FIELD' if not prefix else 'SOURCE_PREFIX'}
    instances.append(instance);ident=(group,prefix)
    if ident not in unique:
     relations=prior_relations(group,prefix,prior)
     unique[ident]={'id':'SDC%03d'%(len(unique)+1),'group':group,'capacity':capacity,'text':prefix,
      'length_codepoints':len(prefix),'UTF8_sha256':sha(prefix.encode()),'codepoints':['U+%04X'%ord(c) for c in prefix],
      'source_instance_ids':[],'prior_exact_group_text_aliases':relations['exact'],
      'strict_extensions_of_prior':relations['strict_longer_extensions'],'strict_restrictions_of_prior':relations['strict_shorter_restrictions'],
      'status':'EMPTY_SOURCE_FIELD' if not prefix else ('PRIOR_EXACT_ALIAS' if relations['exact'] else 'NEW_SOURCE_HYPOTHESIS'),
      'eligible_alphabet_ids':[],'unsupported_by_order':{}}
     for a in catalog:
      chars=set(a['characters']);bad=[{'position_zero_based':i,'character':c,'codepoint':'U+%04X'%ord(c)} for i,c in enumerate(prefix) if c not in chars]
      if prefix and not bad:unique[ident]['eligible_alphabet_ids'].append(a['id'])
      elif bad:unique[ident]['unsupported_by_order'][a['id']]=bad
    unique[ident]['source_instance_ids'].append(si);instance['crib_id']=unique[ident]['id']
 packet=list(unique.values());counts['requested_exact_keys']=14;counts['matched_distinct_keys']=len(field_counts)
 counts['missing_exact_keys']=len(missing);counts['extra_duplicate_declarations']=sum(max(0,n-1) for n in field_counts.values())
 counts['source_group_case_instances']=len(instances);counts['distinct_group_text_hypotheses']=len(packet)
 counts['within_packet_origin_alias_instances']=len(instances)-len(packet)
 counts['prior_exact_alias_hypotheses']=sum(bool(r['prior_exact_group_text_aliases']) for r in packet)
 counts['new_nonempty_group_text_hypotheses']=sum(r['status']=='NEW_SOURCE_HYPOTHESIS' for r in packet)
 counts['strict_prior_extension_hypotheses']=sum(bool(r['strict_extensions_of_prior']) for r in packet)
 counts['strict_prior_restriction_hypotheses']=sum(bool(r['strict_restrictions_of_prior']) for r in packet)
 counts['ordered_alphabets']=30;counts['prior_group_text_records']=598
 counts['eligible_alphabet_hypothesis_pairs']=sum(len(r['eligible_alphabet_ids']) for r in packet)
 counts['new_eligible_alphabet_hypothesis_pairs']=sum(len(r['eligible_alphabet_ids']) for r in packet if r['status']=='NEW_SOURCE_HYPOTHESIS')
 for r in packet:
  for ident in r['eligible_alphabet_ids']:eligible_counts[ident]+=1
 for k in ('EMPTY_ENGLISH_CELL','MISSING_ENGLISH_COLUMN','Eye_inputs','cipher_checks','key_derivations','plaintext_decodings','reading_credit'):counts[k]+=0
 gzwrite(g/'SELECTED_FIELDS.json.gz',fields)
 dump(out/'SOURCE_INSTANCES.json',{'schema':'sampo_source_instances_v1','instances':instances,'missing_exact_keys':missing,'matching_declarations_per_key':dict(field_counts),
  'wording_provenance':RULES['source'],'source_literal_templates_not_formatted':True})
 dump(out/'COMPACT_PREFIXES.json',{'schema':'sampo_description_prefix_packet_v1','status':'READY_SOURCE_PACKET_NOT_SIGNAL','rules':RULES,'source_pin':inputs['CSV_expected_pin'],
  'selector':inputs['selector'],'fixed_alphabets':[{'id':a['id'],'characters':a['characters'],'ordering':a['ordering'],'UTF8_sha256':sha(a['characters'].encode())} for a in catalog],
  'counts':dict(counts),'cribs':packet})
 dump(out/'RESULT.json',{'schema':'sampo_crib_source_result_v1','status':'READY_SOURCE_PACKET_NOT_SIGNAL','counts':dict(counts),
  'matching_declarations_per_key':dict(field_counts),'missing_exact_keys':missing,'eligible_hypotheses_per_order':{a['id']:eligible_counts[a['id']] for a in catalog},
  'CSV_header':header,'source_pin':inputs['CSV_expected_pin'],'selector':inputs['selector'],'rules':RULES,
  'controls':readj(out/'CONTROL.json'),'source_script':inputs['source_script'],'source_unchanged_after_CSV':pin(pathlib.Path(__file__).resolve())['sha256']==inputs['source_script']['sha256'],
  'CSV_payload_read_count':1,'fullCSV_alphabet_cardinality_not_computed':True,'source_only_no_eye_key_execution':True})
 result=readj(out/'RESULT.json');assert result['source_unchanged_after_CSV']
 make_manifest(out)
 print(json.dumps({'stage':'extract','status':result['status'],'counts':dict(counts),'declarations_per_key':dict(field_counts),'eligible_per_order':result['eligible_hypotheses_per_order'],'source_unchanged':True}))


def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',choices=['prepare','extract','verify'],required=True)
 p.add_argument('--root',type=pathlib.Path,default=pathlib.Path('.'));p.add_argument('--out',type=pathlib.Path,required=True)
 a=p.parse_args();root=a.root.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(root,out)
 elif a.stage=='extract':extract(root,out)
 else:print(json.dumps({'stage':'verify',**verify(out)}))
if __name__=='__main__':main()
