"""Source-only October tablet XML/localization key preparation. Never opens Eye input.

Portable: python scripts/tier1_final_tablet_keys.py --repo . --stage index
          python scripts/tier1_final_tablet_keys.py --repo . --stage extract
Then --stage current resolves only English fields from the exact A18-pinned local
CSV; --stage finalize reports literal escapes without changing the source packet.
The archive stages deliberately record/verify an explicit payload whitelist first.
"""
from __future__ import annotations
import argparse
import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import unicodedata
import xml.etree.ElementTree as ET

OUT = 'results/tier1_final_tablet_keys_20261011'
WAK = 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
PRIOR = 'results/tier1_game_codebooks_20261010/INPUTS.json'
HELPER = 'scripts/tier1_keyword_autokey.py'
PACKET = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
CSV_MEMBER = 'data/translations/common.csv'
FULL_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
INDEX_SHA = 'a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83'
PRIOR_SHA = '61b4707d41d93099284fcdc6333a8b4d81ade51f64c8204de2f661dc6f8676a0'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
INVENTORY82 = ''.join(sorted(' '+'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+'abcdefghijklmnopqrstuvwxyz'+'0123456789'+'ÅÄÖåäö'+'. ,:;!?\'-"()/='.replace('. ','.')))
assert len(INVENTORY82) == len(set(INVENTORY82)) == 82
SELECTED = ['data/entities/items/books/'+n+'.xml' for n in
            ['base_book','base_forged']+['book_%02d'%i for i in range(11)]+
            ['book_all_spells','book_corpse','book_tree']]
DOCS = ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json','notes/GAME_MECHANISMS_LOCAL.md']

def sha(b): return hashlib.sha256(b).hexdigest()
def info(p):
    b=p.read_bytes()
    return {'bytes':len(b),'sha256':sha(b)}
def dump(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def pin(root,rel): return {'path':rel,**info(root/rel)}

def index(wak):
    size=wak.stat().st_size
    with wak.open('rb') as f:
        h=f.read(16)
        if len(h)!=16: raise ValueError('truncated WAK header')
        version,count,first,padding=struct.unpack('<4I',h)
        if (version,count,first,padding)!=(0,12144,654784,0) or size!=34614072:
            raise ValueError('not the receipt-attested October archive metadata')
        f.seek(0); b=f.read(first)
    if sha(b)!=INDEX_SHA: raise ValueError('October header/index pin mismatch')
    rows=[];names=set();cursor=16
    for _ in range(count):
        if cursor+12>first: raise ValueError('truncated entry')
        off,nbytes,n=struct.unpack_from('<3I',b,cursor);cursor+=12
        if cursor+n>first: raise ValueError('truncated member name')
        name=b[cursor:cursor+n].decode('utf-8');cursor+=n
        if name in names or not name.startswith('data/') or '..' in name.split('/') or off<first or off+nbytes>size:
            raise ValueError('invalid WAK metadata')
        names.add(name);rows.append({'member':name,'offset':off,'bytes':nbytes})
    if cursor!=first: raise ValueError('index endpoint mismatch')
    return rows,{'bytes':size,'entry_count':count,'header_index_bytes':first,'header_index_sha256':sha(b),
                 'full_sha256':FULL_SHA,'full_hash_recomputed':False,
                 'full_hash_attribution':PRIOR+'; stat, header and complete index matched its attested archive, selected bytes are separately pinned'}

def payload(wak,row):
    with wak.open('rb') as f:
        f.seek(row['offset']);b=f.read(row['bytes'])
    if len(b)!=row['bytes']: raise ValueError('truncated selected payload')
    return b

def guarded_normalize(root):
    p=root/HELPER;b=p.read_bytes()
    if sha(b)!=HELPER_SHA: raise ValueError('keyword helper source pin mismatch')
    tree=ast.parse(b.decode('utf-8'))
    defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='normalize']
    if len(defs)!=1: raise ValueError('normalization definition not unique')
    env={'unicodedata':unicodedata}
    exec(compile(ast.Module(body=defs,type_ignores=[]),HELPER+'::guarded normalize','exec'),env)
    assert env['normalize']('  Va\u0308ina\u0308mo\u0308inen\n')=='VÄINÄMÖINEN'
    return env['normalize']

def parse_xml(b,member):
    root=ET.fromstring(b)
    refs=[];literal=[];links=[]
    def walk(node,path):
        for field,value in sorted(node.attrib.items()):
            record={'member':member,'node':path,'field':field,'raw_value':value}
            if value.startswith('$'):
                role='title' if (node.tag in ('Entity','UIInfoComponent') and field=='name') or field in ('item_name','ui_name') else 'description' if field in ('ui_description','description','ui_description_extra') else 'other_localization_reference'
                refs.append({**record,'localization_key':value[1:],'role':role})
            elif field in ('name','item_name','ui_name','ui_description','description','ui_description_extra') and value:
                literal.append(record)
            if field in ('file','script_source_file','script_item_picked_up','script_physics_body_modified','script_throw_item','script_kick','script_damage_received','script_enabled_changed') or value.endswith('.lua'):
                links.append(record)
        for i,ch in enumerate(node):walk(ch,path+'/'+ch.tag+'['+str(i)+']')
    walk(root,root.tag)
    return {'member':member,'references':refs,'literal_named_fields':literal,'linked_paths_not_followed':links}

def fixtures():
    b=b'<Entity name="$book_00"><ItemComponent item_name="$book_00" ui_description="$book_00_description"/><Base file="data/entities/items/books/base_book.xml"/><LuaComponent script_source_file="do_not_read.lua"/></Entity>'
    x=parse_xml(b,'fixture.xml')
    assert [r['role'] for r in x['references']]==['title','title','description']
    assert len(x['linked_paths_not_followed'])==2
    assert x['references'][2]['localization_key']=='book_00_description'
    reader=list(csv.reader(io.StringIO('key,en,fi\nx,"literal, quote",sana\n')))
    assert reader[1][1]=='literal, quote'
    return {'XML_localization_fields':3,'XML_linked_paths_not_followed':2,'CSV_quoted_comma':True,'Eye_inputs':0,'cipher_trials':0}

def menu_metadata(rows):
    names={r['member'] for r in rows}
    candidates=[r for r in rows if r['member'].endswith('.xml') and re.search(r'(tablet|book)',r['member'],re.I)]
    chosen=[r for r in rows if r['member'] in SELECTED]
    assert len(chosen)==len(SELECTED)==16
    assert all(r['member'].startswith('data/entities/items/books/') for r in chosen)
    return {'selector':'all entity XML members in exact authored data/entities/items/books/ directory; excludes animal, particle and graphics XMLs',
            'filename_candidate_XMLs':candidates,'selected_entity_members':chosen,'selected_entity_count':len(chosen),
            'csv_member':CSV_MEMBER,'csv_present':CSV_MEMBER in names,
            'translation_named_index_entries':sum('translation' in n.lower() for n in names),
            'payload_permission_limit':25,'Lua_and_images_not_read':True,
            'explicit_payload_whitelist':SELECTED+[CSV_MEMBER]}

def manifest(out):
    rows=[]
    for p in sorted((out/'generated').rglob('*')):
        if p.is_file():rows.append({'path':p.relative_to(out).as_posix(),**info(p)})
    return rows

def initial_inputs(repo,out,rows,archive,allow):
    prior=pin(repo,PRIOR)
    if prior['sha256']!=PRIOR_SHA:raise ValueError('inherited October source receipt pin changed')
    x=load(repo/PRIOR)
    if x['archive']['sha256']!=FULL_SHA or x['archive']['entry_count']!=12144:raise ValueError('prior archive attestation mismatch')
    return {'schema':'tier1-final-tablet-keys-source-only-v1','date':'2026-10-11',
            'owned_paths':['scripts/tier1_final_tablet_keys.py',OUT+'/**'],
            'allowlisted_root_inputs':[pin(repo,r) for r in DOCS]+[prior,pin(repo,HELPER),pin(repo,PACKET)],
            'archive':{'path':WAK,**archive},'payload_allowlist_recorded_before_access':allow,
            'duplicate_preflight':'IDEAS authored-draft whole quotations and source-only selector differ from final localized XML-referenced fields; no cipher family executed here',
            'normalization':'unchanged guarded original normalize: NFC, uppercase, NFC, split/join whitespace; no punctuation or escape repairs',
            'inventory82':INVENTORY82,'literal_field_rule':'one referenced title or description CSV field is one key, no concatenations, word tokens or variants',
            'source_safeguards':{'Eye_inputs_opened':0,'cipher_trials':0,'Lua_game_native_execution':False,'network':False,'private_or_unlisted_inputs':False},
            'regenerate':['python scripts/tier1_final_tablet_keys.py --repo . --stage index','python scripts/tier1_final_tablet_keys.py --repo . --stage extract'],
            'dependencies':'Python standard library only; authorized cached WAK, original public packet and guarded normalization source',
            'seeds':None,'script_pin':info(Path(__file__)),
            'archive_identity_limit':'Inherited full WAK hash was not recomputed; byte length and complete header/index hash verified, all selected member bytes independently hashed'}

def extract(repo,out,rows,archive):
    inputs=load(out/'INPUTS.json');allow=load(out/'generated/ALLOWLIST.json')
    actual=menu_metadata(rows)
    if actual!=allow or inputs['archive']['header_index_sha256']!=archive['header_index_sha256']:
        raise ValueError('allowlist or archive metadata changed since index-only preparation')
    byname={r['member']:r for r in rows}
    records=[];pins=[]
    for name in SELECTED:
        row=byname[name];b=payload(repo/WAK,row)
        p=out/'generated/xml'/Path(name).name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        pins.append({**row,'sha256':sha(b),'payload_output':p.relative_to(out).as_posix()})
        records.append(parse_xml(b,name))
    normalize=guarded_normalize(repo)
    packet=load(repo/PACKET)
    if info(repo/PACKET)['sha256']!=PACKET_SHA or len(packet['keys'])!=1176:raise ValueError('public packet pin mismatch')
    assert len({normalize(x['normalized']) for x in packet['keys']})==1176
    refs=[r for x in records for r in x['references']]
    names={r['member'] for r in rows}
    if CSV_MEMBER in names:raise ValueError('unexpected October localization capacity: stop for explicit parser review')
    keys={'schema':'tier1-final-tablet-keys-source-packet-v1','date':'2026-10-11','keys':[],
          'key_count':0,'status':'UNCLEAR_SOURCE_CAPACITY','source_build':'October archive XML references only',
          'reason':'The complete October WAK index contains no data/translations/common.csv or translation-named member; actual localized title/description texts cannot be extracted from this allowed archive',
          'no_Finnish_column_claim':True,'Eye_inputs':0,'cipher_trials':0}
    dump(out/'generated/XML_REFERENCES.json',records)
    dump(out/'generated/KEYS_OCTOBER.json',keys)
    inputs.update({'selected_member_pins':pins,'guarded_helper_used':['normalize'],
                   'original_packet_count':1176,'fixtures':fixtures(),'generated_manifest':manifest(out)})
    result={'schema':'tier1-final-tablet-keys-source-preflight-v1','status':'UNCLEAR','is_cipher_SIGNAL':False,
            'numerical_line':{'index_entries':len(rows),'selected_entity_XMLs':len(records),
                              'localization_reference_occurrences':len(refs),'distinct_localization_keys':len({r['localization_key'] for r in refs}),
                              'October_translation_members':0,'final_October_literal_keys':0,'Eye_inputs':0,'cipher_trials':0},
            'references':records,'selected_member_pins':pins,
            'field_semantics':'XML Entity/name, ItemComponent/item_name and description fields structurally referenced; linked Lua not read or executed, base files inspected only when already in the recorded 16-member whitelist',
            'absence':{'member':CSV_MEMBER,'present_in_complete_index':False,'Finnish_column':'unavailable table; no language inferred'},
            'new_unique_keys':0,'original_packet_overlap':0,'unsupported_keys':0,
            'limits':['Archive absence does not exclude loose localization files or compiled/runtime assets outside the WAK',
                      'No final October wording or key is authenticated by XML reference keys alone',
                      'Draft orb_plan texts are not substituted; linked Lua and nonwhitelisted inheritance are not followed'],
            'generated_manifest':manifest(out),'regenerate':inputs['regenerate'],'script_pin':info(Path(__file__))}
    dump(out/'INPUTS.json',inputs);dump(out/'RESULT.json',result)
    print(json.dumps(result['numerical_line'],ensure_ascii=False))
    for r in refs:print(r['member'],r['node'],r['field'],r['raw_value'],r['role'])


LOCAL_RECEIPTS = ['results/tier1_translation_codebook_20261010/INPUTS.json','results/tier1_translation_codebook_20261010/RESULT.json']
LOCAL_PINS = ['912fb55909d9bb35f0cce4ab09f0333e063c6754e7021bb0b51919844a9d2873','96403be8fe5980d602772eec55db033fd875386848a0706b84436d33ef92c4ec']

def current_localization(repo,out):
    inputs=load(out/'INPUTS.json');result=load(out/'RESULT.json')
    records=load(out/'generated/XML_REFERENCES.json')
    if len(records)!=16 or result['numerical_line']['final_October_literal_keys']!=0:
        raise ValueError('current continuation requires completed exact October reference extraction')
    receipt_pins=[pin(repo,r) for r in LOCAL_RECEIPTS]
    if [r['sha256'] for r in receipt_pins]!=LOCAL_PINS:raise ValueError('A18 receipt pin changed')
    declared=load(repo/LOCAL_RECEIPTS[1])['current_source']
    matches=[r for r in load(repo/LOCAL_RECEIPTS[0])['exact_input_allowlist'] if r['path']==declared['path']]
    if len(matches)!=1 or matches[0]['sha256']!=declared['sha256']:raise ValueError('current source attestation mismatch')
    path=Path(declared['path'])
    source_pin={'path':str(path),'build':'current local install; not authenticated October wording','previous_attestation':declared}
    try:b=path.read_bytes()
    except OSError as exc:
        result['current_localization_continuation']={'status':'UNCLEAR_SOURCE_CAPACITY','path':str(path),'error_type':type(exc).__name__,'keys':0,'no_fallback':True}
        dump(out/'RESULT.json',result);print('CURRENT_CSV_UNREADABLE; stop without fallback');return
    if len(b)!=declared['size_bytes'] or sha(b)!=declared['sha256']:raise ValueError('current CSV no longer matches exact A18 pin; no fallback')
    source_pin.update({'bytes':len(b),'sha256':sha(b),'current_bytes_reverified':True})
    text=b.decode('utf-8-sig');lines=text.splitlines(keepends=True)
    offsets=[3 if b.startswith(b'\xef\xbb\xbf') else 0]
    for line in lines:offsets.append(offsets[-1]+len(line.encode('utf-8')))
    reader=csv.reader(io.StringIO(text));header=next(reader)
    if header.count('en')!=1:raise ValueError('exact English column unavailable')
    en=header.index('en');fi='fi' in header
    if fi:raise ValueError('unexpected Finnish column: no broadened language menu')
    refs=[r for item in records for r in item['references'] if r['role'] in ('title','description')]
    bykey={}
    for r in refs:bykey.setdefault(r['localization_key'],[]).append(r)
    selected=[];last_line=reader.line_num;data_rows=0
    for ordinal,row in enumerate(reader,1):
        start=last_line;end=reader.line_num;last_line=end;data_rows+=1
        if not row or row[0] not in bykey:continue
        if len(row)<=en:raise ValueError('short selected CSV row')
        raw=row[en]
        selected.append({'localization_key':row[0],'column':'en','column_index_zero_based':en,
                         'data_record_ordinal_one_based':ordinal,'CSV_physical_lines_one_based':[start+1,end],
                         'source_byte_range':[offsets[start],offsets[end]],
                         'source_record_bytes_sha256':sha(b[offsets[start]:offsets[end]]),
                         'literal':raw,'literal_UTF8_sha256':sha(raw.encode('utf-8')),
                         'XML_origins':bykey[row[0]]})
    normalize=guarded_normalize(repo);old=load(repo/PACKET)
    if info(repo/PACKET)['sha256']!=PACKET_SHA or len(old['keys'])!=1176:raise ValueError('original packet pin changed')
    prior={normalize(k['normalized']):k['id'] for k in old['keys']}
    keys=[];seen={};row_candidates=[]
    for row in selected:
        literal=row['literal'];norm=normalize(literal)
        candidate={'localization_key':row['localization_key'],'column':'en','raw_length':len(literal),'normalized_length':len(norm),
                   'literal_UTF8_sha256':row['literal_UTF8_sha256'],'normalized_UTF8_sha256':sha(norm.encode('utf-8')),
                   'role':sorted({r['role'] for r in row['XML_origins']}),
                   'source_data_record':row['data_record_ordinal_one_based'],'CSV_physical_lines_one_based':row['CSV_physical_lines_one_based'],
                   'source_byte_range':row['source_byte_range'],'source_record_bytes_sha256':row['source_record_bytes_sha256'],
                   'unsupported_characters':[{'character':c,'codepoint':'U+%04X'%ord(c),'count':norm.count(c)} for c in sorted(set(norm)-set(INVENTORY82))],
                   'complete82_primer_eligible':bool(norm) and all(c in INVENTORY82 for c in norm),
                   'original_packet_overlap_id':prior.get(norm),'literal_backslash_n_count':literal.count('\\n'),
                   'literal_markup_present':bool(re.search(r'<[^>]+>',literal))}
        if norm in seen:
            existing=keys[seen[norm]];existing['origins'].append({k:v for k,v in row.items() if k!='literal'})
            candidate['packet_key_id']=existing['id'];candidate['within_packet_alias']=True
        else:
            k={'id':'FT%03d'%(len(keys)+1),'literal':literal,'normalized':norm,
               'normalization_sha256':sha(norm.encode('utf-8')),'raw_length':len(literal),'normalized_length':len(norm),
               'literal_aliases':[literal],'origins':[{k:v for k,v in row.items() if k!='literal'}],
               'source_build':'current local-install English; XML reference from October archive',
               'complete82_primer_eligible':candidate['complete82_primer_eligible'],
               'unsupported_characters':candidate['unsupported_characters'],'original_packet_overlap_id':prior.get(norm)}
            seen[norm]=len(keys);keys.append(k);candidate['packet_key_id']=k['id'];candidate['within_packet_alias']=False
        row_candidates.append(candidate)
    found={r['localization_key'] for r in selected};missing=sorted(set(bykey)-found)
    counts={'requested_XML_reference_keys':len(bykey),'matched_CSV_records':len(selected),'distinct_matched_reference_keys':len(found),
            'missing_reference_keys':len(missing),'unique_normalized_literals':len(keys),'within_packet_alias_records':len(selected)-len(keys),
            'new_vs_original1176':sum(not k['original_packet_overlap_id'] for k in keys),
            'original_packet_overlaps':sum(bool(k['original_packet_overlap_id']) for k in keys),
            'complete82_primer_eligible':sum(k['complete82_primer_eligible'] for k in keys),
            'unsupported_primer_keys':sum(not k['complete82_primer_eligible'] for k in keys),
            'English_columns_used':1,'Finnish_column_present':False,'Eye_inputs':0,'cipher_trials':0}
    packet={'schema':'tier1-current-tablet-literal-key-packet-v1','date':'2026-10-11','status':'READY_SOURCE_PACKET_NOT_SIGNAL',
            'normalization':inputs['normalization'],'source_current_CSV':source_pin,'source_October_XMLs':inputs['selected_member_pins'],
            'build_limit':'Current English fields do not authenticate October wording; no Finnish table, translation, drafts or runtime unescaping used',
            'literal_field_policy':'CSV parser removes CSV syntax quoting only. Backslash escape sequences, markup and punctuation retained; no runtime interpretation verified',
            'key_count':len(keys),'counts':counts,'keys':keys,'missing_keys':missing,
            'keyword_grid_note':'Existing keyword grid mechanisms may ignore unsupported inventory characters under their own declared rules; no decoder or changed rule is computed here'}
    dump(out/'generated/CURRENT_EN_FIELDS.json',{'source':source_pin,'header_English_column':en,'Finnish_column_present':False,'rows':selected})
    dump(out/'generated/KEYS.json',packet)
    dump(out/'generated/CANDIDATE_COUNTS.json',row_candidates)
    (out/'generated/EXECUTED_SCRIPT_CURRENT.py').write_bytes(Path(__file__).read_bytes())
    inputs['archive_preextension_executed_source_pin']=inputs['script_pin']
    inputs['script_pin']=info(Path(__file__))
    inputs['allowlisted_root_inputs']+=receipt_pins
    inputs['current_CSV_source']=source_pin
    inputs['current_English_payload_selector_recorded_before_read']='Only 28 exact localization keys structurally extracted from the 16 previously whitelisted XMLs, English column only'
    inputs['regenerate'].append('python scripts/tier1_final_tablet_keys.py --repo . --stage current')
    inputs['generated_manifest']=manifest(out)
    result['current_localization_continuation']={'status':'READY_SOURCE_PACKET_NOT_SIGNAL','counts':counts,'candidates':row_candidates,
        'current_source':source_pin,'packet':'generated/KEYS.json','missing_keys':missing,
        'runtime_limit':'Literal CSV backslash escapes and markup preserved; no Lua or runtime display interpretation checked',
        'October_wording_limit':'Current source is separate; the original October localization absence remains UNCLEAR'}
    result['regenerate']=inputs['regenerate'];result['generated_manifest']=manifest(out);result['script_pin']=info(Path(__file__))
    dump(out/'INPUTS.json',inputs);dump(out/'RESULT.json',result)
    print(json.dumps(counts,ensure_ascii=False))
    for row in row_candidates:print(row['packet_key_id'],row['localization_key'],row['normalized_length'],row['complete82_primer_eligible'],row['original_packet_overlap_id'])


def finalize(repo,out):
    from collections import Counter
    inputs=load(out/'INPUTS.json');result=load(out/'RESULT.json');packet=load(out/'generated/KEYS.json')
    before=info(out/'generated/KEYS.json')
    rows=[];raw_total=Counter();normalized_total=Counter()
    for k in packet['keys']:
        raw=Counter('\\'+m.group(1) for m in re.finditer(r'\\(.)',k['literal'],re.S))
        norm=Counter('\\'+m.group(1) for m in re.finditer(r'\\(.)',k['normalized'],re.S))
        raw_total.update(raw);normalized_total.update(norm)
        if raw:
            rows.append({'packet_key_id':k['id'],'localization_key':k['origins'][0]['localization_key'],
                         'raw_backslash_forms':dict(raw),'normalized_backslash_forms':dict(norm),
                         'dangling_backslash':k['literal'].endswith('\\')})
    audit={'packet_pin':before,'field_count_with_backslash':len(rows),'raw_forms':dict(raw_total),
           'normalized_forms':dict(normalized_total),'rows':rows,'escape_decoding_or_substitution_applied':False,
           'scope':'Only already selected 28 English fields; no new CSV/native/runtime payload accessed'}
    assert raw_total==Counter({'\\n':78}) and normalized_total==Counter({'\\N':78})
    assert len(rows)==13 and not any(r['dangling_backslash'] for r in rows)
    assert info(out/'generated/KEYS.json')==before
    dump(out/'generated/ESCAPE_AUDIT.json',audit)
    executed={'index_and_XML_extract':info(out/'generated/EXECUTED_SCRIPT.py'),
              'current_CSV_resolution':info(out/'generated/EXECUTED_SCRIPT_CURRENT.py')}
    current=info(Path(__file__));executed['receipt_finalizer']=current
    (out/'generated/EXECUTED_SCRIPT_FINALIZER.py').write_bytes(Path(__file__).read_bytes())
    inputs['executed_source_pins']=executed
    inputs['script_pin']=current
    inputs['archive_reader_static_design_reference']={'path':'scripts/tier1_game_codebooks.py','bytes':23441,
        'sha256':'79f965d1bbd7953fcdda2acac096962f2515b50588adda28ef70024e0527ec32',
        'authority':'Exact S04 owned script named by INPUTS linked in IDEAS; imports and wak_index definition read statically only',
        'execution':'No whole module or source CLI executed; own bounded header/index implementation'}
    inputs['post_run_change']='Receipt-only finalizer adds source-read provenance, exact escape-form counts and final source pins; packet, XML extraction and localized fields unchanged'
    inputs['escape_audit']=audit
    commands=['python scripts/tier1_final_tablet_keys.py --repo . --stage '+stage for stage in ('index','extract','current','finalize')]
    inputs['regenerate']=commands;inputs['generated_manifest']=manifest(out)
    result['script_pin']=current;result['executed_source_pins']=executed
    result['overall_source_preparation_status']='READY_CURRENT_ENGLISH_SOURCE_PACKET_NOT_SIGNAL'
    result['current_localization_continuation']['escape_audit']=audit
    result['generated_manifest']=manifest(out);result['regenerate']=commands
    dump(out/'INPUTS.json',inputs);dump(out/'RESULT.json',result)
    print(json.dumps({'packet_unchanged':before,'literal_backslash_n':78,'other_escape_forms':0,'Eye_inputs':0,'cipher_trials':0}))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output',type=Path)
    parser.add_argument('--stage',choices=('index','extract','current','finalize'),required=True)
    args=parser.parse_args();repo=args.repo.resolve();out=(args.output or repo/OUT).resolve()
    out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
    if args.stage=='finalize':
        finalize(repo,out);return
    if args.stage=='current':
        current_localization(repo,out);return
    rows,archive=index(repo/WAK)
    if args.stage=='index':
        allow=menu_metadata(rows)
        dump(out/'generated/ALLOWLIST.json',allow)
        dump(out/'generated/INDEX.json',{'header_index':archive,'entries':rows})
        dump(out/'generated/FIXTURES.json',fixtures())
        (out/'generated/EXECUTED_SCRIPT.py').write_bytes(Path(__file__).read_bytes())
        inputs=initial_inputs(repo,out,rows,archive,allow)
        inputs['generated_manifest']=manifest(out)
        dump(out/'INPUTS.json',inputs)
        print(json.dumps({'allowlist_recorded':len(SELECTED),'csv_present':allow['csv_present'],'index_entries':len(rows),'Eye_inputs':0,'cipher_trials':0}))
    else:extract(repo,out,rows,archive)

if __name__=='__main__':main()
