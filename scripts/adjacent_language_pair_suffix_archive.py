"""Optional44 SOURCE DRAFT: exact archived bytes, source and provenance only.

Own pin None fails before reads; exactly eight outer archive JSON reads and one
existing tracked G streaming hash. Numerical proof bodies stay opaque. No owner
import, protected scratch output, native load, table query or search replay.
"""
import ast
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE_PATH='results/adjacent_language_pair_suffix_attempt.json'
ARCHIVE_SHA='f01a34b044f4ce8807626e90326fbf1217f5addec5de609f7788f3fed65fb32b'
SCHEMA='adjacent_language_pair_suffix_optional_archive_v1'
CONTRACT={'completed_closure': 'scratch/language_pair_suffix_completed_closure.json',
 'configuration': {'archive_JSON_reads': 8,
                   'existing_tracked_binary_artifacts': 1,
                   'fixed_evidence': 222,
                   'fixed_parent_overlap': 195,
                   'local_UTF8_members': 38,
                   'local_embedded_binary_members': 0,
                   'new_binary_outputs': 0,
                   'numerical_bodies': 'opaque',
                   'owner_import_or_execution': False,
                   'parent_resolved_members': 1259,
                   'raw_binary_integrity_reads': 1,
                   'recipe_bindings': 230,
                   'resolved_packet_members': 1297,
                   'review_bindings': 229},
 'dependencies': [{'frozen_member_count': 91,
                   'path': 'results/adjacent_language_pair_boolean_attempt.json',
                   'payload_reembedded': False,
                   'schema': 'adjacent_language_pair_boolean_optional_archive_v1',
                   'sha256': '01352020a4e614f1276110691a3295b280a2677f0615bc9b98a65f2914ca50d8'},
                  {'frozen_member_count': 980,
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
 'existing_tracked_G_binary': {'clean_clone_available': True,
                               'payload_reembedded': False,
                               'sha256': 'befe9da61777d8cea89c960d36a1eb5e564293b0253e7c448e6f436d096b59b1',
                               'size_bytes': 21328704,
                               'source_path': 'scratch/language_pair_boolean_fullsize_table.bin',
                               'tracked_path': 'results/adjacent_language_pair_boolean_table.bin'},
 'fixed_evidence': {'notes/ADJACENT_GUARDED_PAIRS.md': '6832b631b6e1117905ad4091a341f9b6ea154ae8657cfd757625d610bcb88e48',
                    'scratch/coupled_bitset_design.py': 'a1b2ae270c20b48a1cc604aa17f30c0aecc662215c7a0d66ff68f5da0d581e06',
                    'scratch/coupled_bitset_design_recipe.json': '187fae79f565957abc3bf1c5c0c5153c64f6b0f49daa85eba55dd94d0aeec004',
                    'scratch/coupled_bitset_design_result.json': '7317aa95efa61fa3663089d64e9271a7bfa8ee080f0811f296557fdc653d473e',
                    'scratch/coupled_guarded_gate.py': '1290cc70558f37ef82596e4e546af9d15137a62db6a7ed513201e808bf2e1d08',
                    'scratch/finnish_language_bestfirst.py': '671b363e5c32e818267bc39779a058d979a22352c043470b2a2e893a3f1927e5',
                    'scratch/finnish_language_bestfirst_controls.json': '9e5d1e69a435f2d1eee0709f0cbe4035490990a68f75a12089d19b9dd013455e',
                    'scratch/finnish_language_bestfirst_independent.json': '8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa',
                    'scratch/finnish_language_bestfirst_recipe_draft.json': 'a00ac933427dbb78a935950162f9a4c0c61a460bab3b30c1f72bf33825da6c3a',
                    'scratch/finnish_language_bestfirst_trial.py': '1847cfa0bf193672956265468fea60e9ccaec34244624392dfcaf76dd1fcd574',
                    'scratch/finnish_language_bestfirst_trial_postcheck.json': 'a10ba87c39d96eac05dff47ca1d88d4b8508c2444f7a1e72b93fdf5aad586ab0',
                    'scratch/finnish_language_bestfirst_trial_postcheck.py': 'd7bb7c49cd649021716365e24aea6c422bf68d5a2fff01743fa1a754ba845608',
                    'scratch/finnish_language_bestfirst_trial_preplan.json': '5264804b637048a7852d727afd6547b3f6177ec8ef4004535cc9c1612d177a86',
                    'scratch/finnish_language_bestfirst_trial_result.json': '7485f82125b275f31148de8c2c16d20860cf7bd39b3528c6951544dfb58fb239',
                    'scratch/finnish_language_bound.py': '1dcaae420778a66459567f624b670eed47d317367e89b283bb56723f69ae4f33',
                    'scratch/finnish_language_bound_independent.json': 'ffacaa7182641f7fa64b102aacc5bb427ada26f1b3663cbc5ea61cb5a7ccc4b6',
                    'scratch/finnish_language_bound_model_independent.json': 'e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3',
                    'scratch/finnish_language_bound_recipe.json': '8a1704c81ea95cd1f19f5618cd2931c91f0263b7ff1d73dfb8c1e3a7b9884966',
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
                    'scratch/finnish_language_pair_suffix_bestfirst.py': '3450f1e7b9736afbd83917873efeedc865316a1b9bdaedce05d0898aae4b4656',
                    'scratch/finnish_language_pair_suffix_reader.py': '48ca8d6fe41975b1290029baf1c0bf4228e770a83ba54df3000672901bf5c097',
                    'scratch/finnish_language_pair_suffix_sealed_io.py': '2c582b3859b3918552178749f83c76de0a75ef6085fef17a31cc7d618de751ec',
                    'scratch/finnish_language_pair_suffix_trial.py': '916f13c88d736e7693fb8121ea080b809176e02b386b2af2429f7dceb2903548',
                    'scratch/finnish_language_pair_suffix_trial_postcheck.json': '7ef823014cbc40bc3b6ffe9fa178509d95528687615803a0fa8bb760439d3cf7',
                    'scratch/finnish_language_pair_suffix_trial_postcheck.py': 'c86d8b0f27e4a736c38d01df06030ed1bee307bc8e0bc100d3fdcb3ac434c39b',
                    'scratch/finnish_language_pair_suffix_trial_postcheck_frozen.json': 'b2f1230f48296a7ead95a746fc505bce9c81c2e203bcdc3e85d3154f01fc60e9',
                    'scratch/finnish_language_pair_suffix_trial_postcheck_root_terminal.json': 'ae91d61ca738f8268c36964294d7528b7beb91f5a0dfd8654cda822f0606b595',
                    'scratch/finnish_language_pair_suffix_trial_postcheck_started.json': '4349c498e9f0290d53f14395ebab2b05e643c58e1c4af38ca2de68c1a6c9ae4e',
                    'scratch/finnish_language_pair_suffix_trial_preplan.json': '4f653c6f12ad193276580869c128657e9907ecfdea2188f39eb5eed77528e2ff',
                    'scratch/finnish_language_pair_suffix_trial_recipe.json': '227509252663a911c1d7dc6eaa754bbe070dd997f1d662b94aaf713bb0655040',
                    'scratch/finnish_language_pair_suffix_trial_result.json': 'b37710e2e5b23a14d7b19196cd61c79a48986f86550efd1788d6a378e77518d7',
                    'scratch/finnish_language_pair_suffix_trial_root_admission.json': 'b7b64e7f7e4c6bc0952f7062883dbce44879e790295ad76657e2be976d49df64',
                    'scratch/finnish_language_pair_suffix_trial_root_review.json': 'a1f1c39af341c5436d457b6375217e719737145ea0c066b378eef2517e451693',
                    'scratch/finnish_language_pair_suffix_trial_root_terminal.json': 'a8ca726511e3ae4581cc94131062bab81a50e17f25af37e30353e1a7b625cb87',
                    'scratch/finnish_language_pair_suffix_trial_started.json': 'a7666943715026d71c959308da5fbad7d89db630e0b87ba906155009ac4af4ed',
                    'scratch/finnish_language_suffix_bestfirst.py': 'ad1e93981bb93bc5cfde1df8c1aa7218c9b1ddcea7b59904696ea835aa458f44',
                    'scratch/finnish_language_suffix_bestfirst_controls.json': '445583bd7ff82a1d3668d960613e962331e16fd07976e84f85417c5667b5ff11',
                    'scratch/finnish_language_suffix_bestfirst_controls.py': '28a53c87376627b67033ba0d5c9db0582f09dc2ca3f365b27c0023e4b4bca906',
                    'scratch/finnish_language_suffix_bestfirst_controls_started.json': 'aeaf5965b14ac6180a206c5d8b9461fdd43aa27de1d46d6d4c9b5ac20b9092c3',
                    'scratch/finnish_language_suffix_bestfirst_draft.md': '21a85deb7e3d8918048d803efb8dbe558caeb5e473030ae72494f6ca24cab8c9',
                    'scratch/finnish_language_suffix_bestfirst_independent.json': 'fbef3b38ef6846e59dae8379832ae75ab30c949d0d07c9c0501513c363e064d0',
                    'scratch/finnish_language_suffix_bestfirst_independent.py': 'a5edec6627632c17c92914f255da41e8bfa365ec57ba732f4a19686ed5062cd4',
                    'scratch/finnish_language_suffix_bestfirst_independent_frozen.json': '5efa03125c8c31cf5a9b9338b9cff84238f7a7902a68f6ee4cd96057e18d3d65',
                    'scratch/finnish_language_suffix_bestfirst_recipe.json': '5c3ef7b7f86073bc8cfdc755909c7c1bb4260d685a92a6dacfbcbd095e93c0e7',
                    'scratch/finnish_language_suffix_bestfirst_recipe_draft.json': 'f2a3ee6e88a764da0eb2eb0dd02e44fa946ca489d3f74a70289d53093b7aec9e',
                    'scratch/finnish_language_suffix_bestfirst_root_review.json': 'b1e75d8f4e5a402aa955c55d055b7c4474f06e55202a2fa3439198f078a60fb7',
                    'scratch/finnish_language_suffix_bestfirst_root_terminal.json': 'cb6f248fa0cb84a1a462028a1c31853330d66b804fba75eeb52f8c8ac8be6da3',
                    'scratch/finnish_language_suffix_bestfirst_run_admission.json': '386fa8c7d2549d80575f5de007fa764d605e0fdd537c870e14c6f2f2c732cb48',
                    'scratch/finnish_language_suffix_fullsize_bestfirst.py': '5f2dd2d2339cc6a29d0d755fd7cc2f8ba0e5b3e28bbe4d6aa8fa1cefafa429cb',
                    'scratch/finnish_language_suffix_fullsize_checker_native.py': '270a10927d7daf82d9ee38a3131c9b809049827397d9981e9b396aaab85319cf',
                    'scratch/finnish_language_suffix_fullsize_compile.py': '01b626e1cd27e180f280a0af5ad7256663526b81072270120355c510cc4fdf12',
                    'scratch/finnish_language_suffix_fullsize_compile_preplan.json': '7c8fa249ebfb444248e23633fc6a6816c466f43aff84fff1750ae1bfb3f79b3e',
                    'scratch/finnish_language_suffix_fullsize_compile_root_review.json': 'b927d19bb143e6cfb3ddb6b965f6fcc406c2c959f415e7eb4a91ad51f7995041',
                    'scratch/finnish_language_suffix_fullsize_format.py': '86fec2c9fb8e4b0364408af71ff9fa19340f9889588c5a08baa67a9832d1307e',
                    'scratch/finnish_language_suffix_fullsize_independent.py': 'f8fec63521cbd176ff587688539c96e374722f78bc16b2174cd0ac4c507e5a84',
                    'scratch/finnish_language_suffix_fullsize_native.py': '963803a1c63b46f4061bf7e7bef5e82623e6ec2981f71f35b14ddf89eece499a',
                    'scratch/finnish_language_suffix_fullsize_reader.py': 'cf34fe9796b8ea59f99981865b11de3ed38f640def2c7aeb3b1df0b7130df3f9',
                    'scratch/finnish_language_suffix_fullsize_sealed_io.py': '3915e288708f7ed3651caf1f2a502b8ceccab9e75770c6db5dd32b15f2dbb100',
                    'scratch/finnish_language_suffix_fullsize_trial.py': 'd6e8c6c6362ea3150f560e93a5d8d70fd6bf4661baff95db0a6386f96fed834d',
                    'scratch/finnish_language_suffix_fullsize_trial_postcheck.json': '6e46b137da452095ac6e54b77d9abc037a6a173ae3397bf4f53c20a06f44396a',
                    'scratch/finnish_language_suffix_fullsize_trial_postcheck.py': '42bfe361859fa88f6f5974fddf1c84fa6e3387ea359b57bb9c30fc4100c9b6d2',
                    'scratch/finnish_language_suffix_fullsize_trial_postcheck_frozen.json': '378783fafb29e20a83a07ff22882989a5c0c6b143f2e53630e41dbb1b17fc9cc',
                    'scratch/finnish_language_suffix_fullsize_trial_postcheck_root_terminal.json': '1ba5555f7a2ce428245322c5c8fd45dd0dea9b31a7e44f6d3dfd03ded87bb3a8',
                    'scratch/finnish_language_suffix_fullsize_trial_postcheck_started.json': '8ae4d491ad7b440e4cd8ae67354d8e89e25bf1bcdd17bd8e0f171fae5fd5eff6',
                    'scratch/finnish_language_suffix_fullsize_trial_preplan.json': '1850a305b53108c7338ef754e8e634e2db3a3588922689e35c800bd78fb15f7b',
                    'scratch/finnish_language_suffix_fullsize_trial_recipe.json': 'c3e0f5651958bb2539eabc08dd5d5245fabd99bd1d97a41f0cd70d167b2612ca',
                    'scratch/finnish_language_suffix_fullsize_trial_result.json': '406e704e0458a69e95b0b2afa69bef86c479cf2c7ac8d93569dd6d73a992f4c9',
                    'scratch/finnish_language_suffix_fullsize_trial_root_admission.json': '2efd5b8c4c00ffe87a80a306bc518877842af4db7f7603d03039863101bee1c1',
                    'scratch/finnish_language_suffix_fullsize_trial_root_review.json': 'b5c0ca20126f2dcc33841c2c48a694b7de815c57cd65b58f5b5ba1e20438b7c6',
                    'scratch/finnish_language_suffix_fullsize_trial_root_terminal.json': 'c950e09bf281c065c3b6993d4d89e68348ad14d8a770730c5279b665086d656a',
                    'scratch/finnish_language_suffix_fullsize_trial_started.json': '757d994e9ddd02d08f84871c3f42e11871648cbe1d46464e91b88b31f630bbc2',
                    'scratch/finnish_language_suffix_kernel.c': '21b66a9b4790c839083d4483dfc558b977ffa1291d97c97194f84efef23e90b2',
                    'scratch/finnish_language_suffix_kernel.py': 'bbdf96c5b06f2c4d96fe097570f91fb3ba511315fffdc47cd443b634b27fdc39',
                    'scratch/finnish_language_suffix_kernel_build.py': 'aaa1d23bc1e38fcf4af986522df4f70be329ce279cb33c1eaa775cc61a4b9ef3',
                    'scratch/finnish_language_suffix_kernel_build_manifest.json': '94d50576574d9a48f9e26195e733e09b3b5a0aca2b33440e2a62959e3bfc40ff',
                    'scratch/finnish_language_suffix_kernel_build_preflight_rejection.json': '1a06b1bcf87607b648a7d4c6700b79d0bd1fc35192f7be3ae24da1ae4f528be2',
                    'scratch/finnish_language_suffix_kernel_build_preplan.json': '937ada081e46e0304feb01be506a5467c413b1432539159f44780e757442c6fe',
                    'scratch/finnish_language_suffix_kernel_build_root_admission.json': '3b3ec1e9b8487e2cce4280c9b97123ae6ee603feb2869e99c72036bde99f2779',
                    'scratch/finnish_language_suffix_kernel_build_root_review.json': '2af9c5018551a5d96908bf4bbfd50e90f87d7e86bec5ea4543c97725d9530a2f',
                    'scratch/finnish_language_suffix_kernel_build_root_terminal.json': '6f6186a197d989c66c29e88d3d61d9c5d0c0c940abf8230e2299e02a5bd79abd',
                    'scratch/finnish_language_suffix_kernel_build_started.json': 'e6a2b7c453006f8806605fcbeb35fcc90422684a899810f6da39ab597d4ec2a9',
                    'scratch/finnish_language_suffix_kernel_controls.json': 'f8a1bf0a659a0d2643344b409edfd83d3935e47aa4fc80cfaa8b6906eea92b4b',
                    'scratch/finnish_language_suffix_kernel_controls.py': '96fed38d15aa4a4c5cf4ec03843726536848d27ffda94c8ee79c5070ae1d864a',
                    'scratch/finnish_language_suffix_kernel_controls_started.json': '1968372ab621c5d6049f4b9335817b6214bc6bf1a479d3bcb63766c47a391f69',
                    'scratch/finnish_language_suffix_kernel_independent.c': 'c889e48ed6ef94b329b2ccbbaca8de1aa64bb70f55bdd924eab733a2c7980e8f',
                    'scratch/finnish_language_suffix_kernel_independent.json': 'e9491b108eb38467749bfa0b076275c6af4823fefa542bbf51c269d264cb1c23',
                    'scratch/finnish_language_suffix_kernel_independent.py': '5f550c81dfc3b51d41616496c896331d60cef20239602e6d4f07836c779d147d',
                    'scratch/finnish_language_suffix_kernel_independent_frozen.json': '700f5934300938b9545d2119e2e3e9d11b0a456939bbc52fee2899f137e1ed1b',
                    'scratch/finnish_language_suffix_kernel_preflight_original_build.py': 'e0c61a8ce11ff3359103a561ffe2cf5c8f959ac0900ec9feca93806c9a554e45',
                    'scratch/finnish_language_suffix_kernel_preflight_original_build_preplan.json': '59c67f8ffbcc769e8e5724bbe3affd868fdbfa8d9a0e1beeb02a2d5465202637',
                    'scratch/finnish_language_suffix_kernel_preflight_original_root_admission.json': '600ff80a492b444d0a77df958e23660317765ea01e04dbe3a2fb698986ae6236',
                    'scratch/finnish_language_suffix_kernel_preflight_original_root_review.json': 'bf03471a496176c4708dc0f6b56c01db7eb3d5b05eb10cc0353ebe48c9cd9fc7',
                    'scratch/finnish_language_suffix_kernel_recipe.json': '1954ae3853cac3fe74b315ab28d50482648d8ea361ed3697974e8fd5d5fc9671',
                    'scratch/finnish_language_suffix_kernel_recipe_draft.json': '297f33df5b6d58cf73763bc3c6ee6e9e1f547353858c4ef33bf24080929925bf',
                    'scratch/finnish_language_suffix_kernel_root_micro_scope.json': 'f333cef7e2c95a1b71e2080cb6add59b8191ae3d5b112129b2bcfac10a119cc0',
                    'scratch/finnish_language_suffix_kernel_root_preparation_scope.json': '3dbaf2e4558663e9d9042c26bc69720bc6ad3a3bf8111084ff9e0eb0a2b328cc',
                    'scratch/finnish_language_suffix_kernel_root_review.json': 'e4d95d403e0dbb268d1625102be65c987cfe95f77ba1062babb9e6830e635e73',
                    'scratch/finnish_language_suffix_kernel_root_terminal.json': 'adc2cf9f4a28e5851beb3bc3cfe53a32efdd22a72f9ab1510aaefa630e4c5a56',
                    'scratch/finnish_language_suffix_kernel_run_admission.json': '6f62d1798babf70726873157b63671188fb9fa6767aa3c91ea7fa5ef92a72ec0',
                    'scratch/language_pair_boolean_archive_construction.json': 'b0cc3548e43674baaea90b733aa359548ea15296fc070c1bc6e3c92f8cd41570',
                    'scratch/language_pair_boolean_archive_construction_root_terminal.json': '8173c6b4d03f66da7c0335974ff15ba02a3e138a15ea61626deeb7abd1bc944c',
                    'scratch/language_pair_boolean_archive_default_check.json': '9d154ebb7e1dd70a41ec08bafddf62eb88977a83f95cd9c9e4fbc6ffff56a598',
                    'scratch/language_pair_boolean_archive_recipe.json': 'c2624c1210fd3c3b7ae428de09c1fb38a3ff51c2015f918f6c6763a42169864d',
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
                    'scratch/language_pair_boolean_pushed_clone_check.json': '3e0966559c8ef5ab40093c3a34f4c68e3cd8acc31994fbc48d86ed5ad5840af9',
                    'scratch/language_pair_boolean_root_preparation_scope.json': '45aa808af80d629bdcd643c49899fb8dab8241472ad5b060991fd47216b5ea8d',
                    'scratch/language_pair_boolean_source_design.md': '1a630db842fde30f77241cbd1c539e5ef15405196af64055dfa98bc8cce08aae',
                    'scratch/language_pair_boolean_source_peer_review.md': '929461fc8d37fa0a11dc45eae52fe5b477f372f7c826b59af895bf1a6682f828',
                    'scratch/language_pair_boolean_v2_independent_source_preparation.json': '104bbea15a87a90e4fdea1c41d59f8e7cd0bdd073f6c4ae6ba26cb6440b4b83b',
                    'scratch/language_pair_boolean_v2_root_preparation_scope.json': '57e175bc642f9633f5ec43132112d995a7353545ba09b93fe1388407a3aa852c',
                    'scratch/language_pair_boolean_v2_source_design.md': 'fe3750cafb1259264713dd0afb126cf8fda88c2d8b812efd54611836ddea634f',
                    'scratch/language_pair_boolean_v2_source_peer_review.md': '4bffe90c25a230810795538e45099c3a0cb6cbe3ca0a43fc60739e4f0e897842',
                    'scratch/language_pair_suffix_archive_design.md': 'f8457f103e1573a60404adbfad776bd8857d17e42f05a202e526fbf18eac6995',
                    'scratch/language_pair_suffix_completed_closure.json': 'f5c1ecc602709086ee89410787a40ff7697a64271bb9cec1346c7a789fe277fe',
                    'scratch/language_pair_suffix_trial_design.md': 'b418b30d2d43fe5d8c3acce3bc7246c5e1aa2209534270e0ced9cad1ff72badb',
                    'scratch/language_pair_suffix_trial_independent_source_preparation.json': 'cc403cedfcf3e3a46cd52cacd792c16b2d06d7ea79057b7fbffddb15266ba9d6',
                    'scratch/language_pair_suffix_trial_root_preparation_scope.json': 'd7ecc00ed6c52363fd3a540c614b5cc1373f4bb33a358ba55b0a25de7a2f2aaa',
                    'scratch/language_pair_suffix_trial_source_peer_review.md': '67192d47a83c817b27dc5f25a91671c7c134e6797a7b6cd5a961a2ee2e302977',
                    'scratch/language_return_native_backend_feasibility.md': '8235316d30eaa14b1b3115611bd388786394303dd9fbdf4a2ed91bcb5b9d2932',
                    'scratch/language_root_return_bound_design.md': 'b18d6e95239e4cc36548fa3c78b36c970519a1c9dd8d664f226efe5b69776da8',
                    'scratch/language_root_return_bound_peer_review.md': '803369fd7151970a505a79347a4230fb5e68a6242697a51a500352ba90171708',
                    'scratch/language_suffix_bestfirst_root_preparation_scope.json': '6ded228c5a90d1e4a5c6fb40bc1528978a7251013c77ec058147824e9a9ee01e',
                    'scratch/language_suffix_bestfirst_source_peer_review.md': '82bbedf06ea8617c8ae110d7bbac3ab6a6bb88e2e660051fca93c197f768c07b',
                    'scratch/language_suffix_bound_resource_metadata.json': '6a6ae13ac05721a315f97a463daeec6d8e422b1741aac1deb1accc502c569b07',
                    'scratch/language_suffix_fullsize_audit_source_peer_review.md': 'd6df5da6826f5077a9544c8ef42e7f11ca06695a690f81802e887431af51e19f',
                    'scratch/language_suffix_fullsize_compile_source_peer_review.md': '6ed9f1c0932bec03156ce7e79cbaf10bbf0c6efc7213e2dd1606ea7a5c87a182',
                    'scratch/language_suffix_fullsize_root_preparation_scope.json': 'bd0789031bb42a7f59b0219594d6f5406c1b5572b3fa290445bf94a1699eeaf2',
                    'scratch/language_suffix_fullsize_storage_design.md': '512d900ff330ee2153aec3b90ca14e12d6111f4865dee8c6ce1f809713132ad5',
                    'scratch/language_suffix_fullsize_storage_peer_review.md': '49521d010574f37535bbc7df9313d245989f5635e6143df184aabc2bc146346d',
                    'scratch/language_suffix_fullsize_storage_root_design_scope.json': 'b881e0d21de3c729b4844902bb6af77d0c600e080dcbceafa732438ba5c2c6e3',
                    'scratch/language_suffix_fullsize_storage_root_review.json': 'a161731b8b28e770054b0324ca5384c6158a2bee7e46c52eb77631dcd31c319a',
                    'scratch/language_suffix_fullsize_trial_root_preparation_scope.json': '4e14c9104c5c3952c9aacc6701e4ca513d5fdb7219805eb3e387bdb798f6d54a',
                    'scratch/language_suffix_fullsize_trial_source_peer_review.md': 'f1497b1e414b9196d0e46458876a51f40102c0902f9534ee2c9bf8103d4ba10c',
                    'scratch/language_suffix_kernel_build_preflight_correction_peer_review.md': '2153b51ad2e534e1e4abdb20f22a885bfe4ac69d4a12631bb6425344b2150264',
                    'scratch/language_suffix_kernel_independent_source_peer_review.md': 'f237d496662c77c0f4a0d0729d24ded51dba59837aea6d14c3944bd23bd819d2',
                    'scratch/language_suffix_kernel_native_source_peer_review.md': 'e4c2c1aab24bf371ec76c9696981ae821305995dd7c1c9fea1160acea255223f',
                    'scratch/language_suffix_native_build/checker.dll': 'a410e18be42b88bad9d04e34f1ac9780875e099dc1183cdf48c49e47a6d88c15',
                    'scratch/language_suffix_native_build/checker.obj': '3ea7e417a8aa8ef3106b73becf1efd288663055165bb0d2e19dfc7f1b444fc52',
                    'scratch/language_suffix_native_build/checker_compile.json': '959d5e2771e65d44aab22246657c2617198b6afbb629e0d712ced310dbd801d9',
                    'scratch/language_suffix_native_build/checker_link.json': '9d64c851a0e1e8186b0b6805a45a4a2a80bccfcba1c6eac95f28bd8fc611d71f',
                    'scratch/language_suffix_native_build/checker_readobj.json': '31ef9cc7429aa540795b8e30afc76b8f9843ee24856057e59f62840c4d5f5187',
                    'scratch/language_suffix_native_build/checker_undefined.json': '84580905df5aab2eeaa7574b156e1475435971c63fbbf33cb8d1eebdf02aa031',
                    'scratch/language_suffix_native_build/clang_version.json': '6c741b5e7766671ee5c87e22e21392ce1563993ef206c638ffeb294ca1deb496',
                    'scratch/language_suffix_native_build/linker_version.json': '4e77c820ca1bb8e29def85faf79771564ce412718c6b596bddcef0e2ceef40c6',
                    'scratch/language_suffix_native_build/nm_version.json': '8abe97f153e625a9e8bb8a9a6c929db302342177a4af17d763e21fd3a1a3da41',
                    'scratch/language_suffix_native_build/producer.dll': '9d3139cf61bfaf8c2aff73abaa0e023bd84d2941d3b4627f764360576c625850',
                    'scratch/language_suffix_native_build/producer.obj': '3f904dd8d9c34f91feaab5b5493746c101fffeedc47d335795c35aee2c020df5',
                    'scratch/language_suffix_native_build/producer_compile.json': '7ca9d972200791aa29549421c4cfccc342b30e7ded4743f497bcd0125f3919d2',
                    'scratch/language_suffix_native_build/producer_link.json': '092ee538ae8949ebda35e303d0431311fb13fb609da27079cc87ca0b1ce4a7ee',
                    'scratch/language_suffix_native_build/producer_readobj.json': 'd7863178eae82b3e563d42b2fbd75a83d657e4c02e823eddc320e7f69b5107e0',
                    'scratch/language_suffix_native_build/producer_undefined.json': '659925372df6a4fb04bc310ee365aca16a2da41858e392fc6384daade63da869',
                    'scratch/language_suffix_native_build/readobj_version.json': 'cc54bbc13f7e974445388b29bdbc22afcb90cecdb97d82a1129f177f65960d86',
                    'scratch/language_suffix_next_design_independent.md': '2f7684e9084557d300ac6df699dc32dd897c8d194a306c19be9119c4772a4d98',
                    'scratch/language_suffix_next_design_options.md': '215e1ca1186cb495ec6b37bd5732ffb305c0df180685d138816189273bdd4d20',
                    'scratch/language_suffix_return_bound_design.md': 'd0a3b405c699885e5d6bfd2bfaf858a037c8d4047c2bf5c7fb1c26c31ee64f40',
                    'scratch/language_suffix_return_bound_peer_review.md': 'de7b8f0cb34762ba80ece772f276abb52d264f738ac1328f925887d3a62f1447',
                    'scratch/paired_domain_gate.py': '6dd18f07fecaa5078f59f012aaaa70f8b19fcfdb8095639448b5fcf1f5519987',
                    'scratch/prepare_suffix_kernel_build_admission.py': '169a7c338ab8bc5011b7de20a7dea0a844f41e1fa531a9e3703d78d620adb237',
                    'scratch/prepare_suffix_kernel_preflight_original_build_admission.py': '24015c316b2cf0f9c1cefe5349d68710d7fa24901fdc7a4b76da944989ba06df',
                    'scripts/adjacent_language_pair_boolean_archive.py': 'd0f0683309a842009bc78015fa663201851feab3007a6570e70ed360a03fd92f'},
 'forbidden_member_paths': ['scratch/language_bound_current_stage.json',
                            'scratch/finnish_language_fixture_private.json',
                            'scratch/language_suffix_fullsize_table.bin',
                            'scratch/language_suffix_fullsize_table.gz',
                            'scratch/language_pair_boolean_fullsize_table.bin'],
 'local_member_paths': ['scratch/build_language_pair_suffix_archive.py',
                        'scratch/draft_adjacent_language_pair_suffix_archive.py',
                        'scratch/finnish_language_pair_suffix_bestfirst.py',
                        'scratch/finnish_language_pair_suffix_reader.py',
                        'scratch/finnish_language_pair_suffix_sealed_io.py',
                        'scratch/finnish_language_pair_suffix_trial.py',
                        'scratch/finnish_language_pair_suffix_trial_postcheck.json',
                        'scratch/finnish_language_pair_suffix_trial_postcheck.py',
                        'scratch/finnish_language_pair_suffix_trial_postcheck_frozen.json',
                        'scratch/finnish_language_pair_suffix_trial_postcheck_root_terminal.json',
                        'scratch/finnish_language_pair_suffix_trial_postcheck_started.json',
                        'scratch/finnish_language_pair_suffix_trial_preplan.json',
                        'scratch/finnish_language_pair_suffix_trial_recipe.json',
                        'scratch/finnish_language_pair_suffix_trial_result.json',
                        'scratch/finnish_language_pair_suffix_trial_root_admission.json',
                        'scratch/finnish_language_pair_suffix_trial_root_review.json',
                        'scratch/finnish_language_pair_suffix_trial_root_terminal.json',
                        'scratch/finnish_language_pair_suffix_trial_started.json',
                        'scratch/language_pair_boolean_archive_construction.json',
                        'scratch/language_pair_boolean_archive_construction_root_terminal.json',
                        'scratch/language_pair_boolean_archive_default_check.json',
                        'scratch/language_pair_boolean_pushed_clone_check.json',
                        'scratch/language_pair_suffix_archive_completed_note.md',
                        'scratch/language_pair_suffix_archive_construction_admission.json',
                        'scratch/language_pair_suffix_archive_construction_started.json',
                        'scratch/language_pair_suffix_archive_design.md',
                        'scratch/language_pair_suffix_archive_inventory.json',
                        'scratch/language_pair_suffix_archive_preplan.json',
                        'scratch/language_pair_suffix_archive_recipe.json',
                        'scratch/language_pair_suffix_archive_root_preparation_scope.json',
                        'scratch/language_pair_suffix_archive_root_review.json',
                        'scratch/language_pair_suffix_archive_source_peer_review.md',
                        'scratch/language_pair_suffix_completed_closure.json',
                        'scratch/language_pair_suffix_trial_design.md',
                        'scratch/language_pair_suffix_trial_independent_source_preparation.json',
                        'scratch/language_pair_suffix_trial_root_preparation_scope.json',
                        'scratch/language_pair_suffix_trial_source_peer_review.md',
                        'scripts/adjacent_language_pair_boolean_archive.py'],
 'metadata_member_paths': ['scratch/finnish_language_pair_suffix_trial_postcheck_frozen.json',
                           'scratch/finnish_language_pair_suffix_trial_postcheck_root_terminal.json',
                           'scratch/finnish_language_pair_suffix_trial_postcheck_started.json',
                           'scratch/finnish_language_pair_suffix_trial_preplan.json',
                           'scratch/finnish_language_pair_suffix_trial_recipe.json',
                           'scratch/finnish_language_pair_suffix_trial_root_admission.json',
                           'scratch/finnish_language_pair_suffix_trial_root_review.json',
                           'scratch/finnish_language_pair_suffix_trial_root_terminal.json',
                           'scratch/finnish_language_pair_suffix_trial_started.json',
                           'scratch/language_pair_boolean_archive_construction.json',
                           'scratch/language_pair_boolean_archive_construction_root_terminal.json',
                           'scratch/language_pair_boolean_archive_default_check.json',
                           'scratch/language_pair_boolean_pushed_clone_check.json',
                           'scratch/language_pair_suffix_archive_construction_admission.json',
                           'scratch/language_pair_suffix_archive_construction_started.json',
                           'scratch/language_pair_suffix_archive_inventory.json',
                           'scratch/language_pair_suffix_archive_preplan.json',
                           'scratch/language_pair_suffix_archive_recipe.json',
                           'scratch/language_pair_suffix_archive_root_preparation_scope.json',
                           'scratch/language_pair_suffix_archive_root_review.json',
                           'scratch/language_pair_suffix_completed_closure.json',
                           'scratch/language_pair_suffix_trial_independent_source_preparation.json',
                           'scratch/language_pair_suffix_trial_root_preparation_scope.json'],
 'omitted_artifacts': {'scratch/language_suffix_fullsize_table.bin': {'clean_clone_available': False,
                                                                      'sha256': '28038df3d9f7f81024e6cc479c694e6c9ee5d81771a8216cee12c55f921d724f',
                                                                      'size_bytes': 960558448},
                       'scratch/language_suffix_fullsize_table.gz': {'clean_clone_available': False,
                                                                     'sha256': '77c74ce69f3e575b8bb5d8a8e468ff138eea85922bf723f101bd364c923fc52a',
                                                                     'size_bytes': 240149062,
                                                                     'upload_performed': False,
                                                                     'user_storage_preference_pending': True}},
 'opaque_member_paths': ['scratch/finnish_language_pair_suffix_trial_result.json',
                         'scratch/finnish_language_pair_suffix_trial_postcheck.json'],
 'outputs': {'admission': 'scratch/language_pair_suffix_archive_construction_admission.json',
             'note': 'notes/ADJACENT_LANGUAGE_PAIR_SUFFIX.md',
             'packet': 'results/adjacent_language_pair_suffix_attempt.json',
             'receipt': 'scratch/language_pair_suffix_archive_construction.json',
             'recipe': 'scratch/language_pair_suffix_archive_recipe.json',
             'review': 'scratch/language_pair_suffix_archive_root_review.json',
             'started': 'scratch/language_pair_suffix_archive_construction_started.json',
             'terminal': 'scratch/language_pair_suffix_archive_construction_root_terminal.json',
             'validator': 'scripts/adjacent_language_pair_suffix_archive.py'},
 'parent42_source': 'scripts/adjacent_language_suffix_fullsize_archive.py',
 'parent42_source_sha256': '253d61bffe963137a90b66e8246b5bcfc01b8538e0dcf87a4d70bcee691eb783',
 'parent_small_metadata': {'admission': {'path': 'scratch/language_pair_boolean_archive_construction_admission.json',
                                         'sha256': '10e4cdb6968864063986e0bd2f3378566df33a4a7c31705b04abe490f4fcaf15'},
                           'recipe': {'path': 'scratch/language_pair_boolean_archive_recipe.json',
                                      'sha256': 'c2624c1210fd3c3b7ae428de09c1fb38a3ff51c2015f918f6c6763a42169864d'},
                           'started': {'path': 'scratch/language_pair_boolean_archive_construction_started.json',
                                       'sha256': 'e5a0a98dba475406a6cd306b034113044858b2ae4f23766a1e1988ff0f61ad26'}},
 'parent_source': 'scripts/adjacent_language_pair_boolean_archive.py',
 'parent_source_sha256': 'd0f0683309a842009bc78015fa663201851feab3007a6570e70ed360a03fd92f',
 'policy': {'G_copy_or_overwrite': False,
            'byte_archival_only': True,
            'current_public_model_count_raw_private_ninth_read_or_hash': False,
            'existing_tracked_G_hash_only_after_own_BUILD_STARTED': True,
            'numerical_JSON_body_parse_by_builder': False,
            'numerical_replay_or_owner_import': False,
            'old_F_payload_or_gzip_read_or_hash': False,
            'physical_search_gate_or_Eye_solution': False,
            'rawG_embedded_in_packet': False,
            'scratch_G_table_or_index_read_or_hash': False},
 'scope': 'scratch/language_pair_suffix_archive_root_preparation_scope.json',
 'scope_sha256': '3bb790c3fa730b8fd45669b104c6a4a88ffc5d956cc345a65072b9091169e95f',
 'source_cohort': ['scratch/draft_adjacent_language_pair_suffix_archive.py',
                   'scratch/build_language_pair_suffix_archive.py',
                   'scratch/language_pair_suffix_archive_preplan.json',
                   'scratch/language_pair_suffix_archive_inventory.json',
                   'scratch/language_pair_suffix_archive_completed_note.md',
                   'scratch/language_pair_suffix_archive_root_preparation_scope.json',
                   'scratch/language_pair_suffix_archive_source_peer_review.md'],
 'typed_factual_summary': {'accepted_saved_proof_accounting_only': {'F_scalar_reads': 780,
                                                                    'G_full_slice_reads': 808,
                                                                    'inherited_F_prefix_records': 61,
                                                                    'new_G_states': 20},
                           'all_nine_Eye_messages_solved': False,
                           'candidate_available': False,
                           'generated_child_attempts': 100000,
                           'inference_status': 'UNKNOWN',
                           'maximum_popped_layer': 18,
                           'observed_G_depth_or_candidate_improvement': False,
                           'private_or_ninth_validation_admitted': False,
                           'recovery_gates_passed': False,
                           'valid_G_rejections': 0,
                           'whole_heap_replayed': False}}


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
    return strict_json(blob)


def check_bindings(value,pins):
    require(type(value) is dict,'Exact hash map.')
    for name,pin in value.items():
        canonical_name(name); require(hex_sha(pin) and pins.get(name)==pin,'Resolved exact hash link: '+name)


def checked_links(value,pins):
    if type(value) is dict:
        for key,item in value.items():
            if key in ('bindings','source_bindings','fixed_source_and_opaque_proof_evidence',
                       'fixed_evidence','fixed_inherited_evidence','parent_resolved_hashes','fixed_parent_overlap',
                       'parent_resolved_commitments','completed_trial_source_and_opaque_proof_bindings',
                       'completed_parent_overlap','new_completed_members','parent_small_metadata_dependencies',
                       'completed_suffix_bindings','completed_pair_bindings') and type(item) is dict:
                check_bindings(item,pins)
            # Frozen preplans also use these words for descriptive strings or
            # integer census fields. Exact stage hash maps are checked below.
            elif type(item) in (dict,list): checked_links(item,pins)
    elif type(value) is list:
        for item in value:
            if type(item) in (dict,list): checked_links(item,pins)


def parent_members(priors):
    require(len(priors)==7,'Optional43 and six exact prior outer archive packets.')
    members={}; blobs={}
    for packet,descriptor in zip(priors,CONTRACT['dependencies']):
        require(packet['schema']==descriptor['schema'] and type(packet['frozen_member_count']) is int and
                packet['frozen_member_count']==descriptor['frozen_member_count']==len(packet['frozen_members']),
                'Parent schema and exact local census.')
        require(not set(members)&set(packet['frozen_members']),'Disjoint parent packet local sets.')
        for name,record in packet['frozen_members'].items():
            blobs[name]=member_bytes(name,record); members[name]=record
    require(len(members)==1259 and exact(priors[0]['dependencies'],CONTRACT['dependencies'][1:]) and
            exact(priors[0]['direct_binary'],CONTRACT['existing_tracked_G_binary']),
            'Parent1259, exact prior links and existing binary descriptor.')
    return members,blobs


def known_hashes(members):
    pins={name:item['sha256'] for name,item in members.items()}
    pins.update({d['path']:d['sha256'] for d in CONTRACT['dependencies']})
    pins.update({name:item['sha256'] for name,item in CONTRACT['omitted_artifacts'].items()})
    binary=CONTRACT['existing_tracked_G_binary']
    pins[binary['source_path']]=binary['sha256']; pins[binary['tracked_path']]=binary['sha256']
    return pins


def parent_literal_mapping(blobs,pins,io):
    source=blobs[CONTRACT['parent_source']]
    require(sha(source)==CONTRACT['parent_source_sha256'],'Installed Optional43 source exact archived bytes.')
    selected=literal_constants(source,('ARCHIVE_PATH','ARCHIVE_SHA','CONTRACT'))
    old=selected['CONTRACT']
    require(selected['ARCHIVE_PATH']==CONTRACT['dependencies'][0]['path'] and
            selected['ARCHIVE_SHA']==CONTRACT['dependencies'][0]['sha256'] and
            exact(old['dependencies'],CONTRACT['dependencies'][1:]) and
            old['parent_source']==CONTRACT['parent42_source'] and
            old['parent_source_sha256']==CONTRACT['parent42_source_sha256'], 'Parent literal source protocol.')
    source42=blobs[CONTRACT['parent42_source']]
    require(sha(source42)==CONTRACT['parent42_source_sha256'],'Installed Optional42 source exact archived bytes.')
    fields=literal_constants(source42,('LOCAL_SHA','INHERITED_SHA','DEPENDENCIES'))
    inherited={**fields['INHERITED_SHA'],**fields['LOCAL_SHA']}
    require(len(inherited)==1168 and not set(fields['LOCAL_SHA'])&set(fields['INHERITED_SHA']) and
            exact(fields['DEPENDENCIES'],old['dependencies'][1:]), 'Parent42 disjoint literal1168.')
    metadata={}
    for key,descriptor in CONTRACT['parent_small_metadata'].items():
        require(descriptor['path']==old['outputs'][key] and pins[descriptor['path']]==descriptor['sha256'],
                'Exact closed three parent metadata inputs.')
        blob=blobs[descriptor['path']]
        require(len(blob)<=524288 and sha(blob)==descriptor['sha256'],'Bounded pinned parent stage metadata.')
        metadata[key]=strict_json(blob); io['metadata_member_JSON_decodes']+=1
    recipe=metadata['recipe']; admission=metadata['admission']; started=metadata['started']
    links=recipe['bindings']; check_bindings(links,pins)
    require(recipe['schema']=='pair-boolean-archive-recipe-v1' and recipe['status'].startswith('FROZEN') and
            len(links)==92 and admission['schema']=='pair-boolean-archive-construction-admission-v1' and
            admission['status'].startswith('ADMITTED') and admission['allow_once_archive_build'] is True and
            started['schema']=='pair-boolean-archive-construction-started-v1' and started['status']=='STARTED' and
            exact(admission['bindings'],links) and exact(started['bindings'],links) and
            admission['recipe_sha256']==CONTRACT['parent_small_metadata']['recipe']['sha256'] and
            started['recipe_sha256']==admission['recipe_sha256'] and
            started['admission_sha256']==CONTRACT['parent_small_metadata']['admission']['sha256'],
            'Completed parent recipe/admission/STARTED links, never owner execution.')
    overlap=set(links)&set(inherited)
    require(len(overlap)==5 and all(links[name]==inherited[name] for name in overlap),'Five equal old overlaps.')
    local={name:pin for name,pin in links.items() if name not in inherited}
    require(len(local)==87,'Parent recipe92 minus five overlaps.')
    for descriptor in CONTRACT['parent_small_metadata'].values(): local[descriptor['path']]=descriptor['sha256']
    index=old['protected_new_G_artifacts']['index']; local[index['path']]=index['sha256']
    require(len(local)==91 and sorted(local)==old['local_member_paths'] and not set(local)&set(inherited),
            'Parent local91 from recipe/protocol/index commitments, no index-body decode.')
    resolved={**inherited,**local}; require(len(resolved)==1259,'Exact source/metadata-derived parent1259.')
    return resolved


def stage_claims(metadata,members,pins):
    prefix='scratch/finnish_language_pair_suffix_trial'
    terminal=metadata[prefix+'_root_terminal.json']; post=metadata[prefix+'_postcheck_root_terminal.json']
    require(terminal['schema']=='pair-suffix-trial-root-terminal-v1' and terminal['status'].startswith('COMPLETED') and
            terminal['terminal_exit_code']==0 and terminal['inference_status']=='unknown' and
            terminal['candidate_available'] is False and terminal['generated_children']==100000 and
            terminal['maximum_layer_popped']==18 and terminal['valid_G_rejections']==0 and
            terminal['private_ninth_or_retry_admitted'] is False and terminal['all_nine_Eye_messages_solved'] is False and
            terminal['stop_reason']=='generated_child_limit_mid_observed_parent', 'Typed UNKNOWN, cap100k, layer18, Gfalse0.')
    require(post['schema']=='pair-suffix-trial-postcheck-root-terminal-v1' and post['status'].startswith('COMPLETED') and
            post['terminal_exit_code']==0 and post['inference_status']=='unknown' and post['candidate_available'] is False and
            post['private_ninth_or_retry_admitted'] is False and post['all_nine_Eye_messages_solved'] is False,
            'Independent saved-record acceptance leaves recovery gates closed.')
    checks=((terminal,'result_sha256',prefix+'_result.json'),(terminal,'recipe_sha256',prefix+'_recipe.json'),
            (terminal,'started_sha256',prefix+'_started.json'),(terminal,'admission_sha256',prefix+'_root_admission.json'),
            (terminal,'post_frozen_sha256',prefix+'_postcheck_frozen.json'),
            (terminal,'postcheck_source_sha256',prefix+'_postcheck.py'),(post,'audit_sha256',prefix+'_postcheck.json'),
            (post,'trial_result_sha256',prefix+'_result.json'),(post,'recipe_sha256',prefix+'_recipe.json'),
            (post,'trial_started_sha256',prefix+'_started.json'),(post,'trial_root_terminal_sha256',prefix+'_root_terminal.json'),
            (post,'post_frozen_sha256',prefix+'_postcheck_frozen.json'),(post,'post_started_sha256',prefix+'_postcheck_started.json'))
    for record,key,name in checks: require(record[key]==pins[name],'Exact completed trial scalar link: '+key)
    require(members[prefix+'_result.json']['byte_length']==7840798 and
            members[prefix+'_postcheck.json']['byte_length']==81254, 'Exact opaque result/audit extents, no numerical parsing.')
    recipe=metadata[prefix+'_recipe.json']; closure=metadata[CONTRACT['completed_closure']]
    require(recipe['schema']=='pair-suffix-trial-recipe-v1' and recipe['status'].startswith('FROZEN') and
            len(recipe['source_bindings'])==205, 'Closed old trial source205 metadata.')
    completed=closure['completed_trial_source_and_opaque_proof_bindings']
    require(closure['schema']=='pair-suffix-completed-preservation-closure-v1' and len(completed)==214 and
            all(completed[name]==pin for name,pin in recipe['source_bindings'].items()) and
            len(set(completed)-set(recipe['source_bindings']))==9 and
            len(closure['completed_parent_overlap'])==194 and len(closure['new_completed_members'])==20 and
            closure['old_or_new_numerical_result_audit_body_decode'] is False and
            closure['public_model_F_G_raw_private_ninth_live_read_or_hash'] is False,
            '205 source links plus nine completed records; root closure had no protected-body reads.')
    # Accepted old61/new20 and F780/G808 are frozen summary commitments only.
    # Their opaque audit bytes were checked; no operations or heap states replayed.


def binary_integrity(descriptor,io):
    require(exact(descriptor,CONTRACT['existing_tracked_G_binary']),'Existing tracked G descriptor, no new binary.')
    target=workspace_path(descriptor['tracked_path']); before=target.stat(); total=0; hasher=hashlib.sha256()
    import os
    identity=lambda st:(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
    with target.open('rb') as stream:
        require(identity(os.fstat(stream.fileno()))==identity(before) and before.st_size==21328704,
                'Held existing binary identity/extent.')
        while total<descriptor['size_bytes']:
            blob=stream.read(min(4194304,descriptor['size_bytes']-total)); require(blob,'Complete tracked G byte stream.')
            total+=len(blob); hasher.update(blob)
        require(stream.read(1)==b'' and identity(os.fstat(stream.fileno()))==identity(before) and
                identity(target.stat())==identity(before),'Unchanged held/path identity and exact EOF.')
    require(total==descriptor['size_bytes'] and hasher.hexdigest()==descriptor['sha256'],'Existing G byte integrity only.')
    io['raw_binary_integrity_reads']+=1; io['raw_binary_integrity_bytes']+=total


def validate(packet,priors,io):
    config=CONTRACT['configuration']; policy=CONTRACT['policy']
    require(packet['schema']==SCHEMA and exact(packet['configuration'],config) and exact(packet['policy'],policy) and
            exact(packet['dependencies'],CONTRACT['dependencies']) and
            exact(packet['typed_factual_summary'],CONTRACT['typed_factual_summary']) and
            exact(packet['omitted_artifacts'],CONTRACT['omitted_artifacts']), 'Closed packet schema/config/policy/typed facts.')
    parents,parent_blobs=parent_members(priors); local=packet['frozen_members']
    require(type(packet['frozen_member_count']) is int and packet['frozen_member_count']==38 and len(local)==38 and
            list(local)==CONTRACT['local_member_paths'] and not set(local)&set(parents),'Exact local38 disjoint sorted names.')
    blobs={name:member_bytes(name,item) for name,item in local.items()}
    require(all('utf8_exact_contents' in item for item in local.values()),'New locals exact UTF8; binary/index inherited separately.')
    members={**parents,**local}; all_blobs={**parent_blobs,**blobs}; pins=known_hashes(members)
    require(len(members)==1297,'Resolved1297 packet members; existing binary not embedded.')
    for name,pin in CONTRACT['fixed_evidence'].items(): require(members[name]['sha256']==pin,'Fixed222 actual member identity: '+name)
    parent_pins=parent_literal_mapping(all_blobs,pins,io)
    require(exact(parent_pins,{name:item['sha256'] for name,item in parents.items()}),'Actual parent packets equal source-derived1259 map.')
    metadata={}
    for name in CONTRACT['metadata_member_paths']:
        require(len(blobs[name])<=524288,'Bounded explicit member metadata.')
        metadata[name]=strict_json(blobs[name]); io['metadata_member_JSON_decodes']+=1
    require(not set(metadata)&set(CONTRACT['opaque_member_paths']) and
            sorted(set(metadata)|set(CONTRACT['opaque_member_paths']))==sorted(n for n in local if n.endswith('.json')),
            'Closed metadata23 / opaque2 JSON partition; no audit-size exception.')
    for value in metadata.values(): checked_links(value,pins)
    scope=metadata[CONTRACT['scope']]; inventory=metadata['scratch/language_pair_suffix_archive_inventory.json']
    require(sha(blobs[CONTRACT['scope']])==CONTRACT['scope_sha256'] and
            exact(scope['fixed_source_and_opaque_proof_evidence'],CONTRACT['fixed_evidence']) and
            exact(scope['source_cohort'],CONTRACT['source_cohort']) and exact(scope['parent_resolved_commitments'],parent_pins) and
            exact(scope['typed_factual_summary'],CONTRACT['typed_factual_summary']) and
            exact(scope['existing_tracked_G_binary_commitment_only'],CONTRACT['existing_tracked_G_binary']), 'Root source-only scope exact.')
    require(exact(inventory['parent_resolved_hashes'],parent_pins) and
            exact(inventory['local_member_paths'],CONTRACT['local_member_paths']) and exact(inventory['configuration'],config),
            'Closed inventory identity/census.')
    overlap={n:h for n,h in CONTRACT['fixed_evidence'].items() if n in parent_pins}
    require(len(overlap)==195 and exact(inventory['fixed_parent_overlap'],overlap),'Exactly195 equal parent overlaps.')
    review=metadata[CONTRACT['outputs']['review']]; recipe=metadata[CONTRACT['outputs']['recipe']]
    admission=metadata[CONTRACT['outputs']['admission']]; started=metadata[CONTRACT['outputs']['started']]
    base={**CONTRACT['fixed_evidence'],**{n:pins[n] for n in CONTRACT['source_cohort']}}
    require(len(base)==229 and review['schema']=='pair-suffix-archive-root-review-v1' and review['status'].startswith('PASS') and
            review['metadata_freeze_admitted'] is True and review['scope_sha256']==CONTRACT['scope_sha256'] and
            exact(review['bindings'],base),'Separate root source229 review PASS.')
    bindings={**base,CONTRACT['outputs']['review']:pins[CONTRACT['outputs']['review']]}
    require(len(bindings)==230 and exact(recipe['bindings'],bindings) and exact(packet['bindings'],bindings),'Recipe230 exact links.')
    plan=metadata['scratch/language_pair_suffix_archive_preplan.json']
    require(recipe['schema']=='pair-suffix-archive-recipe-v1' and recipe['status'].startswith('FROZEN') and
            recipe['scope_sha256']==CONTRACT['scope_sha256'] and exact(recipe['plan'],plan) and
            exact(recipe['existing_tracked_G_binary'],CONTRACT['existing_tracked_G_binary']) and
            exact(recipe['parent_descriptors'],CONTRACT['dependencies']) and
            recipe['parent_packet_or_tracked_G_read'] is False and recipe['numerical_body_decode_or_owner_import'] is False,
            'Metadata freeze, no payload integrity before own construction marker.')
    require(admission['schema']=='pair-suffix-archive-construction-admission-v1' and admission['status'].startswith('ADMITTED') and
            admission['allow_once_archive_build'] is True and admission['recipe_sha256']==pins[CONTRACT['outputs']['recipe']] and
            admission['root_review_sha256']==pins[CONTRACT['outputs']['review']] and exact(admission['bindings'],bindings),
            'Separate once-only archive construction admission.')
    require(started['schema']=='pair-suffix-archive-construction-started-v1' and started['status']=='STARTED' and
            started['recipe_sha256']==pins[CONTRACT['outputs']['recipe']] and
            started['admission_sha256']==pins[CONTRACT['outputs']['admission']] and exact(started['bindings'],bindings) and
            started['before_parent_payload_member_or_tracked_G_integrity_reads'] is True,'Exclusive own STARTED provenance.')
    for record in (review,recipe,admission,started,plan):
        require(exact(record['configuration'],config) and exact(record['policy'],policy),'Exact stage configuration/policy.')
    require(exact(plan['fixed_evidence'],CONTRACT['fixed_evidence']) and exact(plan['source_cohort'],CONTRACT['source_cohort']) and
            exact(plan['existing_tracked_G_binary'],CONTRACT['existing_tracked_G_binary']) and
            exact(plan['typed_factual_summary'],CONTRACT['typed_factual_summary']),'Exact preplan and factual scope.')
    require(exact(packet['construction'],{'recipe_sha256':pins[CONTRACT['outputs']['recipe']],
            'admission_sha256':pins[CONTRACT['outputs']['admission']],'started_sha256':pins[CONTRACT['outputs']['started']]}),
            'Packet sole construction links without self cycle.')
    stage_claims(metadata,members,pins); binary_integrity(packet['existing_tracked_binary'],io)
    require(io['archive_JSON_reads']==8 and io['raw_binary_integrity_reads']==1 and
            io['raw_binary_integrity_bytes']==21328704 and io['metadata_member_JSON_decodes']==26,
            'Exactly8 outerJSON+1binary integrity stream;26 explicit small metadata decodes.')
    return {'status':'PASS optional44 exact bytes/source/config/provenance; numerical proof bodies opaque',
            'configuration':config,'typed_factual_summary':CONTRACT['typed_factual_summary'],'io_counts':io,
            'all_nine_Eye_messages_solved':False,'recovery_gates':'UNPASSED','numerical_or_owner_replay':False}


def main():
    require(not sys.flags.optimize,'Optimized Python forbidden before integrity I/O.')
    require(hex_sha(ARCHIVE_SHA),'Own pin pending; fail before ANY payload read.')
    io={'archive_JSON_reads':0,'archive_JSON_bytes':0,'raw_binary_integrity_reads':0,
        'raw_binary_integrity_bytes':0,'metadata_member_JSON_decodes':0}
    packet=read_packet(ARCHIVE_PATH,ARCHIVE_SHA,io)
    priors=[read_packet(d['path'],d['sha256'],io) for d in CONTRACT['dependencies']]
    print(json.dumps(validate(packet,priors,io),sort_keys=True))


if __name__=='__main__': main()
