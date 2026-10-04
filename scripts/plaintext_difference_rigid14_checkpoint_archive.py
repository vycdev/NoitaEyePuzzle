"""Portable rigid14 checkpoint BYTE/UTF8/AST integrity only.

One pinned archive is opened. Its48 immutable members are checked without
extracting or executing them. Five numerical JSON bodies are UTF8/hash opaque;
only closed small authority metadata is interpreted. No graph proof, control,
RAW, private or ninth payload is replayed. Historical referenced commitments
not in this closed current-stage checkpoint are not a transitive closure claim.
"""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE='data/generated/plaintext_difference_rigid14_checkpoint_archive.json'
ARCHIVE_SHA='2b5704d8d29afd8f3c530760dc0724906913fb4eacceac83f1c66242b1d0c4b0'
MAX_ARCHIVE_BYTES=8388608
MAX_SOURCE_AUTHORITY_BYTES=1048576
CALIBRATION_PREFIX = 'scratch/plaintext_difference_rigid14_calibration_'
ACTUAL_PREFIX = 'scratch/plaintext_difference_rigid14_actual_'
PUBLIC = 'results/plaintext_difference_rigid14_actual_certificate.json'
CALIBRATION_COHORT = ('scratch/plaintext_difference_rigid14_core.py', 'scratch/plaintext_difference_rigid14_verify.py', 'scratch/plaintext_difference_rigid14_controls.py', 'scratch/plaintext_difference_rigid14_independent_controls.py', 'scratch/plaintext_difference_rigid14_zero_partner_source_design.md', 'scratch/plaintext_difference_rigid14_calibration_stage_design.md', 'scratch/plaintext_difference_rigid14_calibration_trial.py', 'scratch/plaintext_difference_rigid14_calibration_postcheck.py')
ACTUAL_COHORT = ('scratch/plaintext_difference_rigid14_core.py', 'scratch/plaintext_difference_rigid14_verify.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_rigid14_actual_stage_design.md', 'scratch/plaintext_difference_rigid14_actual_trial.py', 'scratch/plaintext_difference_rigid14_actual_postcheck.py')
COHORT = ('scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_rigid14_actual_postcheck.py', 'scratch/plaintext_difference_rigid14_actual_stage_design.md', 'scratch/plaintext_difference_rigid14_actual_trial.py', 'scratch/plaintext_difference_rigid14_calibration_postcheck.py', 'scratch/plaintext_difference_rigid14_calibration_stage_design.md', 'scratch/plaintext_difference_rigid14_calibration_trial.py', 'scratch/plaintext_difference_rigid14_controls.py', 'scratch/plaintext_difference_rigid14_core.py', 'scratch/plaintext_difference_rigid14_independent_controls.py', 'scratch/plaintext_difference_rigid14_verify.py', 'scratch/plaintext_difference_rigid14_zero_partner_source_design.md')
HELPERS = ('scratch/freeze_plaintext_difference_rigid14_calibration.py', 'scratch/accept_plaintext_difference_rigid14_calibration_trial.py', 'scratch/finish_plaintext_difference_rigid14_calibration_post.py', 'scratch/register_plaintext_difference_rigid14_calibration.py', 'scratch/freeze_plaintext_difference_rigid14_actual.py', 'scratch/accept_plaintext_difference_rigid14_actual_trial.py', 'scratch/finish_plaintext_difference_rigid14_actual_post.py', 'scratch/register_plaintext_difference_rigid14_actual.py')
OTHER = ('scratch/plaintext_difference_rigid14_calibration_driver_source_review.md', 'scratch/plaintext_difference_rigid14_actual_driver_source_review.md', 'scratch/plaintext_difference_rigid14_pure_source_review.md', 'scratch/freeze_plaintext_difference_rigid14_calibration.py', 'scratch/accept_plaintext_difference_rigid14_calibration_trial.py', 'scratch/finish_plaintext_difference_rigid14_calibration_post.py', 'scratch/register_plaintext_difference_rigid14_calibration.py', 'scratch/freeze_plaintext_difference_rigid14_actual.py', 'scratch/accept_plaintext_difference_rigid14_actual_trial.py', 'scratch/finish_plaintext_difference_rigid14_actual_post.py', 'scratch/register_plaintext_difference_rigid14_actual.py', 'scratch/plaintext_difference_rigid14_calibration_recipe.json', 'scratch/plaintext_difference_rigid14_calibration_trial_admission.json', 'scratch/plaintext_difference_rigid14_calibration_trial_started.json', 'scratch/plaintext_difference_rigid14_calibration_trial_result.json', 'scratch/plaintext_difference_rigid14_calibration_trial_root_started.json', 'scratch/plaintext_difference_rigid14_calibration_trial_root_terminal.json', 'scratch/plaintext_difference_rigid14_calibration_post_frozen.json', 'scratch/plaintext_difference_rigid14_calibration_post_admission.json', 'scratch/plaintext_difference_rigid14_calibration_post_started.json', 'scratch/plaintext_difference_rigid14_calibration_post_result.json', 'scratch/plaintext_difference_rigid14_calibration_post_root_started.json', 'scratch/plaintext_difference_rigid14_calibration_post_root_terminal.json', 'scratch/plaintext_difference_rigid14_actual_recipe.json', 'scratch/plaintext_difference_rigid14_actual_trial_admission.json', 'scratch/plaintext_difference_rigid14_actual_trial_started.json', 'scratch/plaintext_difference_rigid14_actual_trial_result.json', 'scratch/plaintext_difference_rigid14_actual_trial_root_started.json', 'scratch/plaintext_difference_rigid14_actual_trial_root_terminal.json', 'scratch/plaintext_difference_rigid14_actual_post_frozen.json', 'scratch/plaintext_difference_rigid14_actual_post_admission.json', 'scratch/plaintext_difference_rigid14_actual_post_started.json', 'scratch/plaintext_difference_rigid14_actual_post_result.json', 'scratch/plaintext_difference_rigid14_actual_post_root_started.json', 'scratch/plaintext_difference_rigid14_actual_post_root_terminal.json', 'results/plaintext_difference_rigid14_actual_certificate.json')
MEMBER_PATHS = ('results/plaintext_difference_rigid14_actual_certificate.json', 'scratch/accept_plaintext_difference_rigid14_actual_trial.py', 'scratch/accept_plaintext_difference_rigid14_calibration_trial.py', 'scratch/finish_plaintext_difference_rigid14_actual_post.py', 'scratch/finish_plaintext_difference_rigid14_calibration_post.py', 'scratch/freeze_plaintext_difference_rigid14_actual.py', 'scratch/freeze_plaintext_difference_rigid14_calibration.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_rigid14_actual_driver_source_review.md', 'scratch/plaintext_difference_rigid14_actual_post_admission.json', 'scratch/plaintext_difference_rigid14_actual_post_frozen.json', 'scratch/plaintext_difference_rigid14_actual_post_result.json', 'scratch/plaintext_difference_rigid14_actual_post_root_started.json', 'scratch/plaintext_difference_rigid14_actual_post_root_terminal.json', 'scratch/plaintext_difference_rigid14_actual_post_started.json', 'scratch/plaintext_difference_rigid14_actual_postcheck.py', 'scratch/plaintext_difference_rigid14_actual_recipe.json', 'scratch/plaintext_difference_rigid14_actual_stage_design.md', 'scratch/plaintext_difference_rigid14_actual_trial.py', 'scratch/plaintext_difference_rigid14_actual_trial_admission.json', 'scratch/plaintext_difference_rigid14_actual_trial_result.json', 'scratch/plaintext_difference_rigid14_actual_trial_root_started.json', 'scratch/plaintext_difference_rigid14_actual_trial_root_terminal.json', 'scratch/plaintext_difference_rigid14_actual_trial_started.json', 'scratch/plaintext_difference_rigid14_calibration_driver_source_review.md', 'scratch/plaintext_difference_rigid14_calibration_post_admission.json', 'scratch/plaintext_difference_rigid14_calibration_post_frozen.json', 'scratch/plaintext_difference_rigid14_calibration_post_result.json', 'scratch/plaintext_difference_rigid14_calibration_post_root_started.json', 'scratch/plaintext_difference_rigid14_calibration_post_root_terminal.json', 'scratch/plaintext_difference_rigid14_calibration_post_started.json', 'scratch/plaintext_difference_rigid14_calibration_postcheck.py', 'scratch/plaintext_difference_rigid14_calibration_recipe.json', 'scratch/plaintext_difference_rigid14_calibration_stage_design.md', 'scratch/plaintext_difference_rigid14_calibration_trial.py', 'scratch/plaintext_difference_rigid14_calibration_trial_admission.json', 'scratch/plaintext_difference_rigid14_calibration_trial_result.json', 'scratch/plaintext_difference_rigid14_calibration_trial_root_started.json', 'scratch/plaintext_difference_rigid14_calibration_trial_root_terminal.json', 'scratch/plaintext_difference_rigid14_calibration_trial_started.json', 'scratch/plaintext_difference_rigid14_controls.py', 'scratch/plaintext_difference_rigid14_core.py', 'scratch/plaintext_difference_rigid14_independent_controls.py', 'scratch/plaintext_difference_rigid14_pure_source_review.md', 'scratch/plaintext_difference_rigid14_verify.py', 'scratch/plaintext_difference_rigid14_zero_partner_source_design.md', 'scratch/register_plaintext_difference_rigid14_actual.py', 'scratch/register_plaintext_difference_rigid14_calibration.py')
OPAQUE_NUMERICAL = ('scratch/plaintext_difference_rigid14_calibration_trial_result.json', 'scratch/plaintext_difference_rigid14_calibration_post_result.json', 'scratch/plaintext_difference_rigid14_actual_trial_result.json', 'scratch/plaintext_difference_rigid14_actual_post_result.json', 'results/plaintext_difference_rigid14_actual_certificate.json')
CALIBRATION_CONFIG = {'stage': 'pure_fixed_rigid14_common_zero_graph_controls_only', 'profiles': [{'profile': 'toy7', 'universe': 7, 'target': 4, 'degree_cap': 3}, {'profile': 'production83', 'universe': 83, 'target': 14, 'degree_cap': 27}], 'case_names': ['toy7_empty', 'toy7_two_triangles', 'toy7_complete_offdiagonal', 'toy7_bidirected_chain', 'production83_empty', 'production83_seven_pairs', 'production83_partner_closure_trap'], 'expected_case_statuses': ['NECESSARY_NONEMPTY', 'EXCLUDED_ALL_ZERO_HYPOTHESES', 'EXCLUDED_ALL_ZERO_HYPOTHESES', 'NECESSARY_NONEMPTY', 'NECESSARY_NONEMPTY', 'NECESSARY_NONEMPTY', 'EXCLUDED_ALL_ZERO_HYPOTHESES'], 'case_count': 7, 'toy_case_count': 4, 'production_case_count': 3, 'core_calls': 7, 'literal_oracle_calls': 4, 'literal_oracle_candidates_per_case': 105, 'literal_oracle_candidates': 420, 'core_record_max_bytes': 1048576, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912, 'fixed_graph_predicate_only': True, 'actual_input_or_private_or_ninth_used': False, 'actual_graph_stage_admitted': False, 'key_or_plaintext_recovered': False, 'all_nine_Eye_messages_solved': False}
ACTUAL_CONFIG = {'stage': 'first_eight_fixed_rigid14_common_zero_graph_filter', 'model': 'one_common_fixed_function_of_neighboring_plaintext_rank_difference', 'modulus': 83, 'rank_book': [0, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58], 'body_names': ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4'], 'body_lengths': [98, 102, 117, 101, 136, 123, 118, 119], 'body_events': 914, 'interior_events': 906, 'graph_edge_occurrences': 898, 'requires_fresh_83_interior_label_premise': True, 'profile': 'production83', 'target': 14, 'degree_cap': 27, 'core_calls': 1, 'graph_edges': 'body_i_to_body_i_plus_1_for_i_ge_1', 'first_output_edges_used': False, 'cross_body_or_wraparound_edges': False, 'unrestricted_per_body_first_memory_seeds': True, 'zero_interior_increments_legal': True, 'prior_graph_witness_or_result_or_plaintext_template_used': False, 'core_record_max_bytes': 1048576, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912, 'record_policy': 'FULL_ALL_ZERO_RECORD_OR_NECESSARY_WITNESS_UNKNOWN_DISCARDS_ALL_PROOF', 'record_overflow_policy': 'UNKNOWN_FAILURE_NO_EXCLUSION_NO_RETRY', 'raw': {'path': 'data/raw/ngraham_trigrams.csv', 'size_bytes': 3714, 'sha256': '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'}, 'actual_ninth_numeric_decode': False, 'necessary_condition_only': True, 'selected_mechanism_or_meaningful_plaintext_established': False, 'key_or_plaintext_recovered': False, 'all_nine_Eye_messages_solved': False}
CALIBRATION_ACCEPTANCE = {'path': 'scratch/plaintext_difference_rigid14_calibration_post_root_terminal.json', 'sha256': 'b65918427f1bde253b6ee9762857c57fa0df566f09cde4cf3a4501df9e451bf1', 'size_bytes': 4947}
CALIBRATION_TERMINAL_FIELDS = ('schema', 'status', 'actual_exit_code', 'actual_terminal_chunk', 'recipe_sha256', 'sources', 'config', 'post_result', 'post_started', 'post_admission', 'post_frozen', 'trial_result', 'trial_started', 'trial_admission', 'trial_root_terminal', 'root_started', 'record_verifier_calls', 'case_count', 'toy_case_count', 'production_case_count', 'literal_oracle_calls', 'literal_oracle_candidates', 'accepted_case_statuses', 'independent_predicate_calibration_accepted', 'actual_input_or_private_or_ninth_used', 'actual_graph_stage_admitted', 'key_or_plaintext_recovered', 'all_nine_Eye_messages_solved', 'owner_core_loaded_by_ROOT', 'ROOT_scientific_code_executed')
ACTUAL_TERMINAL_FIELDS = ('schema', 'status', 'outcome', 'captured_graph_status', 'recipe_sha256', 'sources', 'config', 'source_review', 'helper_source', 'calibration_acceptance', 'certificate', 'post_result', 'post_started', 'post_admission', 'post_frozen', 'trial_result', 'trial_started', 'trial_admission', 'trial_root_terminal', 'trial_root_started', 'root_started', 'actual_exit_code', 'actual_terminal_chunk', 'independent_result_check_accepted', 'complete_zero_hypothesis_predicate_verified', 'fixed_model_exclusion_checked', 'necessary_graph_witness_checked', 'complete_model_compatibility_checked', 'unknown_is_not_exclusion', 'necessary_condition_only', 'actual_ninth_numeric_decode', 'selected_mechanism_or_meaningful_plaintext_established', 'key_or_plaintext_recovered', 'all_nine_Eye_messages_solved', 'producer_core_loaded_by_ROOT', 'ROOT_scientific_code_executed')
OUTCOMES = {'EXCLUDED_ALL_ZERO_HYPOTHESES': 'EXCLUDED_RESTRICTED_MODEL', 'NECESSARY_NONEMPTY': 'NECESSARY_NONEMPTY_FIXED_MODEL', 'UNKNOWN_RECORD_SIZE_CAP': 'UNKNOWN_LIMIT'}
PURE_REVIEW = {'path': 'scratch/plaintext_difference_rigid14_pure_source_review.md', 'sha256': '128ab9944b48be478cb02842ef57fa839e397c011bcbde902df987d552161580', 'size_bytes': 7868}
CAL_TRIAL_ROOT_FIELDS = ('schema', 'status', 'actual_exit_code', 'actual_terminal_chunk', 'recipe_sha256', 'sources', 'trial_result', 'trial_started', 'trial_admission', 'root_started', 'calibration_controls_status', 'case_count', 'independent_verification_pending', 'actual_input_or_private_or_ninth_used', 'key_or_plaintext_recovered', 'all_nine_Eye_messages_solved')
ACTUAL_TRIAL_ROOT_FIELDS = ('schema', 'status', 'actual_exit_code', 'actual_terminal_chunk', 'recipe_sha256', 'sources', 'trial_result', 'trial_started', 'trial_admission', 'root_started', 'calibration_acceptance', 'graph_record_status', 'core_calls', 'independent_verification_pending', 'actual_ninth_numeric_decode', 'key_or_plaintext_recovered', 'all_nine_Eye_messages_solved')

def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def digest_string(value):
    require(type(value) is str and len(value) == 64 and
            all(character in '0123456789abcdef' for character in value), 'Typed SHA256')
    return value


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'),
                       ensure_ascii=True, allow_nan=False) + '\n').encode('ascii')


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key')
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError('Nonfinite JSON constant: ' + value)


def parse_json(blob):
    return json.loads(blob.decode('utf-8', errors='strict'),
                      object_pairs_hook=unique_object, parse_constant=invalid_constant)


def safe_path(value):
    require(type(value) is str and value and '\\' not in value and ':' not in value and
            not value.startswith('/') and all(part not in ('', '.', '..')
                                             for part in value.split('/')), 'Safe relative path')
    path = PurePosixPath(value)
    require(not path.is_absolute() and path.as_posix() == value, 'Canonical member path')
    reserved = {'con', 'prn', 'aux', 'nul'}
    reserved.update('com' + str(number) for number in range(1, 10))
    reserved.update('lpt' + str(number) for number in range(1, 10))
    for part in path.parts:
        require(not part.endswith(('.', ' ')) and part.split('.')[0].casefold() not in reserved,
                'Portable Windows member component')
    return path


def file_identity(value):
    result = (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns)
    if hasattr(value, 'st_birthtime'):
        result += (value.st_birthtime,)
    return result


class HeldArchive:
    def __init__(self):
        digest_string(ARCHIVE_SHA)
        self.path = ROOT / ARCHIVE
        self.handle = None
        try:
            self.handle = self.path.open('rb')
            before = os.fstat(self.handle.fileno())
            require(stat.S_ISREG(before.st_mode) and 0 < before.st_size <= MAX_ARCHIVE_BYTES,
                    'Regular archive within8MiB')
            self.initial = file_identity(before)
            require(file_identity(self.path.stat()) == self.initial, 'Initial archive path/handle')
            self.blob = self.handle.read(before.st_size + 1)
            require(len(self.blob) == before.st_size and self.handle.read(1) == b'' and
                    sha(self.blob) == ARCHIVE_SHA, 'Exact bounded archive hash/extent')
            require(file_identity(os.fstat(self.handle.fileno())) == self.initial,
                    'Stable initial archive read')
        except BaseException:
            self.close()
            raise

    def finish(self):
        require(file_identity(os.fstat(self.handle.fileno())) == self.initial and
                file_identity(self.path.stat()) == self.initial, 'Final archive identity')
        self.handle.seek(0)
        remaining, digest = self.initial[2], hashlib.sha256()
        while remaining:
            block = self.handle.read(min(65536, remaining))
            require(block, 'Short final archive read')
            remaining -= len(block)
            digest.update(block)
        require(self.handle.read(1) == b'' and digest.hexdigest() == ARCHIVE_SHA,
                'Final complete archive hash')
        require(file_identity(os.fstat(self.handle.fileno())) == self.initial and
                file_identity(self.path.stat()) == self.initial, 'Stable final archive read')

    def close(self):
        if self.handle is not None:
            self.handle.close()
            self.handle = None


def member_descriptor(path, members):
    blob = members[path]
    return {'path': path, 'sha256': sha(blob), 'size_bytes': len(blob)}


def authority(path, members, schema):
    require(path not in OPAQUE_NUMERICAL and len(members[path]) <= MAX_SOURCE_AUTHORITY_BYTES,
            'Only small authority JSON is interpreted')
    value = parse_json(members[path])
    require(type(value) is dict and value.get('schema') == schema and
            canonical(value) == members[path], 'Canonical LF authority and schema: ' + path)
    return value


def descriptor_link(value, path, members):
    require(type(value) is dict and set(value) == {'path', 'sha256', 'size_bytes'} and
            type(value.get('size_bytes')) is int and value == member_descriptor(path, members),
            'Archived descriptor link: ' + path)


def typed_terminal(value, status):
    require(type(value.get('actual_exit_code')) is int and value['actual_exit_code'] == 0 and
            value.get('status') == status, 'Captured successful typed root terminal')
    chunk = value.get('actual_terminal_chunk')
    require(type(chunk) is str and chunk.isascii() and 0 < len(chunk) <= 128,
            'Captured typed terminal chunk')


def exact(value, expected, message):
    require(type(value) is type(expected), message + ': exact type')
    if type(expected) is dict:
        require(set(value) == set(expected), message + ': exact fields')
        for key in expected:
            exact(value[key], expected[key], message)
    elif type(expected) is list:
        require(len(value) == len(expected), message + ': exact extent')
        for current,wanted in zip(value,expected):
            exact(current,wanted,message)
    else:
        require(value == expected,message + ': exact value')


def closed(value, fields, message):
    require(type(value) is dict and set(value) == set(fields), message)


def validate_stage(prefix,cohort,config,members,calibration,actual):
    """Small authority byte-links and scopes only; numerical bodies never parse."""
    schema=prefix.replace('scratch/','').replace('_','-').rstrip('-')
    recipe=authority(prefix+'recipe.json',members,schema+'-recipe-v1')
    closed(recipe,{'schema','config','sources','source_review'}|({'calibration_acceptance'} if actual else set()),'Closed recipe')
    exact(recipe['config'],config,'Archived fixed configuration')
    sources=recipe['sources']
    require(type(sources) is dict and set(sources)==set(cohort),'Closed archived source cohort')
    for path,row in sources.items():
        exact(row,{'sha256':sha(members[path]),'size_bytes':len(members[path])},'Science source byte pin')
    descriptor_link(recipe['source_review'],prefix+'driver_source_review.md',members)
    if actual:descriptor_link(recipe['calibration_acceptance'],CALIBRATION_PREFIX+'post_root_terminal.json',members)
    recipe_sha=sha(members[prefix+'recipe.json'])
    acceptance=member_descriptor(CALIBRATION_PREFIX+'post_root_terminal.json',members)
    admission=authority(prefix+'trial_admission.json',members,schema+'-trial-admission-v1')
    wanted={'schema':schema+'-trial-admission-v1','recipe_sha256':recipe_sha,'sources':sources,
        'source_review_complete':True,'one_trial_only':True}
    if actual:wanted.update({'calibration_acceptance':acceptance,'actual_ninth_numeric_decode':False})
    else:wanted['actual_input_or_private_or_ninth_used']=False
    exact(admission,wanted,'Archived trial admission scope')
    trial_started=authority(prefix+'trial_started.json',members,schema+'-trial-started-v1')
    wanted={'schema':schema+'-trial-started-v1','recipe_sha256':recipe_sha,
        'admission_sha256':sha(members[prefix+'trial_admission.json']),'sources':sources,'config':config}
    if actual:wanted.update({'calibration_acceptance':acceptance,'data_and_custom_science_follow_this_marker':True,'actual_ninth_numeric_decode':False})
    else:wanted.update({'custom_calibration_follows_this_marker':True,'actual_input_or_private_or_ninth_used':False})
    exact(trial_started,wanted,'Archived trial STARTED')
    frozen=authority(prefix+'post_frozen.json',members,schema+'-post-frozen-v1')
    closed(frozen,{'schema','recipe_sha256','sources','trial_result','trial_started','trial_admission','root_terminal'}|({'calibration_acceptance'} if actual else set()),'Closed post freeze')
    exact(frozen['recipe_sha256'],recipe_sha,'Frozen recipe byte pin');exact(frozen['sources'],sources,'Frozen source byte pins')
    for field,suffix in (('trial_result','trial_result.json'),('trial_started','trial_started.json'),('trial_admission','trial_admission.json'),('root_terminal','trial_root_terminal.json')):
        descriptor_link(frozen[field],prefix+suffix,members)
    if actual:exact(frozen['calibration_acceptance'],acceptance,'Frozen cal acceptance byte pin')
    roottrial=authority(prefix+'trial_root_terminal.json',members,schema+'-trial-root-terminal-v1')
    closed(roottrial,ACTUAL_TRIAL_ROOT_FIELDS if actual else CAL_TRIAL_ROOT_FIELDS,'Closed trial ROOT terminal')
    typed_terminal(roottrial,'ACCEPTED_COMPLETE_TRIAL')
    exact(roottrial['recipe_sha256'],recipe_sha,'Trial ROOT recipe');exact(roottrial['sources'],sources,'Trial ROOT sources')
    for field in ('trial_result','trial_started','trial_admission'):exact(roottrial[field],frozen[field],'Trial ROOT descriptor:'+field)
    descriptor_link(roottrial['root_started'],prefix+'trial_root_started.json',members)
    require(roottrial['independent_verification_pending'] is True and roottrial['key_or_plaintext_recovered'] is False and roottrial['all_nine_Eye_messages_solved'] is False,'Trial ROOT limited scope')
    if actual:
        require(type(roottrial['graph_record_status']) is str and roottrial['graph_record_status'] in OUTCOMES and roottrial['core_calls']==1 and type(roottrial['core_calls']) is int and roottrial['actual_ninth_numeric_decode'] is False,'Generic actual ROOT capture')
        exact(roottrial['calibration_acceptance'],acceptance,'Trial ROOT calibration')
    else:
        require(roottrial['calibration_controls_status']=='PASS FIXED_RIGID14_CONTROLS' and roottrial['case_count']==7 and type(roottrial['case_count']) is int and roottrial['actual_input_or_private_or_ninth_used'] is False,'Fixed calibration ROOT capture')
    root_started=authority(prefix+'trial_root_started.json',members,schema+'-trial-root-started-v1')
    exact(root_started,{'schema':schema+'-trial-root-started-v1','actual_exit_code':0,
        'actual_terminal_chunk':roottrial['actual_terminal_chunk'],'recipe_sha256':recipe_sha,
        'expected_result_sha256':frozen['trial_result']['sha256'],'expected_result_size_bytes':frozen['trial_result']['size_bytes'],
        'numerical_result_inspection_follows_this_marker':True},'Trial ROOT prior numeric boundary')
    postadmit=authority(prefix+'post_admission.json',members,schema+'-post-admission-v1')
    wanted={'schema':schema+'-post-admission-v1','post_frozen_sha256':sha(members[prefix+'post_frozen.json']),
        'recipe_sha256':recipe_sha,'sources':sources,'one_post_only':True}
    if actual:wanted.update({'calibration_acceptance':acceptance,'actual_ninth_numeric_decode':False})
    else:wanted['actual_input_or_private_or_ninth_used']=False
    exact(postadmit,wanted,'Archived post admission')
    poststarted=authority(prefix+'post_started.json',members,schema+'-post-started-v1')
    wanted={'schema':schema+'-post-started-v1','recipe_sha256':recipe_sha,
        'post_frozen_sha256':sha(members[prefix+'post_frozen.json']),
        'admission_sha256':sha(members[prefix+'post_admission.json']),'sources':sources,'config':config}
    if actual:wanted.update({'calibration_acceptance':acceptance,'data_and_custom_science_follow_this_marker':True,'actual_ninth_numeric_decode':False})
    else:wanted.update({'custom_calibration_and_numerical_result_access_follows_this_marker':True,'actual_input_or_private_or_ninth_used':False})
    exact(poststarted,wanted,'Archived post STARTED')
    terminal=authority(prefix+'post_root_terminal.json',members,schema+'-post-root-terminal-v1')
    closed(terminal,ACTUAL_TERMINAL_FIELDS if actual else CALIBRATION_TERMINAL_FIELDS,'Closed accepted post terminal')
    typed_terminal(terminal,'ACCEPTED_INDEPENDENT_RIGID14_ACTUAL_RESULT' if actual else 'ACCEPTED_INDEPENDENT_RIGID14_CALIBRATION')
    exact(terminal['recipe_sha256'],recipe_sha,'Final ROOT recipe byte pin');exact(terminal['sources'],sources,'Final ROOT source byte pins');exact(terminal['config'],config,'Final ROOT config')
    for field,suffix in (('post_result','post_result.json'),('post_started','post_started.json'),('post_admission','post_admission.json'),('post_frozen','post_frozen.json'),('trial_result','trial_result.json'),('trial_started','trial_started.json'),('trial_admission','trial_admission.json'),('trial_root_terminal','trial_root_terminal.json'),('root_started','post_root_started.json')):
        descriptor_link(terminal[field],prefix+suffix,members)
    if actual:
        descriptor_link(terminal['trial_root_started'],prefix+'trial_root_started.json',members)
        descriptor_link(terminal['source_review'],prefix+'driver_source_review.md',members)
        descriptor_link(terminal['helper_source'],'scratch/finish_plaintext_difference_rigid14_actual_post.py',members)
        descriptor_link(terminal['certificate'],PUBLIC,members)
        exact(terminal['calibration_acceptance'],acceptance,'Actual final cal gate')
        captured=terminal['captured_graph_status'];require(type(captured) is str and captured in OUTCOMES,'Generic graph outcome enum')
        exact(captured,roottrial['graph_record_status'],'Final and pending captured outcome link')
        exact(terminal['outcome'],OUTCOMES[captured],'Generic outcome class')
        for field,value in {'independent_result_check_accepted':True,
            'complete_zero_hypothesis_predicate_verified':captured!='UNKNOWN_RECORD_SIZE_CAP',
            'fixed_model_exclusion_checked':captured=='EXCLUDED_ALL_ZERO_HYPOTHESES',
            'necessary_graph_witness_checked':captured=='NECESSARY_NONEMPTY',
            'complete_model_compatibility_checked':False,'unknown_is_not_exclusion':True,
            'necessary_condition_only':True,'actual_ninth_numeric_decode':False,
            'selected_mechanism_or_meaningful_plaintext_established':False,
            'key_or_plaintext_recovered':False,'all_nine_Eye_messages_solved':False,
            'producer_core_loaded_by_ROOT':False,'ROOT_scientific_code_executed':False}.items():
            exact(terminal[field],value,'Preserved necessary-only accepted scope:'+field)
    else:
        for field,value in {'record_verifier_calls':7,'case_count':7,'toy_case_count':4,'production_case_count':3,
            'literal_oracle_calls':4,'literal_oracle_candidates':420,
            'accepted_case_statuses':CALIBRATION_CONFIG['expected_case_statuses'],
            'independent_predicate_calibration_accepted':True,'actual_input_or_private_or_ninth_used':False,
            'actual_graph_stage_admitted':False,'key_or_plaintext_recovered':False,
            'all_nine_Eye_messages_solved':False,'owner_core_loaded_by_ROOT':False,'ROOT_scientific_code_executed':False}.items():
            exact(terminal[field],value,'Preserved fixed-control accepted scope:'+field)
    postroot=authority(prefix+'post_root_started.json',members,schema+'-post-root-started-v1')
    exact(postroot,{'schema':schema+'-post-root-started-v1','actual_exit_code':0,
        'actual_terminal_chunk':terminal['actual_terminal_chunk'],'recipe_sha256':recipe_sha,
        'expected_post_result_sha256':terminal['post_result']['sha256'],
        'expected_post_result_size_bytes':terminal['post_result']['size_bytes'],
        'numerical_post_and_trial_inspection_follows_this_marker':True},'Final ROOT numerical boundary')
    return terminal


def validate_authority_links(members,metadata):
    descriptor_link(CALIBRATION_ACCEPTANCE,CALIBRATION_PREFIX+'post_root_terminal.json',members)
    calibration=validate_stage(CALIBRATION_PREFIX,CALIBRATION_COHORT,CALIBRATION_CONFIG,members,None,False)
    actual=validate_stage(ACTUAL_PREFIX,ACTUAL_COHORT,ACTUAL_CONFIG,members,calibration,True)
    descriptor_link(metadata['independent_post_root_terminal'],ACTUAL_PREFIX+'post_root_terminal.json',members)
    descriptor_link(PURE_REVIEW,PURE_REVIEW['path'],members)
    return {'small_authority_records_byte_linked':20,'captured_graph_status':actual['captured_graph_status'],
        'preserved_outcome_class':actual['outcome'],'science_sources':12,'source_reviews':3,
        'historical_transitive_provenance_complete':False}


def validate_archive(blob):
    archive = parse_json(blob)
    require(type(archive) is dict and set(archive) ==
            {'schema', 'member_count', 'decoded_bytes', 'members', 'metadata'} and
            archive['schema'] == 'plaintext-difference-rigid14-checkpoint-archive-v1' and
            canonical(archive) == blob, 'Exact canonical LF archive schema')
    metadata = archive['metadata']
    require(type(metadata) is dict and set(metadata) == {
                'scope', 'science_executed_during_construction',
                'raw_CSV_or_private_or_ninth_payload_included',
                'independent_post_root_terminal', 'all_nine_Eye_messages_solved'} and
            metadata['scope'] == 'BYTE_UTF8_PRESERVATION_ONLY' and
            metadata['science_executed_during_construction'] is False and
            metadata['raw_CSV_or_private_or_ninth_payload_included'] is False and
            metadata['all_nine_Eye_messages_solved'] is False, 'Exact byte-preservation metadata')
    records = archive['members']
    require(type(records) is list and len(records) == 48 and
            type(archive['member_count']) is int and archive['member_count'] == 48,
            'Exactly48 archived members')
    paths = [record.get('path') if type(record) is dict else None for record in records]
    require(paths == list(MEMBER_PATHS) and len(set(paths)) == 48 and
            len({path.casefold() for path in paths}) == 48, 'Exact sorted portable path whitelist')
    members, decoded_bytes, python_count = {}, 0, 0
    for record in records:
        require(set(record) == {'path', 'sha256', 'size_bytes', 'base64'}, 'Exact member fields')
        path = record['path']
        safe_path(path)
        maximum = MAX_ARCHIVE_BYTES if path in OPAQUE_NUMERICAL else MAX_SOURCE_AUTHORITY_BYTES
        require(type(record['size_bytes']) is int and 0 < record['size_bytes'] <= maximum,
                'Member byte ceiling')
        digest_string(record['sha256'])
        encoded = record['base64']
        require(type(encoded) is str and encoded.isascii() and
                len(encoded) == 4 * ((record['size_bytes'] + 2) // 3), 'Bounded base64 extent')
        raw = base64.b64decode(encoded.encode('ascii'), validate=True)
        require(len(raw) == record['size_bytes'] and sha(raw) == record['sha256'] and
                base64.b64encode(raw).decode('ascii') == encoded, 'Exact member bytes/hash/base64')
        raw.decode('utf-8', errors='strict')
        if path.endswith('.py'):
            ast.parse(raw, filename=path)
            python_count += 1
        members[path] = raw
        decoded_bytes += len(raw)
        require(decoded_bytes <= MAX_ARCHIVE_BYTES, 'Total decoded-member byte ceiling')
    require(type(archive['decoded_bytes']) is int and archive['decoded_bytes'] == decoded_bytes,
            'Exact decoded extent total')
    require(python_count == 17, 'Exactly seventeen Python AST members')
    links = validate_authority_links(members, metadata)
    return members, {'status': 'PASS_BYTE_UTF8_AST_INTEGRITY', 'members': 48,
                     'python_AST_parsed': python_count, 'decoded_bytes': decoded_bytes,
                     'archive_sha256': sha(blob), **links,
                     'numerical_trial_post_projection_bodies_interpreted': False,
                     'scientific_code_executed': False, 'raw_CSV_or_private_or_ninth_access': False,
                     'arithmetic_proofs_independently_replayed': False,
                     'all_nine_Eye_messages_solved': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.parse_args()
    archive = None
    try:
        archive = HeldArchive()
        members, report = validate_archive(archive.blob)
        archive.finish()
        archive.close()
        archive = None
        print(json.dumps(report, sort_keys=True))
        return 0
    except BaseException as error:
        if archive is not None:
            archive.close()
        print(type(error).__name__ + ': ' + str(error)[:4000], file=sys.stderr)
        return 1


if __name__=='__main__':
    raise SystemExit(main())
