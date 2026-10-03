"""Portable BYTE/UTF8/AST integrity check; no scientific execution or raw input.

The numerical trial, post and public certificate bodies are opaque UTF8 bytes.
Their hashes/extents are checked against small authority descriptors. Sources
are parsed with ast.parse only; no archived function or module is executed.
This command preserves byte/AST integrity; it never rebuilds or replays science.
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
ARCHIVE = 'data/generated/plaintext_memory_q_sum_checkpoint_archive.json'
ARCHIVE_SHA = '0cbedf3cae658462afcbed6094bf6cb9576b37afa3ae5baa35ca8a0ffcbed709'
MAX_ARCHIVE_BYTES = 8388608
MAX_SOURCE_AUTHORITY_BYTES = 1048576
PREFIX = 'scratch/plaintext_memory_q_sum_'
COHORT = ('scratch/multiplier_edge_first8_reader_draft.py', 'scratch/actual_eye_pair_boolean_independent.py', 'scratch/plaintext_memory_q_sum_source_note.md', 'scratch/plaintext_memory_q_sum_peer_review.md', 'scratch/plaintext_memory_q_sum_stage_design.md', 'scratch/plaintext_memory_q_sum_core.py', 'scratch/plaintext_memory_q_sum_verify.py', 'scratch/plaintext_memory_q_sum_trial.py', 'scratch/plaintext_memory_q_sum_postcheck.py')
CONFIG = {'N': 83, 'rank_book': [0, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58], 'sum_support': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82], 'missing_sum_inputs': [59, 60, 61, 62, 63, 64, 65], 'sum_support_size': 76, 'sum_ordered_pairs': 729, 'model': 'one_common_fixed_function_of_neighboring_plaintext_rank_sum', 'common_affine_copies_of_Q_covered_without_scan': True, 'unrestricted_first_memory_seed_exempts_only_first_events': True, 'unequal_neighbor_coefficients_or_message_phase_functions_tested': False, 'body_names': ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4'], 'body_lengths': [98, 102, 117, 101, 136, 123, 118, 119], 'body_events': 914, 'interior_events': 906, 'body_resets': 8, 'generic_branch_max_interior_events': 1458, 'producer_census_source': 'only_current_edge_label_field5', 'independent_census_source': 'each_body_without_first_event', 'independent_support_source': '83bit_mask_27_cyclic_shifts', 'control_positive_names': ['identity_seed0', 'affine17p9_seed0', 'identity_unrestricted_seed60'], 'control_positive_case_count': 3, 'control_events_per_positive': 1459, 'control_interior_events_per_positive': 1458, 'control_positive_events': 4377, 'control_positive_interior_events': 4374, 'control_negative_case_count': 1, 'control_negative_events': 78, 'control_negative_interior_events': 77, 'control_negative_is_abstract_not_generated_fixture': True, 'actual_plus_control_interior_events': 5357, 'coefficient_or_book_scan_or_key_search': False, 'actual_ninth_numeric_decode': False, 'necessary_condition_only': True, 'raw': {'path': 'data/raw/ngraham_trigrams.csv', 'size_bytes': 3714, 'sha256': '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'}, 'source_authority_max_bytes': 1048576, 'record_max_bytes': 8388608, 'traced_peak_max_bytes': 536870912}
MEMBER_PATHS = tuple(sorted(COHORT + (
    'scratch/plaintext_memory_q_sum_driver_source_review.md',
    PREFIX + 'recipe.json',
    PREFIX + 'trial_admission.json', PREFIX + 'trial_started.json',
    PREFIX + 'trial_result.json', PREFIX + 'trial_root_started.json',
    PREFIX + 'trial_root_terminal.json', PREFIX + 'post_frozen.json',
    PREFIX + 'post_admission.json', PREFIX + 'post_started.json',
    PREFIX + 'post_result.json', PREFIX + 'post_root_started.json',
    PREFIX + 'post_root_terminal.json',
    'results/plaintext_memory_q_sum_certificate.json',
    'scratch/prepare_plaintext_memory_q_sum_freeze.py',
    'scratch/accept_plaintext_memory_q_sum_trial.py',
    'scratch/finish_plaintext_memory_q_sum_post.py',
)))
OPAQUE_NUMERICAL = (
    PREFIX + 'trial_result.json', PREFIX + 'post_result.json',
    'results/plaintext_memory_q_sum_certificate.json',
)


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


def validate_authority_links(members, metadata):
    recipe_path = PREFIX + 'recipe.json'
    recipe = authority(recipe_path, members, 'plaintext-memory-q-sum-recipe-v1')
    require(set(recipe) == {'schema','config','sources','source_review'}, 'Closed four-field recipe')
    recipe_sha = sha(members[recipe_path])
    sources = recipe['sources']
    require(type(sources) is dict and set(sources) == set(COHORT) and len(sources) == 9,
            'Exact nine recipe sources')
    for path in COHORT:
        value = sources[path]
        require(type(value) is dict and set(value) == {'sha256', 'size_bytes'} and
                type(value.get('size_bytes')) is int and
                value == {'sha256': sha(members[path]), 'size_bytes': len(members[path])},
                'Archived source binding: ' + path)
    config = recipe['config']
    require(canonical(config) == canonical(CONFIG), 'Captured exact necessary-only Q-sum configuration')
    descriptor_link(recipe['source_review'], PREFIX + 'driver_source_review.md', members)
    schemas = {
        'trial_admission': 'plaintext-memory-q-sum-trial-admission-v1',
        'trial_started': 'plaintext-memory-q-sum-trial-started-v1',
        'trial_root_started': 'plaintext-memory-q-sum-trial-root-started-v1',
        'trial_root_terminal': 'plaintext-memory-q-sum-trial-root-terminal-v1',
        'post_frozen': 'plaintext-memory-q-sum-post-frozen-v1',
        'post_admission': 'plaintext-memory-q-sum-post-admission-v1',
        'post_started': 'plaintext-memory-q-sum-post-started-v1',
        'post_root_started': 'plaintext-memory-q-sum-post-root-started-v1',
        'post_root_terminal': 'plaintext-memory-q-sum-post-root-terminal-v1',
    }
    values = {name: authority(PREFIX + name + '.json', members, schema)
              for name, schema in schemas.items()}
    for name, value in values.items():
        require(value.get('recipe_sha256') == recipe_sha, 'Authority recipe link: ' + name)
        if name != 'trial_root_started':
            require(value.get('sources') == sources, 'Authority common sources: ' + name)
    trial_admission = values['trial_admission']
    require(set(trial_admission) == {'schema','recipe_sha256','sources','source_review_complete',
                'one_trial_only','actual_ninth_numeric_decode'} and
            trial_admission['source_review_complete'] is True and
            trial_admission['one_trial_only'] is True and
            trial_admission['actual_ninth_numeric_decode'] is False, 'Closed trial admission scope')
    trial_started = values['trial_started']
    require(set(trial_started) == {'schema','recipe_sha256','admission_sha256','sources','config',
                'data_and_custom_science_follow_this_marker'} and
            canonical(trial_started['config']) == canonical(config) and
            trial_started['admission_sha256'] == sha(members[PREFIX + 'trial_admission.json']) and
            trial_started['data_and_custom_science_follow_this_marker'] is True,
            'Trial own STARTED admission link')
    trial_root_started = values['trial_root_started']
    require(set(trial_root_started) == {'schema','actual_exit_code','actual_terminal_chunk','recipe_sha256',
                'expected_result_sha256','expected_result_size_bytes','numerical_result_inspection_follows_this_marker'} and
            type(trial_root_started['actual_exit_code']) is int and trial_root_started['actual_exit_code'] == 0 and
            trial_root_started['expected_result_sha256'] == sha(members[PREFIX + 'trial_result.json']) and
            type(trial_root_started['expected_result_size_bytes']) is int and
            trial_root_started['expected_result_size_bytes'] == len(members[PREFIX + 'trial_result.json']) and
            trial_root_started['numerical_result_inspection_follows_this_marker'] is True,
            'Closed seven-field trial root STARTED opaque-result link')
    trial_terminal = values['trial_root_terminal']
    require(set(trial_terminal) == {'schema','status','actual_exit_code','actual_terminal_chunk','recipe_sha256',
                'sources','trial_result','trial_started','trial_admission','root_started','trial_outcome',
                'interior_distinct_count','independent_verification_pending','all_nine_Eye_messages_solved'},
            'Closed fourteen-field trial terminal')
    typed_terminal(trial_terminal, 'ACCEPTED_COMPLETE_TRIAL')
    require(trial_terminal['actual_terminal_chunk'] == trial_root_started['actual_terminal_chunk'],
            'Trial actual chunk provenance')
    for field, suffix in (('root_started','trial_root_started'), ('trial_result','trial_result'),
                          ('trial_started','trial_started'), ('trial_admission','trial_admission')):
        descriptor_link(trial_terminal[field], PREFIX + suffix + '.json', members)
    outcomes = ('EXCLUDED_BY_CARDINALITY','NO_CARDINALITY_EXCLUSION')
    require(type(trial_terminal['trial_outcome']) is str and trial_terminal['trial_outcome'] in outcomes and
            type(trial_terminal['interior_distinct_count']) is int and
            0 <= trial_terminal['interior_distinct_count'] <= 83 and
            trial_terminal['all_nine_Eye_messages_solved'] is False and
            trial_terminal['independent_verification_pending'] is True,
            'Generic captured count/outcome, not independent census replay')
    frozen = values['post_frozen']
    require(set(frozen) == {'schema','recipe_sha256','sources','trial_result','trial_started',
                'trial_admission','root_terminal'}, 'Closed seven-field post freeze')
    for field, suffix in (('trial_result','trial_result'), ('trial_started','trial_started'),
                          ('trial_admission','trial_admission'), ('root_terminal','trial_root_terminal')):
        descriptor_link(frozen[field], PREFIX + suffix + '.json', members)
    frozen_sha = sha(members[PREFIX + 'post_frozen.json'])
    post_admission = values['post_admission']
    require(set(post_admission) == {'schema','post_frozen_sha256','recipe_sha256','sources',
                'one_post_only','actual_ninth_numeric_decode'} and
            post_admission['post_frozen_sha256'] == frozen_sha and post_admission['one_post_only'] is True and
            post_admission['actual_ninth_numeric_decode'] is False, 'Post admission scope/link')
    post_started = values['post_started']
    require(set(post_started) == {'schema','recipe_sha256','post_frozen_sha256','admission_sha256',
                'sources','config','data_and_custom_science_follow_this_marker'} and
            canonical(post_started['config']) == canonical(config) and
            post_started['post_frozen_sha256'] == frozen_sha and
            post_started['admission_sha256'] == sha(members[PREFIX + 'post_admission.json']) and
            post_started['data_and_custom_science_follow_this_marker'] is True,
            'Post own STARTED authority link')
    post_root_started = values['post_root_started']
    require(type(post_root_started.get('actual_exit_code')) is int and post_root_started['actual_exit_code'] == 0 and
            post_root_started.get('numerical_inspection_follows_this_marker') is True,
            'Post root STARTED scope')
    descriptor_link(post_root_started.get('post_result'), PREFIX + 'post_result.json', members)
    post_terminal = values['post_root_terminal']
    typed_terminal(post_terminal, 'ACCEPTED')
    require(post_terminal['actual_terminal_chunk'] == post_root_started.get('actual_terminal_chunk') and
            post_terminal.get('post_frozen_sha256') == frozen_sha and
            post_terminal.get('admission_sha256') == sha(members[PREFIX + 'post_admission.json']) and
            post_terminal.get('independent_cardinality_certificate_accepted') is True and
            post_terminal.get('necessary_condition_only') is True and post_terminal.get('first_events_counted') is False and
            post_terminal.get('no_exclusion_is_not_SAT_or_key') is True and
            post_terminal.get('actual_ninth_numeric_decode') is False and
            post_terminal.get('key_or_plaintext_recovered') is False and
            post_terminal.get('all_nine_Eye_messages_solved') is False,
            'Captured accepted necessary-only post scope/authority')
    require(type(post_terminal.get('outcome')) is str and post_terminal['outcome'] in outcomes and
            type(post_terminal.get('interior_distinct_count')) is int and
            0 <= post_terminal['interior_distinct_count'] <= 83 and
            post_terminal['outcome'] == trial_terminal['trial_outcome'] and
            post_terminal['interior_distinct_count'] == trial_terminal['interior_distinct_count'],
            'One accepted generic authority census; numerical bodies remain opaque')
    links = (('post_result','post_result'), ('trial_result','trial_result'), ('trial_started','trial_started'),
             ('trial_admission','trial_admission'), ('root_terminal','trial_root_terminal'),
             ('root_started','trial_root_started'))
    for field, suffix in links:
        descriptor_link(post_terminal.get(field), PREFIX + suffix + '.json', members)
        descriptor_link(post_root_started.get(field), PREFIX + suffix + '.json', members)
    descriptor_link(post_terminal.get('post_started'), PREFIX + 'post_started.json', members)
    descriptor_link(post_terminal.get('post_root_started'), PREFIX + 'post_root_started.json', members)
    descriptor_link(post_terminal.get('projection'), 'results/plaintext_memory_q_sum_certificate.json', members)
    helper_path = 'scratch/finish_plaintext_memory_q_sum_post.py'
    descriptor_link(post_root_started.get('helper_source'), helper_path, members)
    descriptor_link(post_terminal.get('helper_source'), helper_path, members)
    require(post_root_started.get('post_frozen_sha256') == frozen_sha and
            post_root_started.get('admission_sha256') == sha(members[PREFIX + 'post_admission.json']),
            'Post root marker frozen/admission link')
    descriptor_link(metadata.get('independent_post_root_terminal'), PREFIX + 'post_root_terminal.json', members)
    return {'exact_nine_source_bindings_checked': True,
            'authority_and_opaque_result_descriptor_links_checked': True,
            'root_terminal_process_claims_preserved_not_reexecuted': True}


def validate_archive(blob):
    archive = parse_json(blob)
    require(type(archive) is dict and set(archive) ==
            {'schema', 'member_count', 'decoded_bytes', 'members', 'metadata'} and
            archive['schema'] == 'plaintext-memory-q-sum-checkpoint-archive-v1' and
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
    require(type(records) is list and len(records) == 26 and
            type(archive['member_count']) is int and archive['member_count'] == 26,
            'Exactly26 archived members')
    paths = [record.get('path') if type(record) is dict else None for record in records]
    require(paths == list(MEMBER_PATHS) and len(set(paths)) == 26 and
            len({path.casefold() for path in paths}) == 26, 'Exact sorted portable path whitelist')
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
    require(python_count == 9, 'Exactly nine Python AST members')
    links = validate_authority_links(members, metadata)
    return members, {'status': 'PASS_BYTE_UTF8_AST_INTEGRITY', 'members': 26,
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
