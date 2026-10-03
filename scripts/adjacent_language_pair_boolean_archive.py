"""Optional43 SOURCE DRAFT: byte/source/provenance integrity only.

Own archive pin None fails before payload reads. Seven exact parent/self packet
reads plus one raw tracked-G streaming hash; numerical member bodies opaque.
No loose scratch evidence, source imports, kernel/native/query/search replay.
"""
import ast
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE_PATH='results/adjacent_language_pair_boolean_attempt.json'
ARCHIVE_SHA='01352020a4e614f1276110691a3295b280a2677f0615bc9b98a65f2914ca50d8'
SCHEMA='adjacent_language_pair_boolean_optional_archive_v1'
CONTRACT={'configuration': {'archive_JSON_reads': 7,
                   'direct_binary_artifacts': 1,
                   'fixed_evidence': 84,
                   'local_UTF8_members': 91,
                   'local_embedded_binary_members': 0,
                   'numerical_bodies': 'opaque',
                   'owner_import_or_execution': False,
                   'parent_resolved_members': 1168,
                   'raw_binary_integrity_reads': 1,
                   'recipe_bindings': 92,
                   'resolved_packet_members': 1259,
                   'review_bindings': 91},
 'dependencies': [{'frozen_member_count': 980,
                   'path': 'results/adjacent_language_suffix_fullsize_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_suffix_fullsize_optional_archive_v1',
                   'sha256': '341d977e085247ab4775d155879f4363d7366008351d763488ee13f4f26f8bdd'},
                  {'frozen_member_count': 18,
                   'path': 'results/adjacent_language_suffix_bestfirst_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_suffix_bestfirst_optional_archive_v1',
                   'sha256': 'edd88f8863afba417477eb2a570eace31986f243ddc8f45bc555ab5c756417de'},
                  {'frozen_member_count': 57,
                   'path': 'results/adjacent_language_suffix_kernel_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_suffix_kernel_optional_archive_v1',
                   'sha256': '1e75d691dada9c5ed73b232440fe07a10e2b25ed0c0fc02995bbcdfdfecfc0ea'},
                  {'frozen_member_count': 65,
                   'path': 'results/adjacent_language_bestfirst_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_bestfirst_optional_archive_v1',
                   'sha256': '33a8c85b0ad9d9b5d5a8afdcebe6821662ce7e3f0e23fb98b12d140f7b0fe571'},
                  {'frozen_member_count': 32,
                   'path': 'results/adjacent_language_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_optional_archive_v1',
                   'sha256': '558171d16240d8791c79ea5fe78e8b844f3bc49125d8d856f1c1c49193441079'},
                  {'frozen_member_count': 16,
                   'path': 'results/adjacent_language_block_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_block_optional_archive_v1',
                   'sha256': 'ae04e698aca9662f933bb27a972e147386751b9b55f2472db1307df5e21ee7fa'}],
 'fixed_evidence': {'notes/ADJACENT_GUARDED_PAIRS.md': '6832b631b6e1117905ad4091a341f9b6ea154ae8657cfd757625d610bcb88e48',
                    'scratch/coupled_bitset_design.py': 'a1b2ae270c20b48a1cc604aa17f30c0aecc662215c7a0d66ff68f5da0d581e06',
                    'scratch/coupled_bitset_design_recipe.json': '187fae79f565957abc3bf1c5c0c5153c64f6b0f49daa85eba55dd94d0aeec004',
                    'scratch/coupled_bitset_design_result.json': '7317aa95efa61fa3663089d64e9271a7bfa8ee080f0811f296557fdc653d473e',
                    'scratch/coupled_guarded_gate.py': '1290cc70558f37ef82596e4e546af9d15137a62db6a7ed513201e808bf2e1d08',
                    'scratch/finnish_language_pair_boolean.py': '7905c266250363aa11ab5c5e706fcc77709e2167ef18889690a6e44d12b5f07f',
                    'scratch/finnish_language_pair_boolean_controls.json': 'c3109cedd697b32eb7cd664f7590b2fb24d0a0300b50265f9074036967ea9406',
                    'scratch/finnish_language_pair_boolean_controls.py': '99a3e6d03b791d2c4ebac154e0a6c016ce7c498fb4869c3cd4c31f30b6e53def',
                    'scratch/finnish_language_pair_boolean_controls_failure.json': '2bdc7aed47d97664e9072c78237193ce9569e4f2f2ce5e64f9240fbeacb9d192',
                    'scratch/finnish_language_pair_boolean_controls_started.json': '49caf7cf067d43f6b7ddb6eab7cf12396b5ae78f12d4a83273aa61c6184e8066',
                    'scratch/finnish_language_pair_boolean_fullsize_compile.py': 'c7541695c0641ec3186e0b56100d8e80d4268164a1a179a504b1542317afddf5',
                    'scratch/finnish_language_pair_boolean_fullsize_compile_admission.json': '6b5c91f8ba60e2c5516bd3a7266e6506b0ee2db6b6b8b6603c4cd57c48cd7fc3',
                    'scratch/finnish_language_pair_boolean_fullsize_compile_result.json': '24218a46cd344d85daf5ea3fab8758f4e158091700f9cb54027b4eb33d731715',
                    'scratch/finnish_language_pair_boolean_fullsize_compile_root_terminal.json': '07ccad6ce25d67132a22e78fd18e5748f1a661e63d14e132e84a03eae6bbfa02',
                    'scratch/finnish_language_pair_boolean_fullsize_compile_started.json': '54507eafab2cbb06b96f05096723a78ff5e09e61e2aa57927b7dd0a836ed49ef',
                    'scratch/finnish_language_pair_boolean_fullsize_format.py': '2aff9337f57286749e7896b6be1822c5cd65ccacb185619f4990fc90f20e7d7f',
                    'scratch/finnish_language_pair_boolean_fullsize_independent.json': '3020d8df6c2bdce8de8f3f0f5c6efe9a8d0430c47fb385d16591f43f11e834cf',
                    'scratch/finnish_language_pair_boolean_fullsize_independent.py': '9a7e798093eba5ed60c280cce9fc1eb718730eee067891d26f77a239861cb9ac',
                    'scratch/finnish_language_pair_boolean_fullsize_independent_frozen.json': '847fecd8d5f2d6cae1476dba2a3edcb8d673617d8bea68b8ef40bdf1df6ac526',
                    'scratch/finnish_language_pair_boolean_fullsize_preplan.json': '6ea3dc8cb5af036844e1d05f50bb78759fc8db90e549e942170ec7f5ebc35aeb',
                    'scratch/finnish_language_pair_boolean_fullsize_recipe.json': '6c6867ca4411270edd2e55353c454648f91fa3162659299558dd34a96330d472',
                    'scratch/finnish_language_pair_boolean_fullsize_root_review.json': '5820372ffd73a2c6339df65bd9faa6634241ab971461bbd2723d008ca46cdb2e',
                    'scratch/finnish_language_pair_boolean_fullsize_root_verification_terminal.json': 'c4d0c1e8fb8ee5399cd7d5f72ff676ca1478c480a65c82e6b755c0accd136315',
                    'scratch/finnish_language_pair_boolean_fullsize_verify_admission.json': 'cb570669bf41c7972197dd824961378b4d975aac9ae700f78a38bab31a68ca3f',
                    'scratch/finnish_language_pair_boolean_fullsize_verify_started.json': 'a255a1f165023f049f7ad6660f3315fe58868b304a4cbcabe2f1d07fbae76ce2',
                    'scratch/finnish_language_pair_boolean_head.py': '985937701d8ba5dcac1b813edf451da80edc2ce3d46219e49fbbd1daae8f25b0',
                    'scratch/finnish_language_pair_boolean_head_controls.json': 'eabbf1e5730f06ca62b19b678b58f2a6efd60d641df7bcd8580804dc25badc55',
                    'scratch/finnish_language_pair_boolean_head_controls.py': 'f31dc14d8d849ecb514fd8f1a54cb69c316a539b4f28401ef68ea4eb1f33c2ff',
                    'scratch/finnish_language_pair_boolean_head_controls_started.json': 'd8b3683cdff81ab1feb4e5829b82a3d88002e23764e77cf022100581f4a83cc4',
                    'scratch/finnish_language_pair_boolean_head_independent.json': 'b2e91f94dc54480e5eafe38996b099722b9b94fe988a6f5402afebecd53fcec7',
                    'scratch/finnish_language_pair_boolean_head_independent.py': 'e88556580211616a1e97b9a9b6d85968881e13feb8d8580e545d8b17f889a276',
                    'scratch/finnish_language_pair_boolean_head_independent_frozen.json': 'af450a29dd8111da90c6794b99886ee08eced980d582a5cd64650e24cf775e9e',
                    'scratch/finnish_language_pair_boolean_head_independent_started.json': '42d31d0a6e9dae89e7093114ca35a850e61d02601c225751041843e373567ae7',
                    'scratch/finnish_language_pair_boolean_head_preplan.json': '646e9a5e4a718ee9c0d7d1f6e3b30254686d337543b6ccf6d49cf6a643c391b4',
                    'scratch/finnish_language_pair_boolean_head_recipe.json': 'ae0d73e88fe9591f5207a6fbbb504ffdc33b78f1eb034b1622360ff27236e8b1',
                    'scratch/finnish_language_pair_boolean_head_root_review.json': 'ad3960189a277998a5f9ffcf28c804654ed918e9fb5b13dcdaa560b8703c42d3',
                    'scratch/finnish_language_pair_boolean_head_root_terminal.json': '9d3031735971b385ffe12bca164a9827832afd5e77d7c836a78203dbe39364b3',
                    'scratch/finnish_language_pair_boolean_head_root_verification_terminal.json': '0d0586bbfa67e9e9b769ecd329ce2810599f65562b2e5f9cf5f6cfa4835ccf14',
                    'scratch/finnish_language_pair_boolean_head_run_admission.json': '5703b9ee8fe7dd72a23ffc2b5e71bb1f23f1a8cdf49dc854a3bfee982ddd2e5c',
                    'scratch/finnish_language_pair_boolean_independent.py': '78cec745a6a619b3b8256947079960446db8be35f200a3e31411d4efd34a7c83',
                    'scratch/finnish_language_pair_boolean_independent_frozen.json': 'b84f02226212255988fa550ec631fe3ebb0f4705ae783ea56c3725aaf923d0d8',
                    'scratch/finnish_language_pair_boolean_preplan.json': 'f30986e4331cf058cd967704b551f6382232d92cf348db1d0611624473bf9e20',
                    'scratch/finnish_language_pair_boolean_recipe.json': '788f197056ecfd78938fae6664fd87455d3ca14e8f216a2fdcbc5850c8f43d6c',
                    'scratch/finnish_language_pair_boolean_root_review.json': 'e5d0cdad46c9412b62bbc6002176cd7667670a786a947834ce9048514fd72a4f',
                    'scratch/finnish_language_pair_boolean_root_terminal.json': '57e6e2d4559c519ace7dd3267c5b9ba6bfe0981fa12604f481ca1ab07e3cc300',
                    'scratch/finnish_language_pair_boolean_run_admission.json': 'ae33bf6442d2150e8bfa9f24c230c209bb2f93daf1915e781c38c50884b2b075',
                    'scratch/finnish_language_pair_boolean_v2_controls.json': '3d1769d7644ac8b89494990952156bff96a3ca6584d35ad2ff77b569dc65e5db',
                    'scratch/finnish_language_pair_boolean_v2_controls.py': '3f67323d192e13996405f566a7f358abdb1f7b07b057b82d9750d9936668c3fe',
                    'scratch/finnish_language_pair_boolean_v2_controls_started.json': '81a2d56acf950271fa759717d18d5ac84ca873427129064a3d4121ac6ae06115',
                    'scratch/finnish_language_pair_boolean_v2_independent.json': 'b093fbc3da09f244b314889e95175ee3116a06138fea03a8bc5f24f92404e93a',
                    'scratch/finnish_language_pair_boolean_v2_independent.py': 'c47fd900e47c69e114f20411e154b968b27287485d5707eb32e8ee1fdeae9cd3',
                    'scratch/finnish_language_pair_boolean_v2_independent_frozen.json': '11d551c20320bfe78cb535e55519d730f20876ba0f3657e7d1342d6b6b0174c8',
                    'scratch/finnish_language_pair_boolean_v2_independent_started.json': '4039ad8f2ca449a92d4cd1f8824146744c675c4ebf7a901f85052b5ec9067143',
                    'scratch/finnish_language_pair_boolean_v2_preplan.json': '1a522a8d3b1718bf376af3cd146b3a85121314202cf1646cf2016c2317ab24f4',
                    'scratch/finnish_language_pair_boolean_v2_recipe.json': 'd7ca5e71f3772a251132def0e4e617608028d98ab8a6392e650aa21e8c6e45c8',
                    'scratch/finnish_language_pair_boolean_v2_root_review.json': 'cd1dbeeffbec531f86c530cde37a8f35e326190167e90a08e0b8ac4bbba54d85',
                    'scratch/finnish_language_pair_boolean_v2_root_terminal.json': 'a1f5d5a477963ecfe99023d6c8cd4fe60b0ef8f0610e9dceefac266ee1828ec9',
                    'scratch/finnish_language_pair_boolean_v2_root_verification_terminal.json': '7b47a0f68b881c04d5ad45dd601a627c79993143563aee59c6574ae87d46510d',
                    'scratch/finnish_language_pair_boolean_v2_run_admission.json': 'f86159e1f8d89f5d2ef0cdaa3dd36ec1485be7acd63f0e47f7195be582dc91af',
                    'scratch/finnish_language_suffix_bestfirst.py': 'ad1e93981bb93bc5cfde1df8c1aa7218c9b1ddcea7b59904696ea835aa458f44',
                    'scratch/finnish_language_suffix_bestfirst_controls.py': '28a53c87376627b67033ba0d5c9db0582f09dc2ca3f365b27c0023e4b4bca906',
                    'scratch/finnish_language_suffix_fullsize_bestfirst.py': '5f2dd2d2339cc6a29d0d755fd7cc2f8ba0e5b3e28bbe4d6aa8fa1cefafa429cb',
                    'scratch/language_pair_boolean_archive_design.md': 'd14a9f2750ffefe13710a1589efdd943a7fbcdbfa3e6547d6daeededdd5a5fbb',
                    'scratch/language_pair_boolean_census_correction_independent.md': '50dba6512a1d5475a034b7f357896cd71c85cb36ebcfbfdf490a52501a400133',
                    'scratch/language_pair_boolean_fullsize_design.md': 'a3cb6b045043ea86706986940b79b1f22417190fd473f20171b235f595c73265',
                    'scratch/language_pair_boolean_fullsize_independent_source_preparation.json': '34eb9d81f59f408b4ddb34f013cb4529db10fe32206b9e136ca8d7957b6a8391',
                    'scratch/language_pair_boolean_fullsize_root_preparation_scope.json': '81cdbd223809b9b47eb0cd694cb3ee6914b8381ea528f57ba3cb7712f4d88b5c',
                    'scratch/language_pair_boolean_fullsize_source_peer_review.md': '510346d7108ae2056fa80268dd450c6e1e9997cd2cebf99374012a6ba8b7c80b',
                    'scratch/language_pair_boolean_head_independent_source_preparation.json': '819a4b6beb8af1396b7f217d379ff1f72f887541bb4b4b55a2de2d81fc9ab42b',
                    'scratch/language_pair_boolean_head_root_preparation_scope.json': '919ff3cf98308a635f8883b26625ee9f734ac39ee9edb82a4275ae3d65aadc91',
                    'scratch/language_pair_boolean_head_source_peer_review.md': 'b4a6905ca2cb39465e484ddd7791aedc279669bb327ccf86d5d90156c2d64455',
                    'scratch/language_pair_boolean_head_specialization_design.md': 'e9458e44599ab1519e23d85084e135b56c02ce7641f5ac787c2129471b7817de',
                    'scratch/language_pair_boolean_independent_source_preparation.json': '7a70ecbc61414a1823aa3a28300905214315d68a01ef544aef8f288021759f28',
                    'scratch/language_pair_boolean_root_preparation_scope.json': '45aa808af80d629bdcd643c49899fb8dab8241472ad5b060991fd47216b5ea8d',
                    'scratch/language_pair_boolean_source_design.md': '1a630db842fde30f77241cbd1c539e5ef15405196af64055dfa98bc8cce08aae',
                    'scratch/language_pair_boolean_source_peer_review.md': '929461fc8d37fa0a11dc45eae52fe5b477f372f7c826b59af895bf1a6682f828',
                    'scratch/language_pair_boolean_v2_independent_source_preparation.json': '104bbea15a87a90e4fdea1c41d59f8e7cd0bdd073f6c4ae6ba26cb6440b4b83b',
                    'scratch/language_pair_boolean_v2_root_preparation_scope.json': '57e175bc642f9633f5ec43132112d995a7353545ba09b93fe1388407a3aa852c',
                    'scratch/language_pair_boolean_v2_source_design.md': 'fe3750cafb1259264713dd0afb126cf8fda88c2d8b812efd54611836ddea634f',
                    'scratch/language_pair_boolean_v2_source_peer_review.md': '4bffe90c25a230810795538e45099c3a0cb6cbe3ca0a43fc60739e4f0e897842',
                    'scratch/language_suffix_next_design_independent.md': '2f7684e9084557d300ac6df699dc32dd897c8d194a306c19be9119c4772a4d98',
                    'scratch/language_suffix_next_design_options.md': '215e1ca1186cb495ec6b37bd5732ffb305c0df180685d138816189273bdd4d20',
                    'scratch/paired_domain_gate.py': '6dd18f07fecaa5078f59f012aaaa70f8b19fcfdb8095639448b5fcf1f5519987',
                    'scripts/adjacent_language_suffix_fullsize_archive.py': '253d61bffe963137a90b66e8246b5bcfc01b8538e0dcf87a4d70bcee691eb783'},
 'forbidden_member_paths': ['scratch/language_bound_current_stage.json',
                            'scratch/finnish_language_fixture_private.json',
                            'scratch/language_suffix_fullsize_table.bin',
                            'scratch/language_suffix_fullsize_table.gz',
                            'scratch/language_pair_boolean_fullsize_table.bin'],
 'local_member_paths': ['notes/ADJACENT_GUARDED_PAIRS.md',
                        'scratch/build_language_pair_boolean_archive.py',
                        'scratch/coupled_bitset_design.py',
                        'scratch/coupled_bitset_design_recipe.json',
                        'scratch/coupled_bitset_design_result.json',
                        'scratch/coupled_guarded_gate.py',
                        'scratch/draft_adjacent_language_pair_boolean_archive.py',
                        'scratch/finnish_language_pair_boolean.py',
                        'scratch/finnish_language_pair_boolean_controls.json',
                        'scratch/finnish_language_pair_boolean_controls.py',
                        'scratch/finnish_language_pair_boolean_controls_failure.json',
                        'scratch/finnish_language_pair_boolean_controls_started.json',
                        'scratch/finnish_language_pair_boolean_fullsize_compile.py',
                        'scratch/finnish_language_pair_boolean_fullsize_compile_admission.json',
                        'scratch/finnish_language_pair_boolean_fullsize_compile_result.json',
                        'scratch/finnish_language_pair_boolean_fullsize_compile_root_terminal.json',
                        'scratch/finnish_language_pair_boolean_fullsize_compile_started.json',
                        'scratch/finnish_language_pair_boolean_fullsize_format.py',
                        'scratch/finnish_language_pair_boolean_fullsize_independent.json',
                        'scratch/finnish_language_pair_boolean_fullsize_independent.py',
                        'scratch/finnish_language_pair_boolean_fullsize_independent_frozen.json',
                        'scratch/finnish_language_pair_boolean_fullsize_preplan.json',
                        'scratch/finnish_language_pair_boolean_fullsize_recipe.json',
                        'scratch/finnish_language_pair_boolean_fullsize_root_review.json',
                        'scratch/finnish_language_pair_boolean_fullsize_root_verification_terminal.json',
                        'scratch/finnish_language_pair_boolean_fullsize_verify_admission.json',
                        'scratch/finnish_language_pair_boolean_fullsize_verify_started.json',
                        'scratch/finnish_language_pair_boolean_head.py',
                        'scratch/finnish_language_pair_boolean_head_controls.json',
                        'scratch/finnish_language_pair_boolean_head_controls.py',
                        'scratch/finnish_language_pair_boolean_head_controls_started.json',
                        'scratch/finnish_language_pair_boolean_head_independent.json',
                        'scratch/finnish_language_pair_boolean_head_independent.py',
                        'scratch/finnish_language_pair_boolean_head_independent_frozen.json',
                        'scratch/finnish_language_pair_boolean_head_independent_started.json',
                        'scratch/finnish_language_pair_boolean_head_preplan.json',
                        'scratch/finnish_language_pair_boolean_head_recipe.json',
                        'scratch/finnish_language_pair_boolean_head_root_review.json',
                        'scratch/finnish_language_pair_boolean_head_root_terminal.json',
                        'scratch/finnish_language_pair_boolean_head_root_verification_terminal.json',
                        'scratch/finnish_language_pair_boolean_head_run_admission.json',
                        'scratch/finnish_language_pair_boolean_independent.py',
                        'scratch/finnish_language_pair_boolean_independent_frozen.json',
                        'scratch/finnish_language_pair_boolean_preplan.json',
                        'scratch/finnish_language_pair_boolean_recipe.json',
                        'scratch/finnish_language_pair_boolean_root_review.json',
                        'scratch/finnish_language_pair_boolean_root_terminal.json',
                        'scratch/finnish_language_pair_boolean_run_admission.json',
                        'scratch/finnish_language_pair_boolean_v2_controls.json',
                        'scratch/finnish_language_pair_boolean_v2_controls.py',
                        'scratch/finnish_language_pair_boolean_v2_controls_started.json',
                        'scratch/finnish_language_pair_boolean_v2_independent.json',
                        'scratch/finnish_language_pair_boolean_v2_independent.py',
                        'scratch/finnish_language_pair_boolean_v2_independent_frozen.json',
                        'scratch/finnish_language_pair_boolean_v2_independent_started.json',
                        'scratch/finnish_language_pair_boolean_v2_preplan.json',
                        'scratch/finnish_language_pair_boolean_v2_recipe.json',
                        'scratch/finnish_language_pair_boolean_v2_root_review.json',
                        'scratch/finnish_language_pair_boolean_v2_root_terminal.json',
                        'scratch/finnish_language_pair_boolean_v2_root_verification_terminal.json',
                        'scratch/finnish_language_pair_boolean_v2_run_admission.json',
                        'scratch/language_pair_boolean_archive_completed_note.md',
                        'scratch/language_pair_boolean_archive_construction_admission.json',
                        'scratch/language_pair_boolean_archive_construction_started.json',
                        'scratch/language_pair_boolean_archive_design.md',
                        'scratch/language_pair_boolean_archive_inventory.json',
                        'scratch/language_pair_boolean_archive_preplan.json',
                        'scratch/language_pair_boolean_archive_recipe.json',
                        'scratch/language_pair_boolean_archive_root_preparation_scope.json',
                        'scratch/language_pair_boolean_archive_root_review.json',
                        'scratch/language_pair_boolean_archive_source_peer_review.md',
                        'scratch/language_pair_boolean_census_correction_independent.md',
                        'scratch/language_pair_boolean_fullsize_design.md',
                        'scratch/language_pair_boolean_fullsize_independent_source_preparation.json',
                        'scratch/language_pair_boolean_fullsize_index.json',
                        'scratch/language_pair_boolean_fullsize_root_preparation_scope.json',
                        'scratch/language_pair_boolean_fullsize_source_peer_review.md',
                        'scratch/language_pair_boolean_head_independent_source_preparation.json',
                        'scratch/language_pair_boolean_head_root_preparation_scope.json',
                        'scratch/language_pair_boolean_head_source_peer_review.md',
                        'scratch/language_pair_boolean_head_specialization_design.md',
                        'scratch/language_pair_boolean_independent_source_preparation.json',
                        'scratch/language_pair_boolean_root_preparation_scope.json',
                        'scratch/language_pair_boolean_source_design.md',
                        'scratch/language_pair_boolean_source_peer_review.md',
                        'scratch/language_pair_boolean_v2_independent_source_preparation.json',
                        'scratch/language_pair_boolean_v2_root_preparation_scope.json',
                        'scratch/language_pair_boolean_v2_source_design.md',
                        'scratch/language_pair_boolean_v2_source_peer_review.md',
                        'scratch/paired_domain_gate.py',
                        'scripts/adjacent_language_suffix_fullsize_archive.py'],
 'metadata_member_paths': ['scratch/finnish_language_pair_boolean_controls_started.json',
                           'scratch/finnish_language_pair_boolean_fullsize_compile_admission.json',
                           'scratch/finnish_language_pair_boolean_fullsize_compile_root_terminal.json',
                           'scratch/finnish_language_pair_boolean_fullsize_compile_started.json',
                           'scratch/finnish_language_pair_boolean_fullsize_independent_frozen.json',
                           'scratch/finnish_language_pair_boolean_fullsize_preplan.json',
                           'scratch/finnish_language_pair_boolean_fullsize_recipe.json',
                           'scratch/finnish_language_pair_boolean_fullsize_root_review.json',
                           'scratch/finnish_language_pair_boolean_fullsize_root_verification_terminal.json',
                           'scratch/finnish_language_pair_boolean_fullsize_verify_admission.json',
                           'scratch/finnish_language_pair_boolean_fullsize_verify_started.json',
                           'scratch/finnish_language_pair_boolean_head_controls_started.json',
                           'scratch/finnish_language_pair_boolean_head_independent_frozen.json',
                           'scratch/finnish_language_pair_boolean_head_independent_started.json',
                           'scratch/finnish_language_pair_boolean_head_preplan.json',
                           'scratch/finnish_language_pair_boolean_head_recipe.json',
                           'scratch/finnish_language_pair_boolean_head_root_review.json',
                           'scratch/finnish_language_pair_boolean_head_root_terminal.json',
                           'scratch/finnish_language_pair_boolean_head_root_verification_terminal.json',
                           'scratch/finnish_language_pair_boolean_head_run_admission.json',
                           'scratch/finnish_language_pair_boolean_independent_frozen.json',
                           'scratch/finnish_language_pair_boolean_preplan.json',
                           'scratch/finnish_language_pair_boolean_recipe.json',
                           'scratch/finnish_language_pair_boolean_root_review.json',
                           'scratch/finnish_language_pair_boolean_root_terminal.json',
                           'scratch/finnish_language_pair_boolean_run_admission.json',
                           'scratch/finnish_language_pair_boolean_v2_controls_started.json',
                           'scratch/finnish_language_pair_boolean_v2_independent_frozen.json',
                           'scratch/finnish_language_pair_boolean_v2_independent_started.json',
                           'scratch/finnish_language_pair_boolean_v2_preplan.json',
                           'scratch/finnish_language_pair_boolean_v2_recipe.json',
                           'scratch/finnish_language_pair_boolean_v2_root_review.json',
                           'scratch/finnish_language_pair_boolean_v2_root_terminal.json',
                           'scratch/finnish_language_pair_boolean_v2_root_verification_terminal.json',
                           'scratch/finnish_language_pair_boolean_v2_run_admission.json',
                           'scratch/language_pair_boolean_archive_construction_admission.json',
                           'scratch/language_pair_boolean_archive_construction_started.json',
                           'scratch/language_pair_boolean_archive_inventory.json',
                           'scratch/language_pair_boolean_archive_preplan.json',
                           'scratch/language_pair_boolean_archive_recipe.json',
                           'scratch/language_pair_boolean_archive_root_preparation_scope.json',
                           'scratch/language_pair_boolean_archive_root_review.json',
                           'scratch/language_pair_boolean_fullsize_independent_source_preparation.json',
                           'scratch/language_pair_boolean_fullsize_root_preparation_scope.json',
                           'scratch/language_pair_boolean_head_independent_source_preparation.json',
                           'scratch/language_pair_boolean_head_root_preparation_scope.json',
                           'scratch/language_pair_boolean_independent_source_preparation.json',
                           'scratch/language_pair_boolean_root_preparation_scope.json',
                           'scratch/language_pair_boolean_v2_independent_source_preparation.json',
                           'scratch/language_pair_boolean_v2_root_preparation_scope.json'],
 'omitted_artifacts': {'scratch/language_suffix_fullsize_table.bin': {'clean_clone_available': False,
                                                                      'sha256': '28038df3d9f7f81024e6cc479c694e6c9ee5d81771a8216cee12c55f921d724f',
                                                                      'size_bytes': 960558448},
                       'scratch/language_suffix_fullsize_table.gz': {'clean_clone_available': False,
                                                                     'sha256': '77c74ce69f3e575b8bb5d8a8e468ff138eea85922bf723f101bd364c923fc52a',
                                                                     'size_bytes': 240149062,
                                                                     'upload_performed': False,
                                                                     'user_storage_preference_pending': True}},
 'opaque_member_paths': ['scratch/coupled_bitset_design_recipe.json',
                         'scratch/coupled_bitset_design_result.json',
                         'scratch/finnish_language_pair_boolean_controls.json',
                         'scratch/finnish_language_pair_boolean_controls_failure.json',
                         'scratch/finnish_language_pair_boolean_fullsize_compile_result.json',
                         'scratch/finnish_language_pair_boolean_fullsize_independent.json',
                         'scratch/finnish_language_pair_boolean_head_controls.json',
                         'scratch/finnish_language_pair_boolean_head_independent.json',
                         'scratch/finnish_language_pair_boolean_v2_controls.json',
                         'scratch/finnish_language_pair_boolean_v2_independent.json',
                         'scratch/language_pair_boolean_fullsize_index.json'],
 'outputs': {'admission': 'scratch/language_pair_boolean_archive_construction_admission.json',
             'binary': 'results/adjacent_language_pair_boolean_table.bin',
             'note': 'notes/ADJACENT_LANGUAGE_PAIR_BOOLEAN.md',
             'packet': 'results/adjacent_language_pair_boolean_attempt.json',
             'receipt': 'scratch/language_pair_boolean_archive_construction.json',
             'recipe': 'scratch/language_pair_boolean_archive_recipe.json',
             'review': 'scratch/language_pair_boolean_archive_root_review.json',
             'started': 'scratch/language_pair_boolean_archive_construction_started.json',
             'terminal': 'scratch/language_pair_boolean_archive_construction_root_terminal.json',
             'validator': 'scripts/adjacent_language_pair_boolean_archive.py'},
 'parent_source': 'scripts/adjacent_language_suffix_fullsize_archive.py',
 'parent_source_sha256': '253d61bffe963137a90b66e8246b5bcfc01b8538e0dcf87a4d70bcee691eb783',
 'policy': {'byte_archival_only': True,
            'current_public_model_count_raw_private_ninth_read_or_hash': False,
            'new_G_read_copy_only_after_own_BUILD_STARTED': True,
            'numerical_JSON_body_parse_by_builder': False,
            'numerical_replay_or_owner_import': False,
            'old_F_payload_or_gzip_read_or_hash': False,
            'physical_search_gate_or_Eye_solution': False,
            'rawG_embedded_in_packet': False},
 'protected_new_G_artifacts': {'index': {'path': 'scratch/language_pair_boolean_fullsize_index.json',
                                         'sha256': '27261b47ddd55fc8d0927a7ea18b77f83e6941359c4bda57596f3a64ce21e951',
                                         'size_bytes': 22101},
                               'table': {'path': 'scratch/language_pair_boolean_fullsize_table.bin',
                                         'sha256': 'befe9da61777d8cea89c960d36a1eb5e564293b0253e7c448e6f436d096b59b1',
                                         'size_bytes': 21328704}},
 'saved_stage_summary': {'all_nine_Eye_messages_solved': False,
                         'current_recovery_gates': 'UNPASSED',
                         'fullsize_G': {'all_grid_cells': 170061854,
                                        'compared_rows': 2048938,
                                        'distinct_position_cells': 168012916,
                                        'nonterminal_slices': 24470,
                                        'row_pullbacks': 2048274,
                                        'slices': 24686,
                                        'status': 'compiled + independent all-row PASS',
                                        'terminal_slices': 216},
                         'head': {'assigned_A_unary_queries': 1908,
                                  'legal_prefixes': 1362,
                                  'literal_keys': 216,
                                  'measured_speed_or_pruning_claim': False,
                                  'nonempty_domain_queries': 1362,
                                  'row_extractions': 547,
                                  'status': 'independent PASS',
                                  'valid_prefixes': 1218},
                         'new_physical_search_executed': False,
                         'v1': 'FAILED consumed; no independent verification',
                         'v2': {'cells': 2483,
                                'distinct_cells': 1936,
                                'literal_keys': 216,
                                'literal_words': 1049116,
                                'status': 'separate repair + independent PASS',
                                'valid_keys': 120,
                                'valid_prefixes': 1218}},
 'scope': 'scratch/language_pair_boolean_archive_root_preparation_scope.json',
 'scope_sha256': '4355a17a55db863f2b6ee761bbcdad78cb08cfa525f5bf07f5333f1b8c155a10',
 'source_cohort': ['scratch/draft_adjacent_language_pair_boolean_archive.py',
                   'scratch/build_language_pair_boolean_archive.py',
                   'scratch/language_pair_boolean_archive_preplan.json',
                   'scratch/language_pair_boolean_archive_inventory.json',
                   'scratch/language_pair_boolean_archive_completed_note.md',
                   'scratch/language_pair_boolean_archive_root_preparation_scope.json',
                   'scratch/language_pair_boolean_archive_source_peer_review.md']}



def require(condition,message):
    if not condition: raise AssertionError(message)


def sha(blob): return hashlib.sha256(blob).hexdigest()


def canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')


def exact(left,right): return canonical(left)==canonical(right)


def strict_json(blob):
    def pairs(rows):
        value={}
        for key,item in rows:
            require(key not in value,'Duplicate JSON key.'); value[key]=item
        return value
    def invalid(token): raise AssertionError('Nonfinite JSON: '+token)
    return json.loads(blob.decode('utf-8'),object_pairs_hook=pairs,parse_constant=invalid)


def hex_sha(value):
    return type(value) is str and len(value)==64 and all(c in '0123456789abcdef' for c in value)


def canonical_name(name):
    require(type(name) is str and name,'Exact member/path name.')
    pure=PurePosixPath(name)
    require(not pure.is_absolute() and pure.as_posix()==name and '..' not in pure.parts and
            ':' not in name and '\\' not in name,'Canonical workspace path.')
    require(pure.parts[0] in ('scratch','scripts','notes','results'),'Closed evidence roots.')
    return name


def workspace_path(name):
    canonical_name(name); target=(ROOT/name).resolve()
    require(target.is_relative_to(ROOT),'Workspace extent.')
    return target


def member_bytes(name,record):
    canonical_name(name)
    require(type(record) is dict and hex_sha(record['sha256']) and
            type(record['byte_length']) is int and record['byte_length']>=0,'Exact byte descriptor.')
    fields=set(record)-{'sha256','byte_length'}
    require(fields in ({'utf8_exact_contents'},{'base64_exact_contents'}),'One exact byte representation.')
    field=next(iter(fields)); require(type(record[field]) is str,'Exact payload text.')
    if field=='utf8_exact_contents':
        blob=record[field].encode('utf-8')
        require(name.endswith(('.py','.md','.json','.c')),'UTF8 source/text evidence only.')
        if name.endswith('.py'): ast.parse(blob,filename=name)
    else:
        blob=base64.b64decode(record[field],validate=True)
        require(base64.b64encode(blob).decode('ascii')==record[field],'Canonical base64.')
    require(len(blob)==record['byte_length'] and sha(blob)==record['sha256'],'Exact member bytes: '+name)
    return blob


def literal_constants(blob, names):
    selected={}
    for node in ast.parse(blob).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in names:
            require(node.targets[0].id not in selected,'No duplicate selected source constant.')
            selected[node.targets[0].id]=ast.literal_eval(node.value)
    require(set(selected)==set(names),'Exact requested literal AST contract.')
    return selected


def read_packet(name,pin,io):
    require(hex_sha(pin),'Pinned packet SHA before read.')
    with workspace_path(name).open('rb') as stream: blob=stream.read(104857601)
    require(len(blob)<=104857600 and sha(blob)==pin,'Exact bounded archive bytes: '+name)
    io['archive_JSON_reads']+=1; io['archive_JSON_bytes']+=len(blob)
    return strict_json(blob)  # Outer packet only; member JSON stays text.


def parent_members(priors):
    require(len(priors)==6,'Optional42 and five exact ancestors.')
    resolved={}; blobs={}
    for packet,descriptor in zip(priors,CONTRACT['dependencies']):
        require(packet['schema']==descriptor['schema'] and
                type(packet['frozen_member_count']) is int and
                packet['frozen_member_count']==descriptor['frozen_member_count']==len(packet['frozen_members']),
                'Parent packet schema/local count.')
        require(not set(resolved)&set(packet['frozen_members']),'Disjoint parent local members.')
        for name,record in packet['frozen_members'].items():
            blobs[name]=member_bytes(name,record); resolved[name]=record
    require(len(resolved)==1168 and exact(priors[0]['dependencies'],CONTRACT['dependencies'][1:]),
            'Exact optional42 ancestor links and resolved1168.')
    return resolved,blobs


def known_hashes(members):
    pins={name:record['sha256'] for name,record in members.items()}
    pins.update({d['path']:d['sha256'] for d in CONTRACT['dependencies']})
    pins.update({name:d['sha256'] for name,d in CONTRACT['omitted_artifacts'].items()})
    for item in CONTRACT['protected_new_G_artifacts'].values(): pins[item['path']]=item['sha256']
    return pins


def check_bindings(value,pins):
    require(type(value) is dict,'Exact hash map.')
    for name,pin in value.items():
        canonical_name(name); require(hex_sha(pin) and pins.get(name)==pin,'Resolved exact hash link: '+name)


def checked_links(value,pins):
    if type(value) is dict:
        for key,item in value.items():
            if key in ('bindings','source_bindings','fixed_source_and_opaque_proof_evidence',
                       'fixed_evidence','fixed_inherited_evidence','parent_resolved_hashes','fixed_parent_overlap') and type(item) is dict:
                check_bindings(item,pins)
            # Frozen preplans also use these words for descriptive strings or
            # integer census fields. Exact stage hash maps are checked below.
            elif type(item) in (dict,list): checked_links(item,pins)
    elif type(value) is list:
        for item in value:
            if type(item) in (dict,list): checked_links(item,pins)


def stage_claims(metadata):
    v1=metadata['scratch/finnish_language_pair_boolean_root_terminal.json']
    require(v1['schema']=='pair-boolean-tiny-root-terminal-v1' and v1['status']=='FAILED' and
            v1['exit_code']==1 and v1['all_nine_Eye_messages_solved'] is False,'Original failure stays FAILED.')
    v2=metadata['scratch/finnish_language_pair_boolean_v2_root_verification_terminal.json']
    require(v2['schema']=='pair-boolean-tiny-root-verification-terminal-v2' and
            v2['status'].startswith('PASS') and v2['terminal_exit_code']==0 and
            v2['all_nine_Eye_messages_solved'] is False and
            v2['original_v1_failed_unverified_and_preserved'] is True,'Separate v2 proof PASS.')
    expected={'all_cells':2483,'distinct_cells':1936,'literal_keys':216,'literal_suffix_words':1049116,
              'valid_keys':120,'prefixes':1218}
    require(exact({key:v2['proof_counts'][key] for key in expected},expected),'Saved corrected v2 proof census.')
    head=metadata['scratch/finnish_language_pair_boolean_head_root_verification_terminal.json']
    require(head['schema']=='pair-boolean-head-root-verification-terminal-v1' and head['status'].startswith('COMPLETED') and
            head['exit_code']==0 and head['all_nine_Eye_messages_solved'] is False,'Completed head proof, no Eye recovery.')
    expected={'literal_keys':216,'legal_prefixes':1362,'valid_prefixes':1218,'row_extractions':547,
              'assigned_A_unary_queries':1908,'nonempty_domain_queries':1362}
    require(exact({key:head['independent_proof_counts'][key] for key in expected},expected),
            'Saved head all-nonempty query scope, no observed pruning claim.')
    full=metadata['scratch/finnish_language_pair_boolean_fullsize_root_verification_terminal.json']
    require(full['schema']=='pair-boolean-fullsize-root-verification-terminal-v1' and full['status'].startswith('COMPLETED') and
            full['exit_code']==0 and full['all_nine_Eye_messages_solved'] is False and
            exact(full['outputs'],CONTRACT['protected_new_G_artifacts']), 'Completed fullsize byte commitments and all-row proof.')
    expected={'slices':24686,'terminal_slices':216,'nonterminal_slices':24470,'independent_row_pullbacks':2048274,
              'compared_N_bit_rows':2048938,'all_grid_cells':170061854,'distinct_position_cells':168012916}
    require(exact({key:full['independent_proof_counts'][key] for key in expected},expected),'Saved full all-row census only.')


def binary_integrity(descriptor,io):
    expected=CONTRACT['protected_new_G_artifacts']['table']
    require(exact(descriptor,{'source_path':expected['path'],'tracked_path':CONTRACT['outputs']['binary'],
             'size_bytes':expected['size_bytes'],'sha256':expected['sha256'],'payload_reembedded':False,
             'clean_clone_available':True}), 'Distinct original/tracked raw G descriptor.')
    target=workspace_path(descriptor['tracked_path']); before=target.stat(); total=0; hasher=hashlib.sha256()
    with target.open('rb') as stream:
        held=stream.fileno()
        import os
        identity=lambda st:(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
        require(identity(os.fstat(held))==identity(before) and before.st_size==expected['size_bytes'],'Held tracked binary identity/size.')
        while total<expected['size_bytes']:
            chunk=stream.read(min(4194304,expected['size_bytes']-total)); require(chunk,'Complete raw binary hash.')
            total+=len(chunk); hasher.update(chunk)
        require(stream.read(1)==b'' and identity(os.fstat(held))==identity(before) and
                identity(target.stat())==identity(before),'Exact EOF and unchanged held/path identity.')
    require(total==expected['size_bytes'] and hasher.hexdigest()==expected['sha256'],'Raw G byte integrity only.')
    io['raw_binary_integrity_reads']+=1; io['raw_binary_integrity_bytes']+=total


def validate(packet,priors,io):
    config=CONTRACT['configuration']
    require(packet['schema']==SCHEMA and exact(packet['configuration'],config) and
            exact(packet['dependencies'],CONTRACT['dependencies']) and exact(packet['policy'],CONTRACT['policy']) and
            exact(packet['saved_stage_summary'],CONTRACT['saved_stage_summary']) and
            exact(packet['omitted_artifacts'],CONTRACT['omitted_artifacts']), 'Closed archive configuration/claims.')
    parents,parent_blobs=parent_members(priors)
    local=packet['frozen_members']
    require(type(packet['frozen_member_count']) is int and packet['frozen_member_count']==91 and
            list(local)==CONTRACT['local_member_paths'] and len(local)==91 and not set(local)&set(parents),
            'Exact disjoint local91 set/order.')
    blobs={name:member_bytes(name,item) for name,item in local.items()}
    require(all('utf8_exact_contents' in item for item in local.values()),'All local packet members exact UTF8; raw G separate.')
    all_members={**parents,**local}; pins=known_hashes(all_members)
    require(len(all_members)==1259,'Packet resolved1259; external binary not counted as embedded member.')
    for name,pin in CONTRACT['fixed_evidence'].items(): require(pins.get(name)==pin,'Fixed84 closure: '+name)
    parent_source=blobs[CONTRACT['parent_source']]
    require(sha(parent_source)==CONTRACT['parent_source_sha256'],'Installed optional42 source archived exactly.')
    declared=literal_constants(parent_source,('LOCAL_SHA','INHERITED_SHA','DEPENDENCIES'))
    parent_pins={**declared['INHERITED_SHA'],**declared['LOCAL_SHA']}
    require(not set(declared['LOCAL_SHA'])&set(declared['INHERITED_SHA']) and len(parent_pins)==1168 and
            exact(parent_pins,{name:item['sha256'] for name,item in parents.items()}) and
            exact(declared['DEPENDENCIES'],CONTRACT['dependencies'][1:]), 'Resolved exact parent literal identities, no replay.')
    metadata={name:strict_json(blobs[name]) for name in CONTRACT['metadata_member_paths']}
    require(not set(metadata)&set(CONTRACT['opaque_member_paths']) and
            sorted(set(metadata)|set(CONTRACT['opaque_member_paths']))==sorted(name for name in local if name.endswith('.json')),
            'Explicit complete JSON metadata/opaque partition.')
    for value in metadata.values(): checked_links(value,pins)
    scope=metadata[CONTRACT['scope']]
    require(sha(blobs[CONTRACT['scope']])==CONTRACT['scope_sha256'] and
            exact(scope['fixed_source_and_opaque_proof_evidence'],CONTRACT['fixed_evidence']) and
            exact(scope['source_cohort'],CONTRACT['source_cohort']) and
            exact(scope['protected_new_G_artifacts_commitment_only'],CONTRACT['protected_new_G_artifacts']), 'Root preparation exact metadata.')
    review=metadata[CONTRACT['outputs']['review']]; recipe=metadata[CONTRACT['outputs']['recipe']]
    admission=metadata[CONTRACT['outputs']['admission']]; started=metadata[CONTRACT['outputs']['started']]
    base={**CONTRACT['fixed_evidence'],**{name:pins[name] for name in CONTRACT['source_cohort']}}
    require(len(base)==91 and review['schema']=='pair-boolean-archive-root-review-v1' and review['status'].startswith('PASS') and
            review['metadata_freeze_admitted'] is True and review['scope_sha256']==CONTRACT['scope_sha256'] and
            exact(review['bindings'],base),'Root source91 PASS.')
    bindings={**base,CONTRACT['outputs']['review']:pins[CONTRACT['outputs']['review']]}
    require(len(bindings)==92 and exact(recipe['bindings'],bindings) and exact(packet['bindings'],bindings), 'Recipe92 exact source links.')
    require(recipe['schema']=='pair-boolean-archive-recipe-v1' and recipe['status'].startswith('FROZEN') and
            recipe['scope_sha256']==CONTRACT['scope_sha256'] and exact(recipe['configuration'],config) and
            exact(recipe['policy'],CONTRACT['policy']) and
            exact(recipe['plan'],metadata['scratch/language_pair_boolean_archive_preplan.json']) and
            exact(recipe['protected_new_G_artifacts'],CONTRACT['protected_new_G_artifacts']) and
            exact(recipe['parent_descriptors'],CONTRACT['dependencies']) and
            recipe['protected_G_index_table_or_parent_packet_read'] is False and
            recipe['numerical_body_decode_or_owner_import'] is False, 'Metadata-only recipe.')
    require(admission['schema']=='pair-boolean-archive-construction-admission-v1' and admission['status'].startswith('ADMITTED') and
            admission['allow_once_archive_build'] is True and admission['recipe_sha256']==pins[CONTRACT['outputs']['recipe']] and
            admission['root_review_sha256']==pins[CONTRACT['outputs']['review']] and exact(admission['bindings'],bindings),
            'Separate construction admission.')
    require(started['schema']=='pair-boolean-archive-construction-started-v1' and started['status']=='STARTED' and
            started['recipe_sha256']==pins[CONTRACT['outputs']['recipe']] and
            started['admission_sha256']==pins[CONTRACT['outputs']['admission']] and exact(started['bindings'],bindings) and
            started['before_parent_payload_index_or_G_copy_reads'] is True, 'Exclusive marker provenance.')
    for record in (review,admission,started):
        require(exact(record['configuration'],config) and exact(record['policy'],CONTRACT['policy']), 'Exact stage config/policy.')
    require(exact(packet['construction'],{'recipe_sha256':pins[CONTRACT['outputs']['recipe']],
            'admission_sha256':pins[CONTRACT['outputs']['admission']], 'started_sha256':pins[CONTRACT['outputs']['started']]}),
            'Packet sole construction links.')
    inventory=metadata['scratch/language_pair_boolean_archive_inventory.json']
    require(exact(inventory['parent_resolved_hashes'],parent_pins) and
            exact(inventory['local_member_paths'],CONTRACT['local_member_paths']) and
            exact(inventory['configuration'],config), 'Closed metadata-only inventory.')
    plan=metadata['scratch/language_pair_boolean_archive_preplan.json']
    require(exact(plan['configuration'],config) and exact(plan['policy'],CONTRACT['policy']) and
            exact(plan['source_cohort'],CONTRACT['source_cohort']) and
            exact(plan['protected_new_G_artifacts'],CONTRACT['protected_new_G_artifacts']), 'Preplan fixed byte contract.')
    index=CONTRACT['protected_new_G_artifacts']['index']
    require(local[index['path']]['sha256']==index['sha256'] and local[index['path']]['byte_length']==index['size_bytes'],
            'Index byte integrity only; body remains opaque.')
    stage_claims(metadata)
    binary_integrity(packet['direct_binary'],io)
    require(io['archive_JSON_reads']==7 and io['raw_binary_integrity_reads']==1 and
            io['raw_binary_integrity_bytes']==21328704,'Seven packet reads and one binary integrity read.')
    return {'status':'PASS optional43 exact bytes/source/config/provenance; numerical bodies opaque',
            'configuration':config,'saved_stage_summary':CONTRACT['saved_stage_summary'],'io_counts':io,
            'all_nine_Eye_messages_solved':False,'recovery_gates':'UNPASSED','numerical_or_owner_replay':False}


def main():
    require(not sys.flags.optimize,'Optimized Python forbidden before integrity I/O.')
    require(hex_sha(ARCHIVE_SHA),'Own pin is pending; fail before ANY payload read.')
    io={'archive_JSON_reads':0,'archive_JSON_bytes':0,'raw_binary_integrity_reads':0,'raw_binary_integrity_bytes':0}
    packet=read_packet(ARCHIVE_PATH,ARCHIVE_SHA,io)
    priors=[read_packet(item['path'],item['sha256'],io) for item in CONTRACT['dependencies']]
    print(json.dumps(validate(packet,priors,io),sort_keys=True))


if __name__=='__main__': main()
