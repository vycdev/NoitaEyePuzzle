"""Portable BYTE/UTF8/AST checkpoint integrity; numerical records are opaque.

No scientific module or archived function is imported or executed. This default
command neither reproduces graph inference nor claims a key/plaintext solution.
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
ARCHIVE = 'data/generated/plaintext_difference_checkpoint_archive.json'
ARCHIVE_SHA = 'e86648f66d3f35d72b6320e28e1fd8da9d81cf7415a68eeb37d28037dee15a3d'
MAX_ARCHIVE_BYTES = 8388608
MAX_SOURCE_AUTHORITY_BYTES = 1048576
CALIBRATION_PREFIX = 'scratch/plaintext_difference_calibration_'
ACTUAL_PREFIX = 'scratch/plaintext_difference_actual_'
PUBLIC = 'results/plaintext_difference_actual_certificate.json'
CALIBRATION_COHORT = ('scratch/plaintext_difference_union_core.py', 'scratch/plaintext_difference_union_controls.py', 'scratch/plaintext_difference_union_verify.py', 'scratch/plaintext_difference_union_independent_controls.py', 'scratch/plaintext_difference_successor_union_source_design.md', 'scratch/plaintext_difference_successor_union_source_review.md', 'scratch/plaintext_difference_union_cap_control_hand_review.md', 'scratch/plaintext_difference_union_core_source_review.md', 'scratch/plaintext_difference_successor_union_independent_design.md', 'scratch/plaintext_difference_model_scope_source_note.md', 'scratch/plaintext_difference_calibration_stage_design.md', 'scratch/plaintext_difference_calibration_trial.py', 'scratch/plaintext_difference_calibration_postcheck.py')
ACTUAL_COHORT = ('scratch/plaintext_difference_union_core.py', 'scratch/plaintext_difference_union_verify.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_actual_graph.py', 'scratch/plaintext_difference_actual_independent_graph.py', 'scratch/plaintext_difference_actual_trial.py', 'scratch/plaintext_difference_actual_postcheck.py', 'scratch/plaintext_difference_actual_stage_design.md')
COHORT = ('scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_actual_graph.py', 'scratch/plaintext_difference_actual_independent_graph.py', 'scratch/plaintext_difference_actual_postcheck.py', 'scratch/plaintext_difference_actual_stage_design.md', 'scratch/plaintext_difference_actual_trial.py', 'scratch/plaintext_difference_calibration_postcheck.py', 'scratch/plaintext_difference_calibration_stage_design.md', 'scratch/plaintext_difference_calibration_trial.py', 'scratch/plaintext_difference_model_scope_source_note.md', 'scratch/plaintext_difference_successor_union_independent_design.md', 'scratch/plaintext_difference_successor_union_source_design.md', 'scratch/plaintext_difference_successor_union_source_review.md', 'scratch/plaintext_difference_union_cap_control_hand_review.md', 'scratch/plaintext_difference_union_controls.py', 'scratch/plaintext_difference_union_core.py', 'scratch/plaintext_difference_union_core_source_review.md', 'scratch/plaintext_difference_union_independent_controls.py', 'scratch/plaintext_difference_union_verify.py')
HELPERS = ('scratch/prepare_plaintext_difference_calibration_driver_sources.py', 'scratch/freeze_plaintext_difference_calibration.py', 'scratch/accept_plaintext_difference_calibration_trial.py', 'scratch/finish_plaintext_difference_calibration_post.py', 'scratch/register_plaintext_difference_calibration.py', 'scratch/freeze_plaintext_difference_actual.py', 'scratch/accept_plaintext_difference_actual_trial.py', 'scratch/finish_plaintext_difference_actual_post.py')
OTHER = ('scratch/plaintext_difference_calibration_driver_source_review.md', 'scratch/plaintext_difference_actual_driver_source_review.md', 'scratch/prepare_plaintext_difference_calibration_driver_sources.py', 'scratch/freeze_plaintext_difference_calibration.py', 'scratch/accept_plaintext_difference_calibration_trial.py', 'scratch/finish_plaintext_difference_calibration_post.py', 'scratch/register_plaintext_difference_calibration.py', 'scratch/freeze_plaintext_difference_actual.py', 'scratch/accept_plaintext_difference_actual_trial.py', 'scratch/finish_plaintext_difference_actual_post.py', 'scratch/plaintext_difference_calibration_recipe.json', 'scratch/plaintext_difference_calibration_trial_admission.json', 'scratch/plaintext_difference_calibration_trial_started.json', 'scratch/plaintext_difference_calibration_trial_result.json', 'scratch/plaintext_difference_calibration_trial_root_started.json', 'scratch/plaintext_difference_calibration_trial_root_terminal.json', 'scratch/plaintext_difference_calibration_post_frozen.json', 'scratch/plaintext_difference_calibration_post_admission.json', 'scratch/plaintext_difference_calibration_post_started.json', 'scratch/plaintext_difference_calibration_post_result.json', 'scratch/plaintext_difference_calibration_post_root_started.json', 'scratch/plaintext_difference_calibration_post_root_terminal.json', 'scratch/plaintext_difference_actual_recipe.json', 'scratch/plaintext_difference_actual_trial_admission.json', 'scratch/plaintext_difference_actual_trial_started.json', 'scratch/plaintext_difference_actual_trial_result.json', 'scratch/plaintext_difference_actual_trial_root_started.json', 'scratch/plaintext_difference_actual_trial_root_terminal.json', 'scratch/plaintext_difference_actual_post_frozen.json', 'scratch/plaintext_difference_actual_post_admission.json', 'scratch/plaintext_difference_actual_post_started.json', 'scratch/plaintext_difference_actual_post_result.json', 'scratch/plaintext_difference_actual_post_root_started.json', 'scratch/plaintext_difference_actual_post_root_terminal.json', 'results/plaintext_difference_actual_certificate.json')
MEMBER_PATHS = ('results/plaintext_difference_actual_certificate.json', 'scratch/accept_plaintext_difference_actual_trial.py', 'scratch/accept_plaintext_difference_calibration_trial.py', 'scratch/finish_plaintext_difference_actual_post.py', 'scratch/finish_plaintext_difference_calibration_post.py', 'scratch/freeze_plaintext_difference_actual.py', 'scratch/freeze_plaintext_difference_calibration.py', 'scratch/multiplier_edge_first8_reader_draft.py', 'scratch/plaintext_difference_actual_driver_source_review.md', 'scratch/plaintext_difference_actual_graph.py', 'scratch/plaintext_difference_actual_independent_graph.py', 'scratch/plaintext_difference_actual_post_admission.json', 'scratch/plaintext_difference_actual_post_frozen.json', 'scratch/plaintext_difference_actual_post_result.json', 'scratch/plaintext_difference_actual_post_root_started.json', 'scratch/plaintext_difference_actual_post_root_terminal.json', 'scratch/plaintext_difference_actual_post_started.json', 'scratch/plaintext_difference_actual_postcheck.py', 'scratch/plaintext_difference_actual_recipe.json', 'scratch/plaintext_difference_actual_stage_design.md', 'scratch/plaintext_difference_actual_trial.py', 'scratch/plaintext_difference_actual_trial_admission.json', 'scratch/plaintext_difference_actual_trial_result.json', 'scratch/plaintext_difference_actual_trial_root_started.json', 'scratch/plaintext_difference_actual_trial_root_terminal.json', 'scratch/plaintext_difference_actual_trial_started.json', 'scratch/plaintext_difference_calibration_driver_source_review.md', 'scratch/plaintext_difference_calibration_post_admission.json', 'scratch/plaintext_difference_calibration_post_frozen.json', 'scratch/plaintext_difference_calibration_post_result.json', 'scratch/plaintext_difference_calibration_post_root_started.json', 'scratch/plaintext_difference_calibration_post_root_terminal.json', 'scratch/plaintext_difference_calibration_post_started.json', 'scratch/plaintext_difference_calibration_postcheck.py', 'scratch/plaintext_difference_calibration_recipe.json', 'scratch/plaintext_difference_calibration_stage_design.md', 'scratch/plaintext_difference_calibration_trial.py', 'scratch/plaintext_difference_calibration_trial_admission.json', 'scratch/plaintext_difference_calibration_trial_result.json', 'scratch/plaintext_difference_calibration_trial_root_started.json', 'scratch/plaintext_difference_calibration_trial_root_terminal.json', 'scratch/plaintext_difference_calibration_trial_started.json', 'scratch/plaintext_difference_model_scope_source_note.md', 'scratch/plaintext_difference_successor_union_independent_design.md', 'scratch/plaintext_difference_successor_union_source_design.md', 'scratch/plaintext_difference_successor_union_source_review.md', 'scratch/plaintext_difference_union_cap_control_hand_review.md', 'scratch/plaintext_difference_union_controls.py', 'scratch/plaintext_difference_union_core.py', 'scratch/plaintext_difference_union_core_source_review.md', 'scratch/plaintext_difference_union_independent_controls.py', 'scratch/plaintext_difference_union_verify.py', 'scratch/prepare_plaintext_difference_calibration_driver_sources.py', 'scratch/register_plaintext_difference_calibration.py')
OPAQUE_NUMERICAL = ('scratch/plaintext_difference_calibration_trial_result.json', 'scratch/plaintext_difference_calibration_post_result.json', 'scratch/plaintext_difference_actual_trial_result.json', 'scratch/plaintext_difference_actual_post_result.json', 'results/plaintext_difference_actual_certificate.json')
CALIBRATION_CONFIG = {'stage': 'pure_fixed_difference_graph_controls_only', 'geometries': [[5, 2, 3], [83, 7, 27]], 'case_names': ['empty_5', 'shared_three_targets_5', 'complete_off_diagonal_5', 'self_loops_5', 'shared_27_targets_83', 'complete_off_diagonal_83', 'self_loops_83', 'six_six_cliques_plus_47_loops_cap_83', 'known_difference_affine17p9_seed7'], 'case_count': 9, 'core_calls': 9, 'full_generic_record_cases': 8, 'compact_cap_cases': 1, 'node_limit_per_predicate': 500000, 'coarse_producer_node_visit_ceiling': 4500000, 'tiny_full_subset_checks': 40, 'rank_book': [0, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58], 'plant_events': 1461, 'plant_interior_events': 1460, 'plant_graph_edge_events': 1459, 'plant_first_seed': 7, 'plant_first_edge_omitted': [36, 26], 'cap_control_full_dfs_child_visit_lower_bound': 2192832, 'abstract_and_plant_query_orientation': 'successor_only', 'selected_rows_must_be_independent': True, 'controls_are_fixed_before_actual_input': True, 'actual_input_or_private_or_ninth_used': False, 'actual_graph_stage_admitted': False, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912}
ACTUAL_CONFIG = {'stage': 'first_eight_plaintext_difference_successor_predecessor_union', 'model': 'one_common_fixed_function_of_neighboring_plaintext_rank_difference', 'universe_size': 83, 'rank_book': [0, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58], 'body_names': ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4'], 'body_lengths': [98, 102, 117, 101, 136, 123, 118, 119], 'body_events': 914, 'interior_events': 906, 'reader_edge_events': 906, 'graph_edge_events': 898, 'requires_fresh_83_interior_label_premise': True, 'fixed_query_geometries': [[83, 7, 27], [83, 7, 27]], 'query_order': ['SUCCESSOR', 'PREDECESSOR'], 'node_limit_per_predicate': 500000, 'coarse_producer_node_visit_ceiling': 1000000, 'both_predicates_always_executed': True, 'selected_rows_must_be_independent': True, 'row_order': 'CANONICAL_LABEL_ASCENDING', 'first_output_edges_included': False, 'cross_reset_edges_included': False, 'unknown_record_policy': 'COMPACT_STATUS_COUNTS_NO_PARTIAL_CUT_CERTIFICATE', 'record_overflow_policy': 'UNKNOWN_FAILURE_NO_EXCLUSION_NO_RETRY', 'raw': {'path': 'data/raw/ngraham_trigrams.csv', 'size_bytes': 3714, 'sha256': '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'}, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912, 'actual_ninth_numeric_decode': False, 'necessary_condition_only': True, 'key_or_plaintext_recovered': False, 'all_nine_Eye_messages_solved': False}
CALIBRATION_ACCEPTANCE = {'path': 'scratch/plaintext_difference_calibration_post_root_terminal.json', 'sha256': '0150fc3d5768c1539f90612240650f49e8607093fc73911efdb4ebc27c70bd62', 'size_bytes': 6067}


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
    trial_terminal_fields |= {'graph_screen_status','branch_count','calibration_acceptance','captured_orientation_statuses'} if actual else {'calibration_controls_status','case_count'}
    closed(trial_terminal,trial_terminal_fields,'Closed trial ROOT terminal')
    typed_terminal(trial_terminal,'ACCEPTED_COMPLETE_TRIAL')
    for field,suffix in (('trial_result','trial_result'),('trial_started','trial_started'),
                         ('trial_admission','trial_admission'),('root_started','trial_root_started')):
        descriptor_link(trial_terminal[field],prefix+suffix+'.json',members)
    for flag,expected in (('independent_verification_pending',True),(excluded_flag,False),
                          ('key_or_plaintext_recovered',False),('all_nine_Eye_messages_solved',False)):
        exact(trial_terminal[flag],expected,'Captured trial acceptance scope')
    if actual:
        exact(trial_terminal['graph_screen_status'],'COMPLETE_SOURCE_FIXED_SCREEN','Captured source-fixed two-query screen')
        exact(trial_terminal['branch_count'],2,'Captured fixed orientation count')
        exact(trial_terminal['calibration_acceptance'],CALIBRATION_ACCEPTANCE,'Captured calibration gate link')
    else:
        exact(trial_terminal['calibration_controls_status'],'PASS FIXED_UNION_CONTROLS','Captured calibration status')
        exact(trial_terminal['case_count'],9,'Captured fixed calibration count')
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
        terminal_fields=common_fields | {'calibration_acceptance','projection','aggregate_outcome','captured_orientation_statuses',
            'excluded_orientations','unknown_orientations','found_orientations','both_fixed_predicates_checked',
            'aggregate_independent_check_accepted','captured_producer_node_visits','unknown_counters_are_captured_telemetry',
            'scientific_replay_during_root_inspection','raw_input_opened_during_root_inspection','necessary_condition_only',
            'no_exclusion_is_not_SAT_or_key','actual_ninth_numeric_decode'}
    else:
        terminal_fields=common_fields | {'independent_calibration_accepted','case_count','full_generic_record_cases',
            'compact_cap_cases','tiny_full_subset_checks','captured_producer_node_visits','cap_control_outcome',
            'cap_execution_trace_replayed','scientific_replay_during_root_inspection','actual_graph_stage_admitted',
            'actual_input_or_private_or_ninth_used','supplies_actual_input_exclusion'}
    closed(terminal,terminal_fields,'Closed accepted post ROOT terminal authority')
    exact(terminal['config'],config,'Captured terminal fixed configuration')
    exact(terminal['post_frozen_sha256'],frozen_sha,'Terminal freeze SHA')
    exact(terminal['admission_sha256'],admission_sha,'Terminal post admission SHA')
    exact(terminal['source_review'],recipe['source_review'],'Accepted driver review link')
    for field,suffix in (('post_result','post_result'),('trial_result','trial_result'),('trial_started','trial_started'),
                         ('trial_admission','trial_admission'),('root_terminal','trial_root_terminal'),
                         ('root_started','trial_root_started'),('post_started','post_started'),('post_root_started','post_root_started')):
        descriptor_link(terminal[field],prefix+suffix+'.json',members)
    helper='scratch/finish_plaintext_difference_'+('actual' if actual else 'calibration')+'_post.py'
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
        exact(terminal['calibration_acceptance'],CALIBRATION_ACCEPTANCE,'Actual acceptance inherited calibration link')
        for flag in ('both_fixed_predicates_checked','aggregate_independent_check_accepted','unknown_counters_are_captured_telemetry',
                     'necessary_condition_only','no_exclusion_is_not_SAT_or_key'):
            exact(terminal[flag],True,'Captured independent fixed-predicate scope')
        exact(terminal['raw_input_opened_during_root_inspection'],False,'No raw replay during ROOT acceptance')
        commits=terminal['captured_orientation_statuses']
        closed(commits,('SUCCESSOR','PREDECESSOR'),'Closed captured orientation status metadata')
        require(all(type(value) is str and value in ('FOUND_WITNESS','EXCLUDED_COMPLETE','UNKNOWN_CAP')
                    for value in commits.values()),'Generic captured status enums')
        exact(commits,trial_terminal['captured_orientation_statuses'],'One producer/post accepted status commitment')
        for field,status_enum in (('excluded_orientations','EXCLUDED_COMPLETE'),('unknown_orientations','UNKNOWN_CAP'),('found_orientations','FOUND_WITNESS')):
            exact(terminal[field],[name for name in ('SUCCESSOR','PREDECESSOR') if commits[name]==status_enum],
                  'Captured metadata orientation partitions')
        require(type(terminal['aggregate_outcome']) is str and terminal['aggregate_outcome'] in
                ('EXCLUDED_NECESSARY_MODEL','UNKNOWN_CAP','NECESSARY_NONEMPTY'),'Generic captured outcome, not graph replay')
    else:
        for field,value in {'independent_calibration_accepted':True,'case_count':9,'full_generic_record_cases':8,
            'compact_cap_cases':1,'tiny_full_subset_checks':40,'cap_control_outcome':'UNKNOWN_CAP',
            'cap_execution_trace_replayed':False,'actual_graph_stage_admitted':False,'supplies_actual_input_exclusion':False}.items():
            exact(terminal[field],value,'Captured accepted fixed-control eligibility')
    return terminal


def validate_authority_links(members,metadata):
    calibration=validate_stage(CALIBRATION_PREFIX,CALIBRATION_COHORT,CALIBRATION_CONFIG,members,None)
    exact(member_descriptor(CALIBRATION_PREFIX+'post_root_terminal.json',members),CALIBRATION_ACCEPTANCE,
          'Fixed accepted calibration authority descriptor')
    actual=validate_stage(ACTUAL_PREFIX,ACTUAL_COHORT,ACTUAL_CONFIG,members,calibration)
    descriptor_link(metadata['independent_post_root_terminal'],ACTUAL_PREFIX+'post_root_terminal.json',members)
    return {'exact_nineteen_union_source_bindings_checked':True,
            'authority_and_opaque_result_descriptor_links_checked':True,
            'root_terminal_process_claims_preserved_not_reexecuted':True,
            'found_graph_witnesses_are_only_necessary_compatibility':True}


def validate_archive(blob):
    archive = parse_json(blob)
    require(type(archive) is dict and set(archive) ==
            {'schema', 'member_count', 'decoded_bytes', 'members', 'metadata'} and
            archive['schema'] == 'plaintext-difference-checkpoint-archive-v1' and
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
    require(type(records) is list and len(records) == 54 and
            type(archive['member_count']) is int and archive['member_count'] == 54,
            'Exactly54 archived members')
    paths = [record.get('path') if type(record) is dict else None for record in records]
    require(paths == list(MEMBER_PATHS) and len(set(paths)) == 54 and
            len({path.casefold() for path in paths}) == 54, 'Exact sorted portable path whitelist')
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
    require(python_count == 19, 'Exactly nineteen Python AST members')
    links = validate_authority_links(members, metadata)
    return members, {'status': 'PASS_BYTE_UTF8_AST_INTEGRITY', 'members': 54,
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
