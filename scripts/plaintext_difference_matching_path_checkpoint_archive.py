"""SOURCE-only candidate portable matching/path checkpoint BYTE/UTF8/AST checker.

ARCHIVE_SHA remains None until ROOT builds and admits the exact archive. This
program then opens one standalone packet only; it never extracts, imports or
executes its members, parses nested member JSON, or replays scientific proof.
Four numerical bodies remain byte/UTF8 opaque. No live ledger, source, RAW,
cache, private or ninth input is read. Current-stage evidence preservation
is not a claim of complete transitive historical provenance.
"""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE='data/generated/plaintext_difference_matching_path_checkpoint_archive.json'
ARCHIVE_SHA='d492c8ee9039fbcd2897220a046c76a7639f291f8b5204747e8b53b4ae7f4687'
MAX_SOURCE_BYTES=1048576
MAX_MEMBER_BYTES=8388608
MAX_DECODED_BYTES=33554432
MAX_ARCHIVE_BYTES=50331648
CALIBRATION_COHORT=('scratch/plaintext_difference_matching_path_core.py', 'scratch/plaintext_difference_matching_path_verify.py', 'scratch/plaintext_difference_matching_path_controls.py', 'scratch/plaintext_difference_matching_path_independent_controls.py', 'scratch/plaintext_difference_matching_path_calibration_stage_design.md', 'scratch/plaintext_difference_matching_path_calibration_trial.py')
ACTUAL_COHORT=('scratch/plaintext_difference_matching_path_core.py', 'scratch/plaintext_difference_matching_path_verify.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_matching_path_actual_stage_design.md', 'scratch/plaintext_difference_matching_path_actual_trial.py', 'scratch/plaintext_difference_matching_path_actual_post.py')
SCIENTIFIC_UNION=('scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_matching_path_actual_post.py', 'scratch/plaintext_difference_matching_path_actual_stage_design.md', 'scratch/plaintext_difference_matching_path_actual_trial.py', 'scratch/plaintext_difference_matching_path_calibration_stage_design.md', 'scratch/plaintext_difference_matching_path_calibration_trial.py', 'scratch/plaintext_difference_matching_path_controls.py', 'scratch/plaintext_difference_matching_path_core.py', 'scratch/plaintext_difference_matching_path_independent_controls.py', 'scratch/plaintext_difference_matching_path_verify.py')
NORMATIVE_PATHS=('scratch/plaintext_difference_matching_path_source_note.md', 'scratch/plaintext_difference_matching_path_source_review.md', 'scratch/plaintext_difference_matching_path_pure_source_contract.md', 'scratch/plaintext_difference_matching_path_four_source_review.md')
SOURCE_REVIEWS=('scratch/plaintext_difference_matching_path_calibration_driver_source_review.md', 'scratch/plaintext_difference_matching_path_actual_source_review.md')
HELPERS=('scratch/freeze_plaintext_difference_matching_path_calibration.py', 'scratch/accept_plaintext_difference_matching_path_calibration.py', 'scratch/register_plaintext_difference_matching_path_calibration.py', 'scratch/freeze_plaintext_difference_matching_path_actual.py', 'scratch/accept_plaintext_difference_matching_path_actual.py', 'scratch/register_plaintext_difference_matching_path_actual.py')
CALIBRATION_AUTHORITIES=('scratch/plaintext_difference_matching_path_calibration_recipe.json', 'scratch/plaintext_difference_matching_path_calibration_admission.json', 'scratch/plaintext_difference_matching_path_calibration_started.json', 'scratch/plaintext_difference_matching_path_calibration_result.json', 'scratch/plaintext_difference_matching_path_calibration_root_started.json', 'scratch/plaintext_difference_matching_path_calibration_root_terminal.json')
ACTUAL_AUTHORITIES=('scratch/plaintext_difference_matching_path_actual_recipe.json', 'scratch/plaintext_difference_matching_path_actual_admission.json', 'scratch/plaintext_difference_matching_path_actual_trial_started.json', 'scratch/plaintext_difference_matching_path_actual_trial_result.json', 'scratch/plaintext_difference_matching_path_actual_post_started.json', 'scratch/plaintext_difference_matching_path_actual_post_result.json', 'scratch/plaintext_difference_matching_path_actual_root_started.json', 'scratch/plaintext_difference_matching_path_actual_root_terminal.json')
PUBLIC='results/plaintext_difference_matching_path_actual_certificate.json'
MEMBER_PATHS=('results/plaintext_difference_matching_path_actual_certificate.json', 'scratch/accept_plaintext_difference_matching_path_actual.py', 'scratch/accept_plaintext_difference_matching_path_calibration.py', 'scratch/freeze_plaintext_difference_matching_path_actual.py', 'scratch/freeze_plaintext_difference_matching_path_calibration.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_matching_path_actual_admission.json', 'scratch/plaintext_difference_matching_path_actual_post.py', 'scratch/plaintext_difference_matching_path_actual_post_result.json', 'scratch/plaintext_difference_matching_path_actual_post_started.json', 'scratch/plaintext_difference_matching_path_actual_recipe.json', 'scratch/plaintext_difference_matching_path_actual_root_started.json', 'scratch/plaintext_difference_matching_path_actual_root_terminal.json', 'scratch/plaintext_difference_matching_path_actual_source_review.md', 'scratch/plaintext_difference_matching_path_actual_stage_design.md', 'scratch/plaintext_difference_matching_path_actual_trial.py', 'scratch/plaintext_difference_matching_path_actual_trial_result.json', 'scratch/plaintext_difference_matching_path_actual_trial_started.json', 'scratch/plaintext_difference_matching_path_calibration_admission.json', 'scratch/plaintext_difference_matching_path_calibration_driver_source_review.md', 'scratch/plaintext_difference_matching_path_calibration_recipe.json', 'scratch/plaintext_difference_matching_path_calibration_result.json', 'scratch/plaintext_difference_matching_path_calibration_root_started.json', 'scratch/plaintext_difference_matching_path_calibration_root_terminal.json', 'scratch/plaintext_difference_matching_path_calibration_stage_design.md', 'scratch/plaintext_difference_matching_path_calibration_started.json', 'scratch/plaintext_difference_matching_path_calibration_trial.py', 'scratch/plaintext_difference_matching_path_controls.py', 'scratch/plaintext_difference_matching_path_core.py', 'scratch/plaintext_difference_matching_path_four_source_review.md', 'scratch/plaintext_difference_matching_path_independent_controls.py', 'scratch/plaintext_difference_matching_path_pure_source_contract.md', 'scratch/plaintext_difference_matching_path_source_note.md', 'scratch/plaintext_difference_matching_path_source_review.md', 'scratch/plaintext_difference_matching_path_verify.py', 'scratch/register_plaintext_difference_matching_path_actual.py', 'scratch/register_plaintext_difference_matching_path_calibration.py')
OPAQUE_NUMERICAL=('scratch/plaintext_difference_matching_path_calibration_result.json', 'scratch/plaintext_difference_matching_path_actual_trial_result.json', 'scratch/plaintext_difference_matching_path_actual_post_result.json', 'results/plaintext_difference_matching_path_actual_certificate.json')
FIXED_CLAIMS={'member_count': 37, 'python_ast_count': 14, 'opaque_numerical_member_count': 4, 'current_stage_byte_preservation_only': True, 'complete_transitive_historical_provenance_claimed': False, 'numerical_proof_or_witness_recomputed': False, 'scientific_members_executed': False, 'member_numerical_JSON_parsed': False, 'RAW_private_or_ninth_payload_copied': False, 'key_or_plaintext_recovered_by_checkpoint': False, 'all_nine_Eye_messages_solved': False}


def require(condition,message):
    if not condition:raise ValueError(message)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def digest(value):
    require(type(value) is str and len(value)==64 and
            all(c in '0123456789abcdef' for c in value),'Typed lowercase SHA256')
    return value


def canonical(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),
                       ensure_ascii=True,allow_nan=False)+'\n').encode('ascii')


def unique_object(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,'No duplicate JSON keys');result[key]=value
    return result


def invalid_constant(value):
    raise ValueError('Nonfinite JSON constant: '+value)


def safe_path(value):
    require(type(value) is str and value and '\\' not in value and ':' not in value and
            not value.startswith('/') and all(p not in ('','.','..') for p in value.split('/')),
            'Safe closed portable member path')
    path=PurePosixPath(value)
    require(not path.is_absolute() and path.as_posix()==value,'Canonical relative path')
    return value


def identity(value):
    result=(value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns)
    if hasattr(value,'st_birthtime'):result+=(value.st_birthtime,)
    return result


def descriptor(value,path,maximum):
    require(type(value) is dict and set(value)=={'path','sha256','size_bytes'} and
            value['path']==path and type(value['size_bytes']) is int and
            0<value['size_bytes']<=maximum,'Exact bounded descriptor')
    digest(value['sha256']);return value


def byte_packet_check(blob):
    require(type(blob) is bytes and 0<len(blob)<=MAX_ARCHIVE_BYTES,'Outer byte ceiling')
    packet=json.loads(blob.decode('utf-8',errors='strict'),object_pairs_hook=unique_object,
                      parse_constant=invalid_constant)
    require(type(packet) is dict and set(packet)=={'schema','members','claims',
            'accepted_calibration_terminal','accepted_actual_terminal',
            'total_decoded_bytes','python_member_count'},'Closed checkpoint outer7')
    require(packet['schema']=='plaintext-difference-matching-path-checkpoint-archive-v1' and
            canonical(packet)==blob,'Canonical LF packet identity')
    require(canonical(packet['claims'])==canonical(FIXED_CLAIMS),'Exact byte-only preservation claims')
    rows=packet['members']
    require(type(rows) is list and len(rows)==37,'Exactly37 UTF8 members')
    require(all(type(row) is dict and set(row)=={'path','sha256','size_bytes','encoding','body_base64'}
                for row in rows),'Closed member5 shape')
    require([row['path'] for row in rows]==list(MEMBER_PATHS),'Exact sorted closed manifest')
    decoded_total=0;python_count=0;descriptors={}
    for row in rows:
        path=safe_path(row['path']);maximum=MAX_MEMBER_BYTES if path in OPAQUE_NUMERICAL else MAX_SOURCE_BYTES
        pin=descriptor({k:row[k] for k in ('path','sha256','size_bytes')},path,maximum)
        require(row['encoding']=='base64' and type(row['body_base64']) is str and
                row['body_base64'].isascii() and
                len(row['body_base64'])==4*((pin['size_bytes']+2)//3),'Exact base64 extent')
        require(decoded_total+pin['size_bytes']<=MAX_DECODED_BYTES,'Cumulative decoded ceiling')
        owned=base64.b64decode(row['body_base64'],validate=True)
        require(len(owned)==pin['size_bytes'] and sha(owned)==pin['sha256'] and
                base64.b64encode(owned).decode('ascii')==row['body_base64'],'Canonical byte/hash identity')
        text=owned.decode('utf-8',errors='strict')
        if path.endswith('.py'):
            ast.parse(text,filename=path);python_count+=1
        # Numerical and authority JSON member bodies are never parsed.
        descriptors[path]=pin;decoded_total+=len(owned)
    require(type(packet['total_decoded_bytes']) is int and packet['total_decoded_bytes']==decoded_total and
            type(packet['python_member_count']) is int and packet['python_member_count']==python_count==14,
            'Exact byte/AST census')
    for field,path in (('accepted_calibration_terminal',CALIBRATION_AUTHORITIES[-1]),
                       ('accepted_actual_terminal',ACTUAL_AUTHORITIES[-1])):
        require(descriptor(packet[field],path,MAX_SOURCE_BYTES)==descriptors[path],
                'Outer authority descriptor equals preserved byte member')
    return {'status':'PASS_BYTE_UTF8_AST_ONLY','members':37,'python_asts':14,
            'opaque_numerical_members':4,'decoded_bytes':decoded_total,
            'member_JSON_parses':0,'scientific_execution':False,
            'key_or_plaintext_recovered':False,'all_nine_Eye_messages_solved':False}


def verify():
    digest(ARCHIVE_SHA)  # prospective None must fail before any file opening.
    require(type(ARCHIVE) is str and safe_path(ARCHIVE)==ARCHIVE,'Closed archive path')
    path=ROOT/ARCHIVE;handle=None
    try:
        handle=path.open('rb');before=os.fstat(handle.fileno())
        require(stat.S_ISREG(before.st_mode) and 0<before.st_size<=MAX_ARCHIVE_BYTES,
                'Regular bounded archive')
        original=identity(before);require(identity(path.stat())==original,'Initial held/path identity')
        blob=handle.read(before.st_size+1)
        require(len(blob)==before.st_size and handle.read(1)==b'' and sha(blob)==ARCHIVE_SHA and
                identity(os.fstat(handle.fileno()))==original,'Complete stable pinned outer read')
        result=byte_packet_check(blob)
        require(identity(os.fstat(handle.fileno()))==original and identity(path.stat())==original,
                'Final held/path identity before seal')
        handle.seek(0);digest_state=hashlib.sha256();total=0
        while total<original[2]:
            block=handle.read(min(65536,original[2]-total));require(block,'Short final archive seal')
            total+=len(block);digest_state.update(block)
        require(total==original[2] and handle.read(1)==b'' and digest_state.hexdigest()==ARCHIVE_SHA and
                identity(os.fstat(handle.fileno()))==original and identity(path.stat())==original,
                'Finite final whole archive seal')
        handle.close();handle=None
        result['outer_archive_opens']=1;result['outer_archive_json_parses']=1
        result['outer_archive_final_hash_seals']=1
        return result
    finally:
        if handle is not None:handle.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.parse_args()
    print(json.dumps(verify(),sort_keys=True));return 0


if __name__=='__main__':
    raise SystemExit(main())
