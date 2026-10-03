"""Portable BYTE/UTF8/AST checkpoint integrity; numerical records are opaque.

No scientific module or archived function is imported or executed. This default
command neither reproduces word-model inference nor claims a key/plaintext solution.
The raw CSV and private/ninth payloads are not archive members.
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

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'data/generated/plaintext_difference_wholeword_checkpoint_archive.json'
ARCHIVE_SHA = 'dcafc64516434e5083ab196335acb263fc585254062f6a369c73cc4de4289ccc'
MAX_ARCHIVE_BYTES = 8388608
MAX_SOURCE_AUTHORITY_BYTES = 1048576
CALIBRATION_PREFIX = 'scratch/plaintext_difference_wholeword_calibration_'
ACTUAL_PREFIX = 'scratch/plaintext_difference_wholeword_actual_'
PUBLIC = 'results/plaintext_difference_wholeword_actual_certificate.json'
CALIBRATION_COHORT = ('scratch/plaintext_difference_wholeword_csp_core.py', 'scratch/plaintext_difference_wholeword_csp_verify.py', 'scratch/plaintext_difference_wholeword_controls.py', 'scratch/plaintext_difference_wholeword_independent_controls.py', 'scratch/plaintext_difference_wholeword_csp_source_design.md', 'scratch/plaintext_difference_wholeword_csp_interface_note.md', 'scratch/plaintext_difference_wholeword_calibration_stage_design.md', 'scratch/plaintext_difference_wholeword_calibration_trial.py', 'scratch/plaintext_difference_wholeword_calibration_postcheck.py')
ACTUAL_COHORT = ('scratch/plaintext_difference_wholeword_csp_core.py', 'scratch/plaintext_difference_wholeword_csp_verify.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_wholeword_actual_stage_design.md', 'scratch/plaintext_difference_wholeword_actual_trial.py', 'scratch/plaintext_difference_wholeword_actual_postcheck.py')
COHORT = ('scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_wholeword_actual_postcheck.py', 'scratch/plaintext_difference_wholeword_actual_stage_design.md', 'scratch/plaintext_difference_wholeword_actual_trial.py', 'scratch/plaintext_difference_wholeword_calibration_postcheck.py', 'scratch/plaintext_difference_wholeword_calibration_stage_design.md', 'scratch/plaintext_difference_wholeword_calibration_trial.py', 'scratch/plaintext_difference_wholeword_controls.py', 'scratch/plaintext_difference_wholeword_csp_core.py', 'scratch/plaintext_difference_wholeword_csp_interface_note.md', 'scratch/plaintext_difference_wholeword_csp_source_design.md', 'scratch/plaintext_difference_wholeword_csp_verify.py', 'scratch/plaintext_difference_wholeword_independent_controls.py')
HELPERS = ('scratch/freeze_plaintext_difference_wholeword_calibration.py', 'scratch/accept_plaintext_difference_wholeword_calibration_trial.py', 'scratch/finish_plaintext_difference_wholeword_calibration_post.py', 'scratch/register_plaintext_difference_wholeword_calibration.py', 'scratch/freeze_plaintext_difference_wholeword_actual.py', 'scratch/accept_plaintext_difference_wholeword_actual_trial.py', 'scratch/finish_plaintext_difference_wholeword_actual_post.py', 'scratch/register_plaintext_difference_wholeword_actual.py')
OTHER = ('scratch/plaintext_difference_wholeword_calibration_driver_source_review.md', 'scratch/plaintext_difference_wholeword_actual_driver_source_review.md', 'scratch/freeze_plaintext_difference_wholeword_calibration.py', 'scratch/accept_plaintext_difference_wholeword_calibration_trial.py', 'scratch/finish_plaintext_difference_wholeword_calibration_post.py', 'scratch/register_plaintext_difference_wholeword_calibration.py', 'scratch/freeze_plaintext_difference_wholeword_actual.py', 'scratch/accept_plaintext_difference_wholeword_actual_trial.py', 'scratch/finish_plaintext_difference_wholeword_actual_post.py', 'scratch/register_plaintext_difference_wholeword_actual.py', 'scratch/plaintext_difference_wholeword_calibration_recipe.json', 'scratch/plaintext_difference_wholeword_calibration_trial_admission.json', 'scratch/plaintext_difference_wholeword_calibration_trial_started.json', 'scratch/plaintext_difference_wholeword_calibration_trial_result.json', 'scratch/plaintext_difference_wholeword_calibration_trial_root_started.json', 'scratch/plaintext_difference_wholeword_calibration_trial_root_terminal.json', 'scratch/plaintext_difference_wholeword_calibration_post_frozen.json', 'scratch/plaintext_difference_wholeword_calibration_post_admission.json', 'scratch/plaintext_difference_wholeword_calibration_post_started.json', 'scratch/plaintext_difference_wholeword_calibration_post_result.json', 'scratch/plaintext_difference_wholeword_calibration_post_root_started.json', 'scratch/plaintext_difference_wholeword_calibration_post_root_terminal.json', 'scratch/plaintext_difference_wholeword_actual_recipe.json', 'scratch/plaintext_difference_wholeword_actual_trial_admission.json', 'scratch/plaintext_difference_wholeword_actual_trial_started.json', 'scratch/plaintext_difference_wholeword_actual_trial_result.json', 'scratch/plaintext_difference_wholeword_actual_trial_root_started.json', 'scratch/plaintext_difference_wholeword_actual_trial_root_terminal.json', 'scratch/plaintext_difference_wholeword_actual_post_frozen.json', 'scratch/plaintext_difference_wholeword_actual_post_admission.json', 'scratch/plaintext_difference_wholeword_actual_post_started.json', 'scratch/plaintext_difference_wholeword_actual_post_result.json', 'scratch/plaintext_difference_wholeword_actual_post_root_started.json', 'scratch/plaintext_difference_wholeword_actual_post_root_terminal.json', 'results/plaintext_difference_wholeword_actual_certificate.json')
MEMBER_PATHS = ('results/plaintext_difference_wholeword_actual_certificate.json', 'scratch/accept_plaintext_difference_wholeword_actual_trial.py', 'scratch/accept_plaintext_difference_wholeword_calibration_trial.py', 'scratch/finish_plaintext_difference_wholeword_actual_post.py', 'scratch/finish_plaintext_difference_wholeword_calibration_post.py', 'scratch/freeze_plaintext_difference_wholeword_actual.py', 'scratch/freeze_plaintext_difference_wholeword_calibration.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_wholeword_actual_driver_source_review.md', 'scratch/plaintext_difference_wholeword_actual_post_admission.json', 'scratch/plaintext_difference_wholeword_actual_post_frozen.json', 'scratch/plaintext_difference_wholeword_actual_post_result.json', 'scratch/plaintext_difference_wholeword_actual_post_root_started.json', 'scratch/plaintext_difference_wholeword_actual_post_root_terminal.json', 'scratch/plaintext_difference_wholeword_actual_post_started.json', 'scratch/plaintext_difference_wholeword_actual_postcheck.py', 'scratch/plaintext_difference_wholeword_actual_recipe.json', 'scratch/plaintext_difference_wholeword_actual_stage_design.md', 'scratch/plaintext_difference_wholeword_actual_trial.py', 'scratch/plaintext_difference_wholeword_actual_trial_admission.json', 'scratch/plaintext_difference_wholeword_actual_trial_result.json', 'scratch/plaintext_difference_wholeword_actual_trial_root_started.json', 'scratch/plaintext_difference_wholeword_actual_trial_root_terminal.json', 'scratch/plaintext_difference_wholeword_actual_trial_started.json', 'scratch/plaintext_difference_wholeword_calibration_driver_source_review.md', 'scratch/plaintext_difference_wholeword_calibration_post_admission.json', 'scratch/plaintext_difference_wholeword_calibration_post_frozen.json', 'scratch/plaintext_difference_wholeword_calibration_post_result.json', 'scratch/plaintext_difference_wholeword_calibration_post_root_started.json', 'scratch/plaintext_difference_wholeword_calibration_post_root_terminal.json', 'scratch/plaintext_difference_wholeword_calibration_post_started.json', 'scratch/plaintext_difference_wholeword_calibration_postcheck.py', 'scratch/plaintext_difference_wholeword_calibration_recipe.json', 'scratch/plaintext_difference_wholeword_calibration_stage_design.md', 'scratch/plaintext_difference_wholeword_calibration_trial.py', 'scratch/plaintext_difference_wholeword_calibration_trial_admission.json', 'scratch/plaintext_difference_wholeword_calibration_trial_result.json', 'scratch/plaintext_difference_wholeword_calibration_trial_root_started.json', 'scratch/plaintext_difference_wholeword_calibration_trial_root_terminal.json', 'scratch/plaintext_difference_wholeword_calibration_trial_started.json', 'scratch/plaintext_difference_wholeword_controls.py', 'scratch/plaintext_difference_wholeword_csp_core.py', 'scratch/plaintext_difference_wholeword_csp_interface_note.md', 'scratch/plaintext_difference_wholeword_csp_source_design.md', 'scratch/plaintext_difference_wholeword_csp_verify.py', 'scratch/plaintext_difference_wholeword_independent_controls.py', 'scratch/register_plaintext_difference_wholeword_actual.py', 'scratch/register_plaintext_difference_wholeword_calibration.py')
OPAQUE_NUMERICAL = ('scratch/plaintext_difference_wholeword_calibration_trial_result.json', 'scratch/plaintext_difference_wholeword_calibration_post_result.json', 'scratch/plaintext_difference_wholeword_actual_trial_result.json', 'scratch/plaintext_difference_wholeword_actual_post_result.json', 'results/plaintext_difference_wholeword_actual_certificate.json')
CALIBRATION_CONFIG = {'stage': 'pure_fixed_wholeword_common_difference_CSP_controls_only', 'model': 'one_common_bijective_function_of_neighboring_plaintext_rank_difference', 'modulus': 5, 'rank_book': [0, 1], 'body_names': ['toy0', 'toy1'], 'case_names': ['identity_plant', 'affine_zero_increment_plant', 'two_distinct_repeated_increments', 'five_interior_labels_three_differences', 'one_node_positive_pending_cap'], 'expected_case_statuses': ['FOUND_MODEL_WITNESS', 'FOUND_MODEL_WITNESS', 'EXCLUDED_COMPLETE', 'EXCLUDED_COMPLETE', 'UNKNOWN_LIMIT'], 'case_count': 5, 'normal_case_count': 4, 'cap_case_count': 1, 'core_calls': 5, 'normal_limits': {'nodes': 50000, 'tasks': 1000000, 'x_rows': 20000000, 'ad_inspections': 5000000, 'updates': 250000, 'record_bytes': 8388608}, 'cap_limits': {'nodes': 1, 'tasks': 1000000, 'x_rows': 20000000, 'ad_inspections': 5000000, 'updates': 250000, 'record_bytes': 8388608}, 'coarse_entered_node_ceiling': 200001, 'coarse_propagation_task_ceiling': 5000000, 'coarse_ternary_x_row_ceiling': 100000000, 'coarse_all_different_inspection_ceiling': 25000000, 'coarse_update_ceiling': 1250000, 'control_body_events': 39, 'control_interior_events': 29, 'positive_plants_checked': 2, 'literal_oracle_calls': 4, 'literal_oracle_model_checks_per_case': 480, 'literal_oracle_model_checks': 1920, 'cap_reuses_first_identity_oracle_truth': True, 'unrestricted_per_body_first_memory_seeds': True, 'zero_interior_increments_legal': True, 'gauge_or_plaintext_template_or_actual_input_used': False, 'actual_input_or_private_or_ninth_used': False, 'actual_graph_stage_admitted': False, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912, 'key_or_plaintext_recovered': False, 'all_nine_Eye_messages_solved': False}
ACTUAL_CONFIG = {'stage': 'first_eight_wholeword_common_difference_CSP', 'model': 'one_common_fixed_function_of_neighboring_plaintext_rank_difference', 'modulus': 83, 'rank_book': [0, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58], 'body_names': ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4'], 'body_lengths': [98, 102, 117, 101, 136, 123, 118, 119], 'body_events': 914, 'interior_events': 906, 'requires_fresh_83_interior_label_premise': True, 'core_calls': 1, 'limits': {'nodes': 50000, 'tasks': 1000000, 'x_rows': 20000000, 'ad_inspections': 5000000, 'updates': 250000, 'record_bytes': 8388608}, 'limits_override_used': False, 'unrestricted_per_body_first_memory_seeds': True, 'zero_interior_increments_legal': True, 'common_inverse_shared_by_all_eight_bodies': True, 'gauge_or_plaintext_template_used': False, 'prior_graph_witness_or_result_used': False, 'record_policy': 'FULL_CSP_RECORD_ALL_THREE_STATUSES_NO_PARTIAL_PROOF_FOR_UNKNOWN', 'record_overflow_policy': 'UNKNOWN_FAILURE_NO_EXCLUSION_NO_RETRY', 'raw': {'path': 'data/raw/ngraham_trigrams.csv', 'size_bytes': 3714, 'sha256': '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'}, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912, 'coarse_independent_proof_pair_check_ceiling': 328050000, 'coarse_independent_AD_domain_inspection_ceiling': 74700000, 'actual_ninth_numeric_decode': False, 'necessary_condition_only': True, 'selected_mechanism_or_meaningful_plaintext_established': False, 'key_or_plaintext_recovered': False, 'all_nine_Eye_messages_solved': False}
CALIBRATION_ACCEPTANCE = {'path': 'scratch/plaintext_difference_wholeword_calibration_post_root_terminal.json', 'sha256': '7921ac36e73aeb077bf8d7be122b2b681acaf07d32aa238338f201cf7a2a207e', 'size_bytes': 6377}

CALIBRATION_TERMINAL_FIELDS = ('schema', 'status', 'recipe_sha256', 'post_frozen_sha256', 'admission_sha256', 'post_result', 'helper_source', 'sources', 'source_review', 'trial_result', 'trial_started', 'trial_admission', 'root_terminal', 'root_started', 'post_started', 'config', 'post_root_started', 'actual_exit_code', 'actual_terminal_chunk', 'independent_calibration_accepted', 'case_count', 'normal_case_count', 'cap_case_count', 'record_verifier_calls', 'literal_oracle_calls', 'literal_oracle_model_checks', 'positive_plants_checked', 'cap_control_outcome', 'cap_case_ground_truth_reused', 'cap_compatible_model_present', 'captured_case_statuses', 'telemetry_execution_trace_replayed', 'scientific_replay_during_root_inspection', 'actual_word_CSP_admitted', 'actual_input_or_private_or_ninth_used', 'supplies_actual_input_exclusion', 'key_or_plaintext_recovered', 'all_nine_Eye_messages_solved', 'memory_before_final_seals', 'memory_after_final_seals_and_close')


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


def validate_stage(prefix, cohort, config, members, calibration):
    """Interpret only small provenance authorities; result/projection bytes stay opaque."""
    stem = prefix.removeprefix('scratch/').replace('_','-').rstrip('-')
    recipe = authority(prefix+'recipe.json',members,stem+'-recipe-v1')
    recipe_fields = {'schema','config','sources','source_review'}
    if calibration is not None:
        recipe_fields.add('calibration_acceptance')
    closed(recipe,recipe_fields,'Closed stage recipe')
    recipe_sha = sha(members[prefix+'recipe.json'])
    sources = recipe['sources']
    require(type(sources) is dict and set(sources) == set(cohort),'Exact stage scientific source bindings')
    for path in cohort:
        exact(sources[path],{'sha256':sha(members[path]),'size_bytes':len(members[path])},'Byte-bound scientific source')
    exact(recipe['config'],config,'Exact captured fixed stage configuration')
    descriptor_link(recipe['source_review'],prefix+'driver_source_review.md',members)
    if calibration is not None:
        descriptor_link(recipe['calibration_acceptance'],CALIBRATION_PREFIX+'post_root_terminal.json',members)
        exact(recipe['calibration_acceptance'],CALIBRATION_ACCEPTANCE,'Fixed accepted calibration gate')
    names=('trial_admission','trial_started','trial_root_started','trial_root_terminal',
           'post_frozen','post_admission','post_started','post_root_started','post_root_terminal')
    values={name:authority(prefix+name+'.json',members,stem+'-'+name.replace('_','-')+'-v1') for name in names}
    for name,value in values.items():
        exact(value.get('recipe_sha256'),recipe_sha,'Authority recipe SHA link')
        if name not in ('trial_root_started','post_root_started'):
            exact(value.get('sources'),sources,'Authority common scientific bindings')
    actual = calibration is not None
    excluded_flag='actual_ninth_numeric_decode' if actual else 'actual_input_or_private_or_ninth_used'
    admission_expected={'schema':stem+'-trial-admission-v1','recipe_sha256':recipe_sha,'sources':sources,
                        'source_review_complete':True,'one_trial_only':True,excluded_flag:False}
    if actual:
        admission_expected['calibration_acceptance']=CALIBRATION_ACCEPTANCE
    exact(values['trial_admission'],admission_expected,'Closed once-only trial admission')
    trial_start_expected={'schema':stem+'-trial-started-v1','recipe_sha256':recipe_sha,
        'admission_sha256':sha(members[prefix+'trial_admission.json']),'sources':sources,'config':config,
        ('data_and_custom_science_follow_this_marker' if actual else 'custom_calibration_follows_this_marker'):True,
        excluded_flag:False}
    if actual:
        trial_start_expected['calibration_acceptance']=CALIBRATION_ACCEPTANCE
    exact(values['trial_started'],trial_start_expected,'Closed trial own marker')
    trial_terminal=values['trial_root_terminal']
    trial_terminal_fields={'schema','status','actual_exit_code','actual_terminal_chunk','recipe_sha256','sources',
        'trial_result','trial_started','trial_admission','root_started','independent_verification_pending',
        excluded_flag,'key_or_plaintext_recovered','all_nine_Eye_messages_solved'}
    trial_terminal_fields |= {'csp_record_status','core_calls','calibration_acceptance'} if actual else {'calibration_controls_status','case_count'}
    closed(trial_terminal,trial_terminal_fields,'Closed trial ROOT terminal')
    typed_terminal(trial_terminal,'ACCEPTED_COMPLETE_TRIAL')
    for field,suffix in (('trial_result','trial_result'),('trial_started','trial_started'),
                         ('trial_admission','trial_admission'),('root_started','trial_root_started')):
        descriptor_link(trial_terminal[field],prefix+suffix+'.json',members)
    for flag,expected in (('independent_verification_pending',True),(excluded_flag,False),
                          ('key_or_plaintext_recovered',False),('all_nine_Eye_messages_solved',False)):
        exact(trial_terminal[flag],expected,'Captured trial acceptance scope')
    if actual:
        require(type(trial_terminal['csp_record_status']) is str and trial_terminal['csp_record_status'] in
                ('FOUND_MODEL_WITNESS','EXCLUDED_COMPLETE','UNKNOWN_LIMIT'),'Generic captured wholeword status')
        exact(trial_terminal['core_calls'],1,'Captured one immutable solver call')
        exact(trial_terminal['calibration_acceptance'],CALIBRATION_ACCEPTANCE,'Captured calibration gate link')
    else:
        exact(trial_terminal['calibration_controls_status'],'PASS FIXED_WHOLEWORD_CONTROLS','Captured calibration status')
        exact(trial_terminal['case_count'],5,'Captured fixed calibration count')
    trial_root=values['trial_root_started']
    exact(trial_root,{'schema':stem+'-trial-root-started-v1','actual_exit_code':0,
        'actual_terminal_chunk':trial_terminal['actual_terminal_chunk'],'recipe_sha256':recipe_sha,
        'expected_result_sha256':sha(members[prefix+'trial_result.json']),
        'expected_result_size_bytes':len(members[prefix+'trial_result.json']),
        'numerical_result_inspection_follows_this_marker':True},'Closed distinct trial ROOT marker/result descriptor')
    frozen=values['post_frozen']
    frozen_expected={'schema':stem+'-post-frozen-v1','recipe_sha256':recipe_sha,'sources':sources,
        'trial_result':member_descriptor(prefix+'trial_result.json',members),
        'trial_started':member_descriptor(prefix+'trial_started.json',members),
        'trial_admission':member_descriptor(prefix+'trial_admission.json',members),
        'root_terminal':member_descriptor(prefix+'trial_root_terminal.json',members)}
    if actual:
        frozen_expected['calibration_acceptance']=CALIBRATION_ACCEPTANCE
    exact(frozen,frozen_expected,'Closed post freeze chain')
    frozen_sha=sha(members[prefix+'post_frozen.json'])
    post_admit_expected={'schema':stem+'-post-admission-v1','post_frozen_sha256':frozen_sha,
        'recipe_sha256':recipe_sha,'sources':sources,'one_post_only':True,excluded_flag:False}
    if actual:
        post_admit_expected['calibration_acceptance']=CALIBRATION_ACCEPTANCE
    exact(values['post_admission'],post_admit_expected,'Closed once-only post admission')
    admission_sha=sha(members[prefix+'post_admission.json'])
    post_start_expected={'schema':stem+'-post-started-v1','recipe_sha256':recipe_sha,
        'post_frozen_sha256':frozen_sha,'admission_sha256':admission_sha,'sources':sources,'config':config,
        ('data_and_custom_science_follow_this_marker' if actual else 'custom_calibration_and_numerical_result_access_follows_this_marker'):True,
        excluded_flag:False}
    if actual:
        post_start_expected['calibration_acceptance']=CALIBRATION_ACCEPTANCE
    exact(values['post_started'],post_start_expected,'Closed independent post own marker')
    terminal=values['post_root_terminal']
    status='ACCEPTED' if actual else 'ACCEPTED_CALIBRATION'
    typed_terminal(terminal,status)
    common_fields={'schema','status','recipe_sha256','post_frozen_sha256','admission_sha256','post_result',
        'helper_source','sources','source_review','trial_result','trial_started','trial_admission','root_terminal',
        'root_started','post_started','config','post_root_started','actual_exit_code','actual_terminal_chunk',
        'key_or_plaintext_recovered','all_nine_Eye_messages_solved','memory_before_final_seals','memory_after_final_seals_and_close'}
    if actual:
        terminal_fields=common_fields | {'calibration_acceptance','projection','captured_model_status',
            'restricted_model_outcome','core_calls','independent_fixed_model_check_accepted',
            'captured_producer_entered_nodes','complete_fixed_model_exclusion_checked',
            'complete_model_compatibility_checked','unknown_is_not_exclusion',
            'prior_graph_witness_or_result_used','scientific_replay_during_root_inspection',
            'raw_input_opened_during_root_inspection','necessary_condition_only',
            'selected_mechanism_or_meaningful_plaintext_established','actual_ninth_numeric_decode'}
    else:
        terminal_fields=set(CALIBRATION_TERMINAL_FIELDS)
    closed(terminal,terminal_fields,'Closed accepted post ROOT terminal authority')
    exact(terminal['config'],config,'Captured terminal fixed configuration')
    exact(terminal['post_frozen_sha256'],frozen_sha,'Terminal freeze SHA')
    exact(terminal['admission_sha256'],admission_sha,'Terminal post admission SHA')
    exact(terminal['source_review'],recipe['source_review'],'Accepted driver review link')
    for field,suffix in (('post_result','post_result'),('trial_result','trial_result'),('trial_started','trial_started'),
                         ('trial_admission','trial_admission'),('root_terminal','trial_root_terminal'),
                         ('root_started','trial_root_started'),('post_started','post_started'),('post_root_started','post_root_started')):
        descriptor_link(terminal[field],prefix+suffix+'.json',members)
    helper='scratch/finish_plaintext_difference_wholeword_'+('actual' if actual else 'calibration')+'_post.py'
    descriptor_link(terminal['helper_source'],helper,members)
    for flag in ('key_or_plaintext_recovered','all_nine_Eye_messages_solved','scientific_replay_during_root_inspection',excluded_flag):
        exact(terminal[flag],False,'Accepted necessary-only/no-replay scope')
    post_root=values['post_root_started']
    exact(post_root,{'schema':stem+'-post-root-started-v1','actual_exit_code':0,
        'actual_terminal_chunk':terminal['actual_terminal_chunk'],'recipe_sha256':recipe_sha,
        'expected_result_sha256':sha(members[prefix+'post_result.json']),
        'expected_result_size_bytes':len(members[prefix+'post_result.json']),
        'numerical_result_inspection_follows_this_marker':True},'Closed distinct post ROOT marker/result descriptor')
    if actual:
        descriptor_link(terminal['projection'],PUBLIC,members)
        exact(terminal['calibration_acceptance'],CALIBRATION_ACCEPTANCE,'Inherited fixed calibration eligibility')
        status=terminal['captured_model_status']
        require(type(status) is str and status in
                ('FOUND_MODEL_WITNESS','EXCLUDED_COMPLETE','UNKNOWN_LIMIT'),'Generic preserved actual model status')
        exact(status,trial_terminal['csp_record_status'],'One producer/post model status commitment')
        outcome={'EXCLUDED_COMPLETE':'EXCLUDED_RESTRICTED_MODEL',
                 'FOUND_MODEL_WITNESS':'COMPATIBLE_FIXED_MODEL','UNKNOWN_LIMIT':'UNKNOWN_LIMIT'}
        exact(terminal['restricted_model_outcome'],outcome[status],'Preserved restricted-model scope')
        for field,value in {'core_calls':1,'independent_fixed_model_check_accepted':True,
            'complete_fixed_model_exclusion_checked':status=='EXCLUDED_COMPLETE',
            'complete_model_compatibility_checked':status=='FOUND_MODEL_WITNESS',
            'unknown_is_not_exclusion':True,'prior_graph_witness_or_result_used':False,
            'raw_input_opened_during_root_inspection':False,'necessary_condition_only':True,
            'selected_mechanism_or_meaningful_plaintext_established':False}.items():
            exact(terminal[field],value,'Captured independent fixed-model acceptance scope')
        require(type(terminal['captured_producer_entered_nodes']) is int and
                1<=terminal['captured_producer_entered_nodes']<=config['limits']['nodes'],
                'Captured bounded telemetry, not solver replay')
    else:
        for field,value in {'independent_calibration_accepted':True,'case_count':5,
            'normal_case_count':4,'cap_case_count':1,'record_verifier_calls':5,
            'literal_oracle_calls':4,'literal_oracle_model_checks':1920,'positive_plants_checked':2,
            'cap_control_outcome':'UNKNOWN_LIMIT','cap_case_ground_truth_reused':True,
            'cap_compatible_model_present':True,'captured_case_statuses':config['expected_case_statuses'],
            'telemetry_execution_trace_replayed':False,'actual_word_CSP_admitted':False,
            'supplies_actual_input_exclusion':False}.items():
            exact(terminal[field],value,'Captured accepted calibration eligibility')
    return terminal


def validate_authority_links(members,metadata):
    calibration=validate_stage(CALIBRATION_PREFIX,CALIBRATION_COHORT,CALIBRATION_CONFIG,members,None)
    exact(member_descriptor(CALIBRATION_PREFIX+'post_root_terminal.json',members),CALIBRATION_ACCEPTANCE,
          'Fixed accepted calibration authority descriptor')
    actual=validate_stage(ACTUAL_PREFIX,ACTUAL_COHORT,ACTUAL_CONFIG,members,calibration)
    descriptor_link(metadata['independent_post_root_terminal'],ACTUAL_PREFIX+'post_root_terminal.json',members)
    return {'exact_thirteen_union_source_bindings_checked':True,
            'authority_and_opaque_result_descriptor_links_checked':True,
            'root_terminal_process_claims_preserved_not_reexecuted':True,
            'model_compatibility_is_not_selected_mechanism_or_plaintext':True}


def validate_archive(blob):
    archive = parse_json(blob)
    require(type(archive) is dict and set(archive) ==
            {'schema', 'member_count', 'decoded_bytes', 'members', 'metadata'} and
            archive['schema'] == 'plaintext-difference-wholeword-checkpoint-archive-v1' and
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


if __name__ == '__main__':
    raise SystemExit(main())
