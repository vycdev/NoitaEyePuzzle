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
ARCHIVE = 'data/generated/affine_shuffle_edge_four_checkpoint_archive.json'
ARCHIVE_SHA = 'efdc141d80a43b4e824e84e53e85fd3c7f855784298ca6d8f9e857ae71b5dc53'
MAX_ARCHIVE_BYTES = 8388608
MAX_SOURCE_AUTHORITY_BYTES = 1048576
PREFIX = 'scratch/affine_shuffle_edge_four_'
COHORT = (
    'scratch/multiplier_edge_first8_reader_draft.py',
    PREFIX + 'core.py', PREFIX + 'verify.py', PREFIX + 'trial.py', PREFIX + 'postcheck.py',
    PREFIX + 'core_design.md', PREFIX + 'control_design.md',
    'scratch/affine_shuffle_edge_followon_source_note.md', 'scripts/rotation_shuffle_probe.py',
    'scratch/actual_eye_pair_boolean_independent.py',
    'scratch/multiplier_edge_first8_reader_source_note.md',
    PREFIX + 'stage_design.md', PREFIX + 'independent.md',
)
MEMBER_PATHS = tuple(sorted(COHORT + (
    'scratch/affine_shuffle_edge_four_driver_source_review.md',
    PREFIX + 'recipe.json',
    PREFIX + 'trial_admission.json', PREFIX + 'trial_started.json',
    PREFIX + 'trial_result.json', PREFIX + 'trial_root_started.json',
    PREFIX + 'trial_root_terminal.json', PREFIX + 'post_frozen.json',
    PREFIX + 'post_admission.json', PREFIX + 'post_started.json',
    PREFIX + 'post_result.json', PREFIX + 'post_root_started.json',
    PREFIX + 'post_root_terminal.json',
    'results/affine_shuffle_edge_four_certificate.json',
    'scratch/prepare_affine_shuffle_edge_four_freeze.py',
    'scratch/accept_affine_shuffle_edge_four_trial.py',
    'scratch/finish_affine_shuffle_edge_four_post.py',
)))
OPAQUE_NUMERICAL = (
    PREFIX + 'trial_result.json', PREFIX + 'post_result.json',
    'results/affine_shuffle_edge_four_certificate.json',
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
    recipe = authority(recipe_path, members, 'affine-shuffle-edge-four-recipe-v1')
    recipe_sha = sha(members[recipe_path])
    sources = recipe.get('sources')
    require(type(sources) is dict and set(sources) == set(COHORT), 'Exact thirteen recipe sources')
    for path in COHORT:
        value = sources[path]
        require(type(value) is dict and set(value) == {'sha256', 'size_bytes'} and
                type(value.get('size_bytes')) is int and
                value == {'sha256': sha(members[path]), 'size_bytes': len(members[path])},
                'Archived source binding: ' + path)
    config = recipe.get('config')
    actions = [
        {'action': 'move_top_to_82', 'm': 1, 'b': 1, 'repeat_forbidden_rank': 82, 'interior_rank_count': 27},
        {'action': 'reverse', 'm': 82, 'b': 82, 'repeat_forbidden_rank': 82, 'interior_rank_count': 27},
        {'action': 'interleave_cut41_first1', 'm': 42, 'b': 41, 'repeat_forbidden_rank': 1, 'interior_rank_count': 27},
        {'action': 'inverse_interleave_cut41_first1', 'm': 2, 'b': 1, 'repeat_forbidden_rank': 41, 'interior_rank_count': 26},
    ]
    require(type(config) is dict and type(config.get('N')) is int and config['N'] == 83 and
            config.get('actions') == actions and config.get('rank_book') == [0] + list(range(33, 59)) and
            config.get('body_events') == 914 and config.get('postfirst_edges') == 906 and
            config.get('body_resets') == 8 and
            config.get('phase_exponent') == 'current_event_index_minus_one' and
            config.get('first_rank_or_reset_equations_or_gauge_used') is False and
            config.get('interior_ranks_remove_only_action_repeat_rank') is True and
            config.get('interior_zero_rank_retained_in_all_actions') is True and
            config.get('actual_ninth_numeric_decode') is False and
            config.get('necessary_condition_only') is True and
            config.get('matching_or_search_or_plaintext_equality_used') is False,
            'Captured fixed four-action necessary recipe scope')
    descriptor_link(recipe.get('source_review'), PREFIX + 'driver_source_review.md', members)
    schemas = {
        'trial_admission': 'affine-shuffle-edge-four-trial-admission-v1',
        'trial_started': 'affine-shuffle-edge-four-trial-started-v1',
        'trial_root_started': 'affine-shuffle-edge-four-trial-root-started-v1',
        'trial_root_terminal': 'affine-shuffle-edge-four-trial-root-terminal-v1',
        'post_frozen': 'affine-shuffle-edge-four-post-frozen-v1',
        'post_admission': 'affine-shuffle-edge-four-post-admission-v1',
        'post_started': 'affine-shuffle-edge-four-post-started-v1',
        'post_root_started': 'affine-shuffle-edge-four-post-root-started-v1',
        'post_root_terminal': 'affine-shuffle-edge-four-post-root-terminal-v1',
    }
    values = {name: authority(PREFIX + name + '.json', members, schema)
              for name, schema in schemas.items()}
    for name, value in values.items():
        require(value.get('recipe_sha256') == recipe_sha, 'Authority recipe link: ' + name)
        if name not in ('trial_root_started', 'post_root_started'):
            require(value.get('sources') == sources, 'Authority common sources: ' + name)
    trial_admission = values['trial_admission']
    require(trial_admission.get('source_review_complete') is True and
            trial_admission.get('one_trial_only') is True and
            trial_admission.get('actual_ninth_numeric_decode') is False, 'Trial admission scope')
    trial_started = values['trial_started']
    require(trial_started.get('config') == config and trial_started.get('admission_sha256') == sha(members[PREFIX + 'trial_admission.json']) and
            trial_started.get('data_and_custom_science_follow_this_marker') is True,
            'Trial own STARTED admission link')
    trial_root_started = values['trial_root_started']
    require(type(trial_root_started.get('actual_exit_code')) is int and
            trial_root_started['actual_exit_code'] == 0 and
            trial_root_started.get('expected_result_sha256') == sha(members[PREFIX + 'trial_result.json']) and
            type(trial_root_started.get('expected_result_size_bytes')) is int and
            trial_root_started['expected_result_size_bytes'] == len(members[PREFIX + 'trial_result.json']) and
            trial_root_started.get('numerical_result_inspection_follows_this_marker') is True,
            'Trial root STARTED opaque-result link')
    trial_terminal = values['trial_root_terminal']
    typed_terminal(trial_terminal, 'ACCEPTED_COMPLETE_TRIAL')
    require(trial_terminal['actual_terminal_chunk'] == trial_root_started.get('actual_terminal_chunk'),
            'Trial actual chunk provenance')
    for field, suffix in (('root_started', 'trial_root_started'),
                          ('trial_result', 'trial_result'), ('trial_started', 'trial_started'),
                          ('trial_admission', 'trial_admission')):
        descriptor_link(trial_terminal.get(field), PREFIX + suffix + '.json', members)
    require(trial_terminal.get('all_nine_Eye_messages_solved') is False and
            trial_terminal.get('independent_certificate_verification_pending') is True,
            'Trial terminal does not substitute for independent arithmetic')
    frozen = values['post_frozen']
    for field, suffix in (('trial_result', 'trial_result'), ('trial_started', 'trial_started'),
                          ('trial_admission', 'trial_admission'),
                          ('root_terminal', 'trial_root_terminal')):
        descriptor_link(frozen.get(field), PREFIX + suffix + '.json', members)
    post_admission = values['post_admission']
    frozen_sha = sha(members[PREFIX + 'post_frozen.json'])
    require(post_admission.get('post_frozen_sha256') == frozen_sha and
            post_admission.get('one_post_only') is True and
            post_admission.get('actual_ninth_numeric_decode') is False, 'Post admission scope/link')
    post_started = values['post_started']
    require(post_started.get('config') == config and post_started.get('post_frozen_sha256') == frozen_sha and
            post_started.get('admission_sha256') == sha(members[PREFIX + 'post_admission.json']) and
            post_started.get('data_and_custom_science_follow_this_marker') is True,
            'Post own STARTED authority link')
    post_root_started = values['post_root_started']
    require(type(post_root_started.get('actual_exit_code')) is int and
            post_root_started['actual_exit_code'] == 0 and
            post_root_started.get('numerical_inspection_follows_this_marker') is True,
            'Post root STARTED scope')
    descriptor_link(post_root_started.get('expected_result'), PREFIX + 'post_result.json', members)
    post_terminal = values['post_root_terminal']
    typed_terminal(post_terminal, 'ACCEPTED')
    require(post_terminal['actual_terminal_chunk'] == post_root_started.get('actual_terminal_chunk') and
            post_terminal.get('all_nine_Eye_messages_solved') is False, 'Post captured terminal scope')
    require(post_terminal.get('post_frozen_sha256') == frozen_sha and
            post_terminal.get('admission_sha256') == sha(members[PREFIX + 'post_admission.json']) and
            post_terminal.get('independent_scalar_certificates_accepted') is True and
            post_terminal.get('necessary_condition_only') is True and
            post_terminal.get('no_exclusion_is_not_SAT_or_key') is True and
            post_terminal.get('key_or_plaintext_recovered') is False and
            post_terminal.get('actual_ninth_numeric_decode') is False,
            'Captured accepted necessary-only post scope/authority')
    require(type(post_terminal.get('excluded')) is int and type(post_terminal.get('no_exclusion')) is int and
            0 <= post_terminal['excluded'] <= 4 and 0 <= post_terminal['no_exclusion'] <= 4 and
            post_terminal['excluded'] + post_terminal['no_exclusion'] == 4 and
            post_terminal['excluded'] == trial_terminal.get('excluded') and
            post_terminal['no_exclusion'] == trial_terminal.get('no_exclusion'),
            'Captured complete four-action authority census; bodies remain opaque')
    for field, path in (('root_started', PREFIX + 'post_root_started.json'),
                        ('post_result', PREFIX + 'post_result.json'),
                        ('post_started', PREFIX + 'post_started.json'),
                        ('trial_result', PREFIX + 'trial_result.json'),
                        ('trial_started', PREFIX + 'trial_started.json'),
                        ('trial_admission', PREFIX + 'trial_admission.json'),
                        ('trial_root_terminal', PREFIX + 'trial_root_terminal.json'),
                        ('trial_root_started', PREFIX + 'trial_root_started.json'),
                        ('projection', 'results/affine_shuffle_edge_four_certificate.json')):
        descriptor_link(post_terminal.get(field), path, members)
    descriptor_link(post_root_started.get('helper_source'), 'scratch/finish_affine_shuffle_edge_four_post.py', members)
    descriptor_link(post_terminal.get('helper_source'), 'scratch/finish_affine_shuffle_edge_four_post.py', members)
    require(post_root_started.get('post_frozen_sha256') == frozen_sha and
            post_root_started.get('admission_sha256') == sha(members[PREFIX + 'post_admission.json']),
            'Post root marker frozen/admission link')
    descriptor_link(metadata.get('independent_post_root_terminal'),
                    PREFIX + 'post_root_terminal.json', members)
    return {'exact_thirteen_source_bindings_checked': True,
            'authority_and_opaque_result_descriptor_links_checked': True,
            'root_terminal_process_claims_preserved_not_reexecuted': True}


def validate_archive(blob):
    archive = parse_json(blob)
    require(type(archive) is dict and set(archive) ==
            {'schema', 'member_count', 'decoded_bytes', 'members', 'metadata'} and
            archive['schema'] == 'affine-shuffle-edge-four-checkpoint-archive-v1' and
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
    require(type(records) is list and len(records) == 30 and
            type(archive['member_count']) is int and archive['member_count'] == 30,
            'Exactly30 archived members')
    paths = [record.get('path') if type(record) is dict else None for record in records]
    require(paths == list(MEMBER_PATHS) and len(set(paths)) == 30 and
            len({path.casefold() for path in paths}) == 30, 'Exact sorted portable path whitelist')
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
    links = validate_authority_links(members, metadata)
    return members, {'status': 'PASS_BYTE_UTF8_AST_INTEGRITY', 'members': 30,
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
