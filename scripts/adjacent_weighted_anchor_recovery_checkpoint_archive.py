"""Portable opaque-byte/AST checkpoint; no scientific imports or replay.

The unpinned draft refuses all file access. After a separately reviewed build,
only ARCHIVE_SHA is installed. One outer packet supplies its byte-pinned closed
member descriptor. Embedded JSON remains opaque UTF8; only Python ASTs parse.
No live F/B/model/cache/DLL/private/ninth input is needed or opened.
"""
from __future__ import annotations
import ast
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

ARCHIVE_SHA = 'df657c651b510f8960a232095d31953b7032c5e590b8f11309b1db6446f88630'
ARCHIVE_PATH = 'data/generated/adjacent_weighted_anchor_recovery_checkpoint_archive.json'
MAX_DECODED = 33554432
MAX_PACKET = 50331648
MAX_SOURCE = 1048576
MAX_NUMERICAL = 8388608
CHUNK = 4194304
SCHEMA = 'weighted-anchor-recovery-byte-checkpoint-v1'
DESCRIPTOR_SCHEMA = 'weighted-anchor-recovery-byte-descriptor-v1'
CORE_MEMBERS = ('scratch/adjacent_language_scientific_strategy_audit.md', 'scratch/finnish_language_bound_model_independent.json', 'scratch/finnish_language_bound_model_independent_frozen.json', 'scratch/finnish_language_bound_model_root_terminal.json', 'scratch/finnish_language_suffix_fullsize_bestfirst.py', 'scratch/finnish_language_suffix_fullsize_checker_native.py', 'scratch/finnish_language_suffix_fullsize_compile.py', 'scratch/finnish_language_suffix_fullsize_compile_recipe.json', 'scratch/finnish_language_suffix_fullsize_compile_result.json', 'scratch/finnish_language_suffix_fullsize_compile_root_admission.json', 'scratch/finnish_language_suffix_fullsize_compile_root_review.json', 'scratch/finnish_language_suffix_fullsize_compile_root_terminal.json', 'scratch/finnish_language_suffix_fullsize_compile_started.json', 'scratch/finnish_language_suffix_fullsize_format.py', 'scratch/finnish_language_suffix_fullsize_independent.json', 'scratch/finnish_language_suffix_fullsize_independent.py', 'scratch/finnish_language_suffix_fullsize_independent_frozen.json', 'scratch/finnish_language_suffix_fullsize_native.py', 'scratch/finnish_language_suffix_fullsize_reader.py', 'scratch/finnish_language_suffix_fullsize_sealed_io.py', 'scratch/finnish_language_suffix_fullsize_trial.py', 'scratch/finnish_language_suffix_fullsize_trial_postcheck.py', 'scratch/finnish_language_suffix_fullsize_verify_root_admission.json', 'scratch/finnish_language_suffix_fullsize_verify_root_terminal.json', 'scratch/finnish_language_suffix_fullsize_verify_started.json', 'scratch/finnish_language_suffix_kernel.c', 'scratch/finnish_language_suffix_kernel_build_manifest.json', 'scratch/finnish_language_suffix_kernel_independent.c', 'scratch/finnish_language_weighted_anchor_recovery_bestfirst.py', 'scratch/finnish_language_weighted_anchor_recovery_controls.py', 'scratch/finnish_language_weighted_anchor_recovery_matching.py', 'scratch/finnish_language_weighted_anchor_recovery_post_frozen.json', 'scratch/finnish_language_weighted_anchor_recovery_post_root_admission.json', 'scratch/finnish_language_weighted_anchor_recovery_post_root_terminal.json', 'scratch/finnish_language_weighted_anchor_recovery_post_root_terminal_started.json', 'scratch/finnish_language_weighted_anchor_recovery_post_started.json', 'scratch/finnish_language_weighted_anchor_recovery_postcheck.json', 'scratch/finnish_language_weighted_anchor_recovery_postcheck.py', 'scratch/finnish_language_weighted_anchor_recovery_preplan.json', 'scratch/finnish_language_weighted_anchor_recovery_reader.py', 'scratch/finnish_language_weighted_anchor_recovery_recipe.json', 'scratch/finnish_language_weighted_anchor_recovery_result.json', 'scratch/finnish_language_weighted_anchor_recovery_root_admission.json', 'scratch/finnish_language_weighted_anchor_recovery_root_admission_started.json', 'scratch/finnish_language_weighted_anchor_recovery_root_review.json', 'scratch/finnish_language_weighted_anchor_recovery_root_terminal.json', 'scratch/finnish_language_weighted_anchor_recovery_root_terminal_started.json', 'scratch/finnish_language_weighted_anchor_recovery_sealed_io.py', 'scratch/finnish_language_weighted_anchor_recovery_started.json', 'scratch/finnish_language_weighted_anchor_recovery_trial.py', 'scratch/finnish_language_weighted_second_anchor.py', 'scratch/finnish_language_weighted_second_anchor_acceptance.json', 'scratch/finnish_language_weighted_second_anchor_audit.py', 'scratch/finnish_language_weighted_second_anchor_controls.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_checker_native.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_preplan.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_recipe.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_result.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_root_admission.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_root_review.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_root_terminal.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_root_terminal_started.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_started.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_format.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_independent.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_independent.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_independent_frozen.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_native.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_sealed_io.py', 'scratch/finnish_language_weighted_second_anchor_fullsize_verify_root_admission.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_verify_root_terminal.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_verify_root_terminal_started.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_verify_started.json', 'scratch/finnish_language_weighted_second_anchor_preplan.json', 'scratch/finnish_language_weighted_second_anchor_recipe.json', 'scratch/gate_weighted_anchor_recovery_stages.py', 'scratch/gate_weighted_second_anchor_fullsize_stages.py', 'scratch/language_suffix_native_build/checker_readobj.json', 'scratch/language_suffix_native_build/checker_undefined.json', 'scratch/language_suffix_native_build/producer_readobj.json', 'scratch/language_suffix_native_build/producer_undefined.json', 'scratch/language_weighted_anchor_recovery_implementation_note.md', 'scratch/language_weighted_anchor_recovery_post_source_peer_review.md', 'scratch/language_weighted_anchor_recovery_root_gate_implementation_note.md', 'scratch/language_weighted_anchor_recovery_root_gate_manual_review.json', 'scratch/language_weighted_anchor_recovery_root_gate_source_peer_review.md', 'scratch/language_weighted_anchor_recovery_root_preparation_scope.json', 'scratch/language_weighted_anchor_recovery_search_source_peer_review.md', 'scratch/language_weighted_second_anchor_design.md', 'scratch/language_weighted_second_anchor_fullsize_audit_source_peer_review.md', 'scratch/language_weighted_second_anchor_fullsize_compile_source_peer_review.md', 'scratch/language_weighted_second_anchor_fullsize_independent_design.md', 'scratch/language_weighted_second_anchor_fullsize_independent_source_preparation.json', 'scratch/language_weighted_second_anchor_fullsize_producer_design.md', 'scratch/language_weighted_second_anchor_fullsize_query_design.md', 'scratch/language_weighted_second_anchor_fullsize_recovery_design.md', 'scratch/language_weighted_second_anchor_fullsize_root_gate_manual_review.json', 'scratch/language_weighted_second_anchor_fullsize_root_gate_source_review.md', 'scratch/language_weighted_second_anchor_fullsize_root_preparation_scope.json', 'scratch/language_weighted_second_anchor_fullsize_source_note.md', 'scratch/language_weighted_second_anchor_independent.md', 'scratch/review_weighted_anchor_recovery_sources.py', 'scratch/review_weighted_second_anchor_fullsize_sources.py')
POST_RESULT = 'scratch/finnish_language_weighted_anchor_recovery_postcheck.json'
POST_FAILURE = 'scratch/finnish_language_weighted_anchor_recovery_post_failure.json'
OPTIONAL_ROOT_FAILURES = tuple('scratch/finnish_language_weighted_anchor_recovery_'+s for s in (
    'root_admission_failure.json','root_terminal_failure.json','post_root_terminal_failure.json'))
OPAQUE_NUMERICAL = ('scratch/finnish_language_bound_model_independent.json', 'scratch/finnish_language_suffix_fullsize_compile_result.json', 'scratch/finnish_language_suffix_fullsize_independent.json', 'scratch/finnish_language_weighted_anchor_recovery_post_failure.json', 'scratch/finnish_language_weighted_anchor_recovery_postcheck.json', 'scratch/finnish_language_weighted_anchor_recovery_result.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_compile_result.json', 'scratch/finnish_language_weighted_second_anchor_fullsize_independent.json')
OMITTED_PAYLOADS = {'scratch/finnish_language_bound_model.json': {'sha256': '522b796768d02f68d1a7710f4cb7a6a2715dd47a94ad6fb554f36a9386d517c9', 'size_bytes': 14755872}, 'scratch/finnish_language_fixture_public.json': {'sha256': '72c1274b5bf92c4399cdad4aa6526bbe91692f46359aed143ade698e52ebaf72', 'size_bytes': 9857}, 'scratch/language_suffix_fullsize_index.json': {'sha256': 'fa9d1bb070dc3e6a83983b7f839eff2474972fc5e63fefe2851033ff1f3bf068', 'size_bytes': 17554}, 'scratch/language_suffix_fullsize_row_ledger.bin': {'sha256': 'a2f23d7aeb6cd6a38bc8a40fc0937c1482cbd165ec87896a328300bd60108223', 'size_bytes': 59008}, 'scratch/language_suffix_fullsize_table.bin': {'sha256': '28038df3d9f7f81024e6cc479c694e6c9ee5d81771a8216cee12c55f921d724f', 'size_bytes': 960558448}, 'scratch/language_weighted_second_anchor_fullsize_index.json': {'sha256': 'ff855e643ea59d3f24a8b66d32f82010e4b3df6d8fa28b4bec3b1e40a4a47a04', 'size_bytes': 12467}, 'scratch/language_weighted_second_anchor_fullsize_row_ledger.bin': {'sha256': '20cab20a4518c48ed51224ada478e51ac0654f0e02d99a2ab47994889c069abb', 'size_bytes': 59008}, 'scratch/language_weighted_second_anchor_fullsize_table.bin': {'sha256': '200a60958495161155e621fc46ff56781c18e67b9eeeb7dfd993cf50275af9b2', 'size_bytes': 960558448}}
DEFAULT_POLICY = {'packet_JSON_decodes':1,'nested_member_JSON_decodes':0,'member_source_execution':False,
    'member_python_AST_only':True,'scientific_or_owner_imports':False,'DP_search_matching_or_cell_queries':False,
    'live_payload_or_DLL_reads_hashes_copies':False,'private_ninth_count_raw_or_external_source_reads':False}

class IntegrityError(ValueError):
    pass

def require(test, message):
    if not test: raise IntegrityError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def sha64(value):
    return type(value) is str and len(value)==64 and all(c in '0123456789abcdef' for c in value)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')

def unique(pairs):
    result={}
    for name,value in pairs:
        require(name not in result,'Duplicate outer JSON key.'); result[name]=value
    return result

def exact(actual, expected, message):
    require(canonical(actual)==canonical(expected),message)

def identity(info):
    return (info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,getattr(info,'st_birthtime_ns',None))

def check_held(stream,path,before):
    require(identity(os.fstat(stream.fileno()))==before==identity(path.stat()),'Held/path identity changed.')

def descriptor_check(value):
    require(type(value) is dict and set(value)=={'schema','member_map','member_count','decoded_member_bytes',
        'base64_value_bytes','python_source_count','maximum_decoded_member_total_bytes','maximum_outer_JSON_bytes',
        'omitted_payloads','claims','provenance_boundary','default_policy'},'Closed descriptor shape.')
    require(value['schema']==DESCRIPTOR_SCHEMA,'Descriptor schema.')
    exact(value['omitted_payloads'],OMITTED_PAYLOADS,'Eight omitted payload declarations only.')
    exact(value['default_policy'],DEFAULT_POLICY,'Byte/AST-only default policy.')
    require(type(value['maximum_decoded_member_total_bytes']) is int and value['maximum_decoded_member_total_bytes']==MAX_DECODED and
        type(value['maximum_outer_JSON_bytes']) is int and value['maximum_outer_JSON_bytes']==MAX_PACKET,'Fixed total caps.')
    members=value['member_map']; require(type(members) is dict,'Member descriptor map.')
    expected=set(CORE_MEMBERS); choices=set(members)&{POST_RESULT,POST_FAILURE}
    require(len(choices)==1,'Exactly one success or preserved failed-post receipt.')
    if POST_FAILURE in choices: expected.remove(POST_RESULT); expected.add(POST_FAILURE)
    expected.update(set(members)&set(OPTIONAL_ROOT_FAILURES))
    require(set(members)==expected,'Finite closed checkpoint paths.')
    require(type(value['member_count']) is int and value['member_count']==len(members),'Exact checkpoint count.')
    decoded=encoded=python=0
    for name,item in members.items():
        require(type(item) is dict and set(item)=={'size_bytes','sha256','maximum_bytes'},'Member descriptor shape.')
        maximum=MAX_NUMERICAL if name in OPAQUE_NUMERICAL else MAX_SOURCE
        require(type(item['size_bytes']) is int and 0<item['size_bytes']<=maximum and
            type(item['maximum_bytes']) is int and item['maximum_bytes']==maximum and sha64(item['sha256']),'Member extent/pin.')
        decoded+=item['size_bytes']; encoded+=4*((item['size_bytes']+2)//3); python+=name.endswith('.py')
    require(decoded<=MAX_DECODED and value['decoded_member_bytes']==decoded and type(value['decoded_member_bytes']) is int and
        value['base64_value_bytes']==encoded and type(value['base64_value_bytes']) is int and
        value['python_source_count']==python and type(value['python_source_count']) is int,'Exact descriptor extent/AST census.')
    claims=value['claims']; require(type(claims) is dict,'Captured accepted-status capsule.')
    require(claims['all_nine_Eye_messages_solved'] is False and claims['full_language_recovery_gate_passed'] is False and
        claims['planted_key_equality_or_plaintext_uniqueness_established'] is False and
        claims['live_F_B_caches_or_model_preserved'] is False and claims['numerical_proof_replayed_by_default'] is False,
        'Narrow unresolved capacity checkpoint claims.')
    require(claims['recovery_or_capacity_status'] in ('PUBLIC_COMPATIBLE_KEY','UNKNOWN','FAILED_POSITIVE_FIXTURE_CONTROL',
        'FAILED_PROVENANCE_ONLY','FAILED_POSTCHECK','FAILED_ROOT_GATE'),'Accepted public classification only.')
    boundary=value['provenance_boundary']; require(type(boundary) is dict and
        boundary['complete_historical_transitive_evidence_closure'] is False and
        boundary['scientific_reproduction_from_this_packet_alone'] is False and
        boundary['current_stage_byte_identity_and_source_AST_only'] is True,'Incomplete inherited/protected provenance disclosure.')
    return members

def packet_check(blob):
    packet=json.loads(blob.decode('utf-8'),object_pairs_hook=unique,
        parse_constant=lambda c:(_ for _ in ()).throw(IntegrityError(c)))
    require(type(packet) is dict and set(packet)=={'schema','status','encoding','descriptor','descriptor_sha256',
        'construction_context','members'},'Closed outer packet shape.')
    require(packet['schema']==SCHEMA and packet['status']=='PRESERVED_BYTE_CHECKPOINT' and
        packet['encoding']=='canonical-base64-exact-original-utf8-v1','Packet type/encoding.')
    description=packet['descriptor']; pins=descriptor_check(description)
    require(sha64(packet['descriptor_sha256']) and sha(canonical(description))==packet['descriptor_sha256'],
        'Canonical descriptor commitment; whole archive pin supplies authority.')
    context=packet['construction_context']
    require(type(context) is dict and set(context)=={'plan_sha256','root_review_sha256','build_admission_sha256',
        'build_started_sha256','descriptor_sha256','source_bindings'},'Construction context shape only.')
    require(context['descriptor_sha256']==packet['descriptor_sha256'] and all(sha64(context[k]) for k in
        ('plan_sha256','root_review_sha256','build_admission_sha256','build_started_sha256')),'Construction identity links.')
    bindings=context['source_bindings']; require(type(bindings) is dict and 1<=len(bindings)<=16 and
        all(type(n) is str and n.startswith('scratch/') and ':' not in n and '\\' not in n and
            '..' not in PurePosixPath(n).parts and n not in OMITTED_PAYLOADS and sha64(pin) for n,pin in bindings.items()),
        'Small construction cohort pins; not a complete historical authority proof.')
    records=packet['members']; require(type(records) is dict and set(records)==set(pins),'Closed embedded member paths.')
    decoded=encoded=python=0
    for name,expected in pins.items():
        record=records[name]
        require(type(record) is dict and set(record)=={'base64','size_bytes','sha256'},'Opaque member record shape.')
        exact({k:record[k] for k in ('size_bytes','sha256')},{k:expected[k] for k in ('size_bytes','sha256')},'Opaque member pin/extent.')
        text=record['base64']; require(type(text) is str and len(text)==4*((expected['size_bytes']+2)//3),'Base64 text extent.')
        wire=text.encode('ascii'); raw=base64.b64decode(wire,validate=True)
        require(base64.b64encode(raw)==wire and len(raw)==expected['size_bytes'] and sha(raw)==expected['sha256'],
            'Canonical base64/exact original byte hash.')
        source=raw.decode('utf-8')
        if name.endswith('.py'): ast.parse(source,filename=name); python+=1
        decoded+=len(raw); encoded+=len(wire); require(decoded<=MAX_DECODED,'Streaming decoded sum cap.')
    require(decoded==description['decoded_member_bytes'] and encoded==description['base64_value_bytes'] and
        python==description['python_source_count'],'Actual byte/AST census.')
    return {'member_count':len(records),'decoded_member_bytes':decoded,'base64_value_bytes':encoded,
        'python_AST_parses':python,'nested_JSON_member_parses':0,'source_imports_or_execution':0,
        'descriptor_sha256':packet['descriptor_sha256'],'captured_public_classification':description['claims']['recovery_or_capacity_status']}

def verify():
    require(not sys.flags.optimize,'Optimized Python refused.')
    require(sha64(ARCHIVE_SHA),'Unpinned source draft refuses all file reads.')
    root=Path(__file__).resolve().parents[1]; path=root/ARCHIVE_PATH
    path.resolve().relative_to(root.resolve())
    read_calls=0
    with path.open('rb') as stream:
        info=os.fstat(stream.fileno()); require(stat.S_ISREG(info.st_mode) and 0<info.st_size<=MAX_PACKET,'Packet regular bounded extent.')
        before=identity(info); check_held(stream,path,before)
        chunks=[]; remaining=info.st_size
        while remaining:
            block=stream.read(min(CHUNK,remaining)); read_calls+=1
            require(bool(block),'Packet ended early.'); chunks.append(block); remaining-=len(block)
        require(stream.read(1)==b'','Packet trailing bytes.'); read_calls+=1
        blob=b''.join(chunks); chunks=None
        require(len(blob)==info.st_size and sha(blob)==ARCHIVE_SHA,'Exact installed whole packet hash.')
        check_held(stream,path,before); result=packet_check(blob); check_held(stream,path,before)
    return {'schema':'weighted-anchor-recovery-byte-integrity-result-v1','status':'PASS','mode':'BYTE_AST_INTEGRITY_ONLY',
        'packet_sha256':ARCHIVE_SHA,'packet_files_opened':1,'packet_JSON_reads':1,'packet_bytes':len(blob),
        'bounded_packet_read_calls_including_EOF':read_calls,'members':result,'live_payload_reads_or_hashes':0,
        'complete_historical_transitive_evidence_closure':False,'scientific_replay':False,'all_nine_Eye_messages_solved':False}

def main():
    try:
        require(len(sys.argv)==1,'Default accepts no rebuild/runtime arguments.')
        result=verify()
    except Exception as exc:
        print(json.dumps({'status':'FAILED','error':type(exc).__name__+': '+str(exc)},sort_keys=True)); return 1
    print(json.dumps(result,sort_keys=True)); return 0

if __name__=='__main__':
    raise SystemExit(main())
