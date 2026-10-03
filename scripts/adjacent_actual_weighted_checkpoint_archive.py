"""Byte/AST preservation of the current weighted-tiny and actual-root checkpoint.

This module never imports preserved source or parses nested numerical JSON or cells.
The unpinned source draft fails before opening any checkpoint file.
"""

from __future__ import annotations

import ast
import base64
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


ARCHIVE_SHA = 'd9fe937e957e9a417334184e7d758344e324e14baa6e4cbe5b4b6ba58679175f'
ARCHIVE_PATH = "data/generated/adjacent_actual_weighted_checkpoint_archive.json"
PACKET_SCHEMA = "actual-weighted-checkpoint-archive-v2"
PACKET_STATUS = "PRESERVED_BYTE_CHECKPOINT"
CONTRACT = {'schema': 'actual-weighted-checkpoint-byte-contract-v2',
 'plan_sha256': '407f305efc0d14fb6f6fe2f1d8b394bd5eca514ca8a7f366d268cc6f29562148',
 'member_count': 70,
 'decoded_member_bytes': 11762714,
 'base64_value_bytes': 15683720,
 'python_source_count': 16,
 'maximum_decoded_member_total_bytes': 16777216,
 'maximum_outer_JSON_bytes': 25165824,
 'member_map': {'data/raw/manifest.json': {'size_bytes': 18493,
                                           'sha256': '2ff8085ceaafd3fa5f76e464b0127ce707020fe00d006cc9b164c6501f9b24f8',
                                           'maximum_bytes': 262144},
                'scratch/actual_eye_next_direction_review.md': {'size_bytes': 13965,
                                                                'sha256': 'ae649da1c9fc7b73133b95b1c3156875c47ea5d950a5dc73665959cbaac83346',
                                                                'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_allrows.json': {'size_bytes': 70773,
                                                                 'sha256': '9c06c83b1a07311566687bfcf668ba7d0aaed2dc759e44674beee30025b834af',
                                                                 'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_allrows_root_terminal.json': {'size_bytes': 7277,
                                                                               'sha256': '609a83956dc34f53274546bc15eb2d0fcce2a1dadf09b0e9a8505ce623ec337a',
                                                                               'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_allrows_root_terminal_started.json': {'size_bytes': 6006,
                                                                                       'sha256': '9f313d971a4001944609f553758ef5153dc51dfee830d97bf893010ab5234cd2',
                                                                                       'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_compile_admission.json': {'size_bytes': 6086,
                                                                           'sha256': 'ccf551189c160fa2837ce475c4ce82e0ba9c7e620a3e2c98ae1fc868a16a5d1d',
                                                                           'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_compile_result.json': {'size_bytes': 21520,
                                                                        'sha256': '6ef146ee8524a1ed0bb9c741c5ef06cd1aa845dcd6fc727b4c9b34a5d12e4af1',
                                                                        'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_compile_root_terminal.json': {'size_bytes': 7097,
                                                                               'sha256': '8c62c43125cb8046249a0f31eeafea370ed7b0dc01331a8ba177256476e7e1b2',
                                                                               'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_compile_root_terminal_started.json': {'size_bytes': 6006,
                                                                                       'sha256': '437ca8b72f2ae90f5f51d33b5172c0e0614acf885145c9cf5506e5da6aeebe6b',
                                                                                       'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_compile_started.json': {'size_bytes': 5146,
                                                                         'sha256': 'c68a18dd838e102a75bad329a90739034a38910d35a1123a605d001cf7ea5e8e',
                                                                         'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_driver.py': {'size_bytes': 40291,
                                                              'sha256': 'dcca4295a398919370cfd77dbd8b1dc3a32faf6c6b3a0674ce4724262635009a',
                                                              'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_fixture.json': {'size_bytes': 6131,
                                                                 'sha256': '37f21c9fdecef0010b11db4896df7ff2a259be2517140b5b5f5e2348064cf9fe',
                                                                 'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_independent.py': {'size_bytes': 77084,
                                                                   'sha256': '1c3f2434392124982397d33e8ba8b675064ae286783f694270e41a9b445607e6',
                                                                   'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_independent_design.md': {'size_bytes': 9786,
                                                                          'sha256': '532755bbd319a007490a5d2e7b7f26453323590eb75dd700ded23b7f789abc45',
                                                                          'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_independent_frozen.json': {'size_bytes': 6005,
                                                                            'sha256': 'e1b93c47a4f79d1116d7203c502493318cf690af140ab6700a5183ddd1f0e665',
                                                                            'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_independent_source_preparation.json': {'size_bytes': 2857,
                                                                                        'sha256': 'f688db9c2cb76af43a9e2332fbca61997cda395635b4da95e38510016cc85f93',
                                                                                        'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_index.json': {'size_bytes': 17907,
                                                               'sha256': 'cdd91193619244fd755cea25194255754763b690347f739010eeb6fb587a7135',
                                                               'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_input.py': {'size_bytes': 8063,
                                                             'sha256': '97c33d555523f097bf8109886dc2f246b696c9d3b530884800f8eb622c683aa9',
                                                             'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_input_receipt.json': {'size_bytes': 3370,
                                                                       'sha256': '4b6cd02aa949c4ea87aca6ecca43cb194903566d7a1a20303bafc640e6a03df5',
                                                                       'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_layout.py': {'size_bytes': 7894,
                                                              'sha256': '6728126525d761ba38e9978d4bf0fa22d1a524a0e6c4497a7c91e46ebe9c8068',
                                                              'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_preplan.json': {'size_bytes': 13921,
                                                                 'sha256': '2c281bf1f2a81bb58df9ac92d33677cb76d5b78f8aa3a59aa23b31d7df99cf6d',
                                                                 'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_recipe.json': {'size_bytes': 16597,
                                                                'sha256': '71392484a1f4ed1c3faa773c072d7c80d9e788e19fb121552ce33e040fa6d11d',
                                                                'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_preparation_scope.json': {'size_bytes': 7085,
                                                                                'sha256': '65ff1a16e9d7b3144716f037ea6a1bc7a2869cfc7c04cbe6378e5272bacbb552',
                                                                                'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_proof.json': {'size_bytes': 11406,
                                                                    'sha256': 'e5e051e81ca2f51feb3e69840bad28a33eb9994e73c86f3c5437137f982abff4',
                                                                    'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_proof_root_terminal.json': {'size_bytes': 7184,
                                                                                  'sha256': '3b9811e9a508e7d9aa80e34461cbe46811ea637bd31b1f4067ed6716b73d248f',
                                                                                  'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_proof_root_terminal_started.json': {'size_bytes': 6004,
                                                                                          'sha256': '0d8cf22bdf42850c7f88e6f4aa5ecac5a7f5c852618b6bc2b6cb6f183ccc6fe1',
                                                                                          'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_query_admission.json': {'size_bytes': 7018,
                                                                              'sha256': '01706a947e32c6870d7834099c59d776fbb87feb186da5f714ecb61c97f9abaf',
                                                                              'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_query_result.json': {'size_bytes': 12108,
                                                                           'sha256': '8310828aa695fbd3959201a1786017860564c8d1a4a586fa5bb68fbc5c767dcb',
                                                                           'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_query_root_terminal.json': {'size_bytes': 7097,
                                                                                  'sha256': 'f6bbbb360d05e751943caafafc9d1fc149bfcd3972031c26c65eee0194e21379',
                                                                                  'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_query_root_terminal_started.json': {'size_bytes': 6004,
                                                                                          'sha256': '1d8f2c61d675edd7fdd596102f888c1b310c5eb0bf44d3304eddaa8d167a93be',
                                                                                          'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_query_started.json': {'size_bytes': 6172,
                                                                            'sha256': 'd8159363c8e92792fdb83d250c6fea2c2ecfff8e4f1fc434b35e930efa08f1ec',
                                                                            'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_redundancy.json': {'size_bytes': 5113,
                                                                         'sha256': '8d325028b8c1b0ed62ce24b20bfb1588b049175ed5b2ae89a009b6fcc69b2fb0',
                                                                         'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_root_review.json': {'size_bytes': 8275,
                                                                     'sha256': 'c3bb6943dc9c878b1f08a5c2d01b17518e4324378d0d1910788977af9f55d4e3',
                                                                     'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_source_design.md': {'size_bytes': 13419,
                                                                     'sha256': 'b0b032e41ae744231ea33474d5ee43335ef1392e064a307595357defee6e9c94',
                                                                     'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_source_peer_review.md': {'size_bytes': 12273,
                                                                          'sha256': '9b3fdf2cb0bfc5b8da3458a3bf3f52ff9261e892c62f64429ae728c06758d7cf',
                                                                          'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_verify_allrows_admission.json': {'size_bytes': 6836,
                                                                                  'sha256': '3c1551d4ff2b3f217ae665ba3c9a3e676c75217a03d02d9391853b248e7698da',
                                                                                  'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_verify_allrows_started.json': {'size_bytes': 7040,
                                                                                'sha256': '7192332c949fcaf6a60ba0e77059c32601fe58defcb26a593c5b29c1e42277eb',
                                                                                'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_verify_root_admission.json': {'size_bytes': 7223,
                                                                               'sha256': '288d36fbf3a4d246c4cff60c519fd3a7969e99b6c99b9dcad02b4a0535e3c924',
                                                                               'maximum_bytes': 262144},
                'scratch/actual_eye_pair_boolean_verify_root_started.json': {'size_bytes': 7270,
                                                                             'sha256': '26ebc2ae7709e4bc273fd0d5d7c8096df6dab2151c910d4df5eccf2732962089',
                                                                             'maximum_bytes': 262144},
                'scratch/finnish_language_bestfirst_recipe_draft.json': {'size_bytes': 8142,
                                                                         'sha256': 'a00ac933427dbb78a935950162f9a4c0c61a460bab3b30c1f72bf33825da6c3a',
                                                                         'maximum_bytes': 262144},
                'scratch/finnish_language_pair_boolean.py': {'size_bytes': 26993,
                                                             'sha256': '7905c266250363aa11ab5c5e706fcc77709e2167ef18889690a6e44d12b5f07f',
                                                             'maximum_bytes': 262144},
                'scratch/finnish_language_pair_boolean_fullsize_compile.py': {'size_bytes': 23323,
                                                                              'sha256': 'c7541695c0641ec3186e0b56100d8e80d4268164a1a179a504b1542317afddf5',
                                                                              'maximum_bytes': 262144},
                'scratch/finnish_language_pair_boolean_fullsize_format.py': {'size_bytes': 9788,
                                                                             'sha256': '2aff9337f57286749e7896b6be1822c5cd65ccacb185619f4990fc90f20e7d7f',
                                                                             'maximum_bytes': 262144},
                'scratch/finnish_language_pair_boolean_fullsize_independent.py': {'size_bytes': 31340,
                                                                                  'sha256': '9a7e798093eba5ed60c280cce9fc1eb718730eee067891d26f77a239861cb9ac',
                                                                                  'maximum_bytes': 262144},
                'scratch/finnish_language_pair_boolean_head.py': {'size_bytes': 13627,
                                                                  'sha256': '985937701d8ba5dcac1b813edf451da80edc2ce3d46219e49fbbd1daae8f25b0',
                                                                  'maximum_bytes': 262144},
                'scratch/finnish_language_pair_boolean_head_controls.py': {'size_bytes': 28033,
                                                                           'sha256': 'f31dc14d8d849ecb514fd8f1a54cb69c316a539b4f28401ef68ea4eb1f33c2ff',
                                                                           'maximum_bytes': 262144},
                'scratch/finnish_language_suffix_bestfirst.py': {'size_bytes': 33837,
                                                                 'sha256': 'ad1e93981bb93bc5cfde1df8c1aa7218c9b1ddcea7b59904696ea835aa458f44',
                                                                 'maximum_bytes': 262144},
                'scratch/finnish_language_suffix_kernel_controls.py': {'size_bytes': 28979,
                                                                       'sha256': '96fed38d15aa4a4c5cf4ec03843726536848d27ffda94c8ee79c5070ae1d864a',
                                                                       'maximum_bytes': 262144},
                'scratch/finnish_language_suffix_kernel_recipe_draft.json': {'size_bytes': 8386,
                                                                             'sha256': '297f33df5b6d58cf73763bc3c6ee6e9e1f547353858c4ef33bf24080929925bf',
                                                                             'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor.py': {'size_bytes': 22946,
                                                                       'sha256': '3c331649513594281f2e534730d83a52209c49e3ae3125340bd09f248082153a',
                                                                       'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_acceptance.json': {'size_bytes': 4293,
                                                                                    'sha256': '8c4bbeda3fda2bda5b101736350554f2baca7d35edcd4713df658fb0fabfee9b',
                                                                                    'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_audit.json': {'size_bytes': 5843,
                                                                               'sha256': '9915f749dba6d85784c12a3f4ae075b6e4d04a2ea280a693158befe21f57649c',
                                                                               'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_audit.py': {'size_bytes': 56756,
                                                                             'sha256': '77ccacf78501fb148ee904eaab2058582c90fc0a89b33e1d733f33ab7f04a443',
                                                                             'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_audit_frozen.json': {'size_bytes': 3216,
                                                                                      'sha256': 'bfa75aaa128e073abd22e961908aa01b9e40cf8e6bc148c74b66c89b7a4b5657',
                                                                                      'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_audit_started.json': {'size_bytes': 3540,
                                                                                       'sha256': 'f11cbcd0fcdb809f01676576ac61c4367eef9177100401b686079c5abb947f27',
                                                                                       'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_controls.json': {'size_bytes': 10779837,
                                                                                  'sha256': 'b4ac2ceb88a01646344601d6f49a71c8df5477749403e899516d34cbb5d48a3c',
                                                                                  'maximum_bytes': 16777216},
                'scratch/finnish_language_weighted_second_anchor_controls.py': {'size_bytes': 28793,
                                                                                'sha256': '5441c20c9cc48b31ba31969594ad41584097894007b106a7d604f38c36622f38',
                                                                                'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_preplan.json': {'size_bytes': 14910,
                                                                                 'sha256': '09529c897b4fa04c46013c6bea43411845f2c779b5d0d8c3838c4200d785f5e8',
                                                                                 'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_recipe.json': {'size_bytes': 19291,
                                                                                'sha256': 'fca0a7c6e62dc448a5872da43b2886f3c47cad9e393cb9dd4eab2524f5c7bb15',
                                                                                'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_root_review.json': {'size_bytes': 5720,
                                                                                     'sha256': '3834910755eb5db8702e7638cdeafee663c81bc617f22e8f12e10f0a9ffabc06',
                                                                                     'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_root_terminal.json': {'size_bytes': 3899,
                                                                                       'sha256': 'd898b0a01b6012d053323dad012a8a14f43f5e9123954aa4a09652bc7852493e',
                                                                                       'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_run_admission.json': {'size_bytes': 3680,
                                                                                       'sha256': 'b9c4c20c7b7626f1a77c971475bc510ac7d133ee8982a39fdac301d5da3898b9',
                                                                                       'maximum_bytes': 262144},
                'scratch/finnish_language_weighted_second_anchor_started.json': {'size_bytes': 3380,
                                                                                 'sha256': 'cc7983b311596e21ce9dda45c31b6500c55c43758c8e12168bc7106bf7a2bbe1',
                                                                                 'maximum_bytes': 262144},
                'scratch/language_weighted_second_anchor_design.md': {'size_bytes': 21448,
                                                                      'sha256': '748bb2a1766d216d259331d1b773d21265dc11359d4beadf1e3bf1859a93b4aa',
                                                                      'maximum_bytes': 262144},
                'scratch/language_weighted_second_anchor_independent.md': {'size_bytes': 16110,
                                                                           'sha256': 'f97ec10099d6d1d2403535c99fc502609777eff005c9dab92f870816e3e0f88c',
                                                                           'maximum_bytes': 262144},
                'scratch/language_weighted_second_anchor_independent_source_preparation.json': {'size_bytes': 2368,
                                                                                                'sha256': '7ab40bb5c8810fbb3abcc7d48f420b990aea518c63254c1bcf670860ce9ce57f',
                                                                                                'maximum_bytes': 262144},
                'scratch/language_weighted_second_anchor_root_preparation_scope.json': {'size_bytes': 7315,
                                                                                        'sha256': 'c75b283295d8627858b699300421aae59573970b3d509923a97c45c9a5829eaf',
                                                                                        'maximum_bytes': 262144},
                'scratch/language_weighted_second_anchor_source_note.md': {'size_bytes': 5956,
                                                                           'sha256': 'c41b9e61bbdb52aa4865cfdfd3f84f235fce398b7bf6abd1fba2c6d13b16a12d',
                                                                           'maximum_bytes': 262144},
                'scratch/language_weighted_second_anchor_source_peer_review.md': {'size_bytes': 9390,
                                                                                  'sha256': 'ec310ebd12afa08eb836dddfb3628cf5599c12388ae11ed9b33674e5a277999a',
                                                                                  'maximum_bytes': 262144},
                'scripts/adjacent_guarded_pair_archive.py': {'size_bytes': 21773,
                                                             'sha256': 'd6851b66e88b0f650f4f1366402f82ae6e758bce11ffb83d892f5c80fa0ab0a9',
                                                             'maximum_bytes': 262144}},
 'binary': {'source_path': 'scratch/actual_eye_pair_boolean_table.bin',
            'tracked_path': 'data/generated/adjacent_actual_eye_pair_boolean_table.bin',
            'size_bytes': 21328704,
            'sha256': '374ce3195e02675bd37a4c4fb5c11e07e6eb6e051f5336ad3d5542d9568c283a'},
 'claims': {'all_nine_Eye_messages_solved': False,
            'weighted': {'status': 'PASS_FIXED_TINY_AND_SAVED_INDEPENDENT_PROOF',
                         'tiny_only': True,
                         'literal_keys': 216,
                         'legal_prefixes': 1362,
                         'valid_prefixes': 1218,
                         'cells': 8092,
                         'strict_maximum_bound_improvements': 245,
                         'strict_improvements_may_include_INF': True,
                         'finite_exact_matching_gains': 66,
                         'fullsize_benefit_or_Eye_recovery_proved': False},
            'actual': {'classification': 'NECESSARY_NONEMPTY_CLOSE_THIS_TEST',
                       'first_eight_only': True,
                       'root_matrices_nonempty': 8,
                       'root_relation': 'R(x,y) iff x in Q and y != x',
                       'true_cells_in_each_root_matrix': 2214,
                       'tracked_labels': 7,
                       'first_event_domain_removals': 56,
                       'abstract_binary_factors_jointly_satisfied': True,
                       'physical_key_witness': False,
                       'full_message_rankword_witness': False,
                       'decoded_plaintext': False,
                       'actual_ninth_UTF8_CSV_integer_decoded': False,
                       'whole_CSV_opaque_integrity_included_actual_ninth_raw_bytes': True,
                       'accepted_deduction_path': 'scratch/actual_eye_pair_boolean_root_redundancy.json',
                       'accepted_deduction_sha256': '8d325028b8c1b0ed62ce24b20bfb1588b049175ed5b2ae89a009b6fcc69b2fb0'},
            'verification': 'Accepted stage facts preserved as constants and original opaque evidence; '
                            'default checks only byte integrity and Python AST syntax.'},
 'provenance_boundary': {'self_contained_current_checkpoint_bytes_and_direct_recipe_sources': True,
                         'complete_historical_transitive_evidence_closure': False,
                         'historical_commitments_retained_in_embedded_bytes_but_not_replayed': True,
                         'omitted_historical_operator_source': {'path': 'scratch/coupled_bitset_design.py',
                                                                'sha256': 'a1b2ae270c20b48a1cc604aa17f30c0aecc662215c7a0d66ff68f5da0d581e06'},
                         'omitted': 'Historical packet/proof/payload recursion, models/F, private or '
                                    'withheld fixtures, raw CSV, corpus/count inputs, mutable ledgers '
                                    'and external primary-source documents.',
                         'optional_rebuild_implemented': False},
 'source_cohort': ['scratch/actual_weighted_checkpoint_archive_plan_v2.json',
                   'scratch/actual_weighted_checkpoint_builder_v2.py',
                   'scratch/adjacent_actual_weighted_checkpoint_archive_draft_v2.py',
                   'scratch/ACTUAL_WEIGHTED_CHECKPOINT_note_draft_v2.md',
                   'scratch/actual_weighted_checkpoint_identity_amendment_v2.json',
                   'scratch/actual_weighted_checkpoint_preservation_review.md',
                   'scratch/actual_weighted_checkpoint_implementation_peer_review_v2.md'],
 'default_policy': {'outer_JSON_reads': 1,
                    'canonical_base64_member_decodes': 70,
                    'nested_JSON_member_parses': 0,
                    'python_AST_parses': 16,
                    'tracked_binary_hash_streams': 1,
                    'custom_imports_or_source_execution': 0,
                    'numerical_proof_replay_or_cell_decodes': 0,
                    'writes': 0}}


class IntegrityError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise IntegrityError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def equal(actual, expected, name):
    require(canonical(actual) == canonical(expected), name + " differs")


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def sha64(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def duplicate_free(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate outer JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise IntegrityError("nonfinite JSON number: " + value)


def identity(value):
    return (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns,
            getattr(value, "st_birthtime_ns", None))


def checked_path(root, relative):
    require(type(relative) is str and relative and "\\" not in relative,
            "invalid fixed relative path")
    require(not relative.startswith("/") and all(p not in ("", ".", "..") for p in relative.split("/")),
            "invalid fixed relative path")
    path = root.joinpath(*relative.split("/"))
    try:
        path.resolve().relative_to(root)
    except ValueError as exc:
        raise IntegrityError("fixed path escapes repository") from exc
    return path


def check_held(handle, path, expected_identity):
    require(identity(os.fstat(handle.fileno())) == expected_identity, "held file identity changed")
    require(identity(path.stat()) == expected_identity, "path no longer names the held file")


def packet_read(handle, path):
    before = os.fstat(handle.fileno())
    require(stat.S_ISREG(before.st_mode), "packet is not a regular file")
    require(0 < before.st_size <= CONTRACT["maximum_outer_JSON_bytes"], "packet extent outside cap")
    observed = identity(before)
    check_held(handle, path, observed)
    blob = handle.read(CONTRACT["maximum_outer_JSON_bytes"] + 1)
    require(len(blob) == before.st_size, "packet extent/read mismatch")
    require(len(blob) <= CONTRACT["maximum_outer_JSON_bytes"], "packet read exceeds cap")
    check_held(handle, path, observed)
    require(sha256(blob) == ARCHIVE_SHA, "packet SHA256 mismatch")
    return blob, observed


def binary_integrity(root, stack):
    description = CONTRACT["binary"]
    path = checked_path(root, description["tracked_path"])
    digest = hashlib.sha256()
    total = 0
    handle = stack.enter_context(path.open("rb"))
    before = os.fstat(handle.fileno())
    require(stat.S_ISREG(before.st_mode), "tracked binary is not a regular file")
    require(before.st_size == description["size_bytes"], "tracked binary extent mismatch")
    observed = identity(before)
    check_held(handle, path, observed)
    remaining = description["size_bytes"]
    while remaining:
        chunk = handle.read(min(1024 * 1024, remaining))
        require(bool(chunk), "tracked binary ended early")
        digest.update(chunk)
        total += len(chunk)
        remaining -= len(chunk)
    require(handle.read(1) == b"", "tracked binary has trailing bytes")
    check_held(handle, path, observed)
    require(total == description["size_bytes"], "tracked binary byte count mismatch")
    require(digest.hexdigest() == description["sha256"], "tracked binary SHA256 mismatch")
    report = {"tracked_path": description["tracked_path"], "size_bytes": total,
              "sha256": digest.hexdigest(), "hash_streams": 1, "cell_decodes": 0}
    return report, handle, path, observed


def context_check(value):
    expected_keys = {"schema", "plan_sha256", "root_review_sha256", "build_admission_sha256",
                     "build_started_sha256", "contract_sha256", "source_bindings"}
    require(type(value) is dict and set(value) == expected_keys, "construction context shape mismatch")
    require(value["schema"] == "actual-weighted-checkpoint-construction-context-v2",
            "construction context schema mismatch")
    require(value["plan_sha256"] == CONTRACT["plan_sha256"], "context plan pin mismatch")
    require(value["contract_sha256"] == sha256(canonical(CONTRACT)), "context contract pin mismatch")
    for key in ("root_review_sha256", "build_admission_sha256", "build_started_sha256"):
        require(sha64(value[key]), "context " + key + " is not a SHA256")
    bindings = value["source_bindings"]
    require(type(bindings) is dict and set(bindings) == set(CONTRACT["source_cohort"]),
            "construction source cohort mismatch")
    require(all(sha64(value) for value in bindings.values()), "construction source pin malformed")


def packet_check(blob):
    value = json.loads(blob.decode("utf-8"), object_pairs_hook=duplicate_free,
                       parse_constant=reject_constant)
    expected_keys = {"schema", "status", "encoding", "plan_sha256", "member_count",
                     "decoded_member_bytes", "base64_value_bytes", "python_source_count",
                     "binary", "claims", "provenance_boundary", "default_policy",
                     "construction_context", "members"}
    require(type(value) is dict and set(value) == expected_keys, "outer packet shape mismatch")
    require(value["schema"] == PACKET_SCHEMA, "outer packet schema mismatch")
    require(value["status"] == PACKET_STATUS, "outer packet status mismatch")
    require(value["encoding"] == "canonical-base64-exact-original-utf8-v1", "encoding mismatch")
    for key in ("plan_sha256", "member_count", "decoded_member_bytes", "base64_value_bytes",
                "python_source_count", "claims", "provenance_boundary", "default_policy"):
        equal(value[key], CONTRACT[key], "packet " + key)
    tracked = {key: CONTRACT["binary"][key] for key in ("tracked_path", "size_bytes", "sha256")}
    equal(value["binary"], tracked, "packet tracked binary")
    context_check(value["construction_context"])
    records = value["members"]
    require(type(records) is dict and set(records) == set(CONTRACT["member_map"]), "closed member paths differ")
    decoded_bytes = encoded_bytes = python_sources = 0
    for path, description in CONTRACT["member_map"].items():
        record = records[path]
        require(type(record) is dict and set(record) == {"path", "size_bytes", "sha256", "base64"},
                "member record shape differs: " + path)
        equal({key: record[key] for key in ("path", "size_bytes", "sha256")},
              {"path": path, "size_bytes": description["size_bytes"], "sha256": description["sha256"]},
              "member descriptor " + path)
        encoded = record["base64"]
        require(type(encoded) is str, "base64 member is not a string")
        require(len(encoded) == 4 * ((description["size_bytes"] + 2) // 3),
                "encoded member extent differs: " + path)
        encoded_ascii = encoded.encode("ascii")
        original = base64.b64decode(encoded_ascii, validate=True)
        require(base64.b64encode(original) == encoded_ascii, "noncanonical base64 member: " + path)
        require(len(original) == description["size_bytes"] <= description["maximum_bytes"],
                "decoded member extent differs: " + path)
        require(sha256(original) == description["sha256"], "member SHA256 differs: " + path)
        text = original.decode("utf-8")
        if path.endswith(".py"):
            ast.parse(text, filename=path)
            python_sources += 1
        decoded_bytes += len(original)
        encoded_bytes += len(encoded_ascii)
        require(decoded_bytes <= CONTRACT["maximum_decoded_member_total_bytes"], "decoded total exceeds cap")
    require(decoded_bytes == CONTRACT["decoded_member_bytes"], "decoded total differs")
    require(encoded_bytes == CONTRACT["base64_value_bytes"], "base64 total differs")
    require(python_sources == CONTRACT["python_source_count"], "Python AST count differs")
    return {"member_count": len(records), "decoded_member_bytes": decoded_bytes,
            "base64_value_bytes": encoded_bytes, "python_AST_parses": python_sources,
            "nested_JSON_member_parses": 0, "source_imports_or_execution": 0}


def verify():
    require(not sys.flags.optimize, "optimized Python is refused")
    require(sha64(ARCHIVE_SHA), "Unpinned source draft: ARCHIVE_SHA must be installed before any file read")
    root = Path(__file__).resolve().parents[1]
    path = checked_path(root, ARCHIVE_PATH)
    with ExitStack() as stack:
        handle = stack.enter_context(path.open("rb"))
        blob, observed = packet_read(handle, path)
        members = packet_check(blob)
        binary, binary_handle, binary_path, binary_observed = binary_integrity(root, stack)
        check_held(handle, path, observed)
        check_held(binary_handle, binary_path, binary_observed)
    return {"schema": "actual-weighted-checkpoint-integrity-result-v2", "status": "PASS",
            "mode": "BYTE_AST_INTEGRITY_ONLY", "packet_sha256": ARCHIVE_SHA,
            "packet_reads": 1, "packet_bytes": len(blob), "members": members,
            "binary": binary, "numerical_proof_replay": False,
            "complete_historical_transitive_evidence_closure": False,
            "all_nine_Eye_messages_solved": False}


def main():
    try:
        require(len(sys.argv) == 1, "default accepts no runtime/rebuild arguments")
        result = verify()
    except Exception as exc:
        print(json.dumps({"status": "FAILED", "error": type(exc).__name__ + ": " + str(exc)},
                         sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
