"""Optional41 SOURCE DRAFT: exact bytes/provenance, no numerical replay.

Future default reads exactly five archives. All inherited JSON and the new
controls result stay opaque; native base64 payloads are integrity-only bytes.
Own pin None fails before data reads. No captured source import/execution.
"""
import ast
import base64
import hashlib
import json
import math
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_PATH = 'results/adjacent_language_suffix_bestfirst_attempt.json'
ARCHIVE_SHA = 'edd88f8863afba417477eb2a570eace31986f243ddc8f45bc555ab5c756417de'
SCHEMA = 'adjacent_language_suffix_bestfirst_optional_archive_v1'
ROLE = 'byte/source/config/provenance validation; tiny physical and numerical proofs remain saved'
STEM = 'scratch/finnish_language_suffix_bestfirst'
DEPENDENCIES = [
    {'path':'results/adjacent_language_suffix_kernel_attempt.json',
     'sha256':'1e75d691dada9c5ed73b232440fe07a10e2b25ed0c0fc02995bbcdfdfecfc0ea',
     'frozen_member_count':57,'payload_reembedded':False},
    {'path':'results/adjacent_language_bestfirst_attempt.json',
     'sha256':'33a8c85b0ad9d9b5d5a8afdcebe6821662ce7e3f0e23fb98b12d140f7b0fe571',
     'frozen_member_count':65,'payload_reembedded':False},
    {'path':'results/adjacent_language_attempt.json',
     'sha256':'558171d16240d8791c79ea5fe78e8b844f3bc49125d8d856f1c1c49193441079',
     'frozen_member_count':32,'payload_reembedded':False},
    {'path':'results/adjacent_language_block_attempt.json',
     'sha256':'ae04e698aca9662f933bb27a972e147386751b9b55f2472db1307df5e21ee7fa',
     'frozen_member_count':16,'payload_reembedded':False},
]

FIXED_EVIDENCE = {'scratch/finnish_language_bestfirst.py': '671b363e5c32e818267bc39779a058d979a22352c043470b2a2e893a3f1927e5',
 'scratch/finnish_language_bestfirst_controls.json': '9e5d1e69a435f2d1eee0709f0cbe4035490990a68f75a12089d19b9dd013455e',
 'scratch/finnish_language_bestfirst_independent.json': '8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa',
 'scratch/finnish_language_bestfirst_recipe_draft.json': 'a00ac933427dbb78a935950162f9a4c0c61a460bab3b30c1f72bf33825da6c3a',
 'scratch/finnish_language_bound.py': '1dcaae420778a66459567f624b670eed47d317367e89b283bb56723f69ae4f33',
 'scratch/finnish_language_bound_independent.json': 'ffacaa7182641f7fa64b102aacc5bb427ada26f1b3663cbc5ea61cb5a7ccc4b6',
 'scratch/finnish_language_bound_model_independent.json': 'e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3',
 'scratch/finnish_language_bound_recipe.json': '8a1704c81ea95cd1f19f5618cd2931c91f0263b7ff1d73dfb8c1e3a7b9884966',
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
 'scratch/language_return_native_backend_feasibility.md': '8235316d30eaa14b1b3115611bd388786394303dd9fbdf4a2ed91bcb5b9d2932',
 'scratch/language_root_return_bound_design.md': 'b18d6e95239e4cc36548fa3c78b36c970519a1c9dd8d664f226efe5b69776da8',
 'scratch/language_root_return_bound_peer_review.md': '803369fd7151970a505a79347a4230fb5e68a6242697a51a500352ba90171708',
 'scratch/language_suffix_bestfirst_root_preparation_scope.json': '6ded228c5a90d1e4a5c6fb40bc1528978a7251013c77ec058147824e9a9ee01e',
 'scratch/language_suffix_bestfirst_source_peer_review.md': '82bbedf06ea8617c8ae110d7bbac3ab6a6bb88e2e660051fca93c197f768c07b',
 'scratch/language_suffix_bound_resource_metadata.json': '6a6ae13ac05721a315f97a463daeec6d8e422b1741aac1deb1accc502c569b07',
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
 'scratch/language_suffix_return_bound_design.md': 'd0a3b405c699885e5d6bfd2bfaf858a037c8d4047c2bf5c7fb1c26c31ee64f40',
 'scratch/language_suffix_return_bound_peer_review.md': 'de7b8f0cb34762ba80ece772f276abb52d264f738ac1328f925887d3a62f1447',
 'scratch/prepare_suffix_kernel_build_admission.py': '169a7c338ab8bc5011b7de20a7dea0a844f41e1fa531a9e3703d78d620adb237',
 'scratch/prepare_suffix_kernel_preflight_original_build_admission.py': '24015c316b2cf0f9c1cefe5349d68710d7fa24901fdc7a4b76da944989ba06df'}

LOCAL_SHA = {'scratch/finnish_language_suffix_bestfirst.py': 'ad1e93981bb93bc5cfde1df8c1aa7218c9b1ddcea7b59904696ea835aa458f44',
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
 'scratch/language_suffix_bestfirst_archive_design.md': 'bb87901334fb2e1eacb0db29f059b93475c2992b27b38ab360b30906eb063c22',
 'scratch/language_suffix_bestfirst_archive_root_preparation_scope.json': '8b744b313c1100165ef436783473f5f154dae74f238fbfc7c43c399e8b58a856',
 'scratch/language_suffix_bestfirst_completed_note_draft.md': 'b1cd16e6184a4c02a588407c18b90815e2855483a8b67dd8ff91b95e6acef90a',
 'scratch/language_suffix_bestfirst_root_preparation_scope.json': '6ded228c5a90d1e4a5c6fb40bc1528978a7251013c77ec058147824e9a9ee01e',
 'scratch/language_suffix_bestfirst_source_peer_review.md': '82bbedf06ea8617c8ae110d7bbac3ab6a6bb88e2e660051fca93c197f768c07b'}

INHERITED_SELECTED_SHA = {'scratch/finnish_language_bestfirst.py': '671b363e5c32e818267bc39779a058d979a22352c043470b2a2e893a3f1927e5',
 'scratch/finnish_language_bestfirst_controls.json': '9e5d1e69a435f2d1eee0709f0cbe4035490990a68f75a12089d19b9dd013455e',
 'scratch/finnish_language_bestfirst_independent.json': '8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa',
 'scratch/finnish_language_bestfirst_recipe_draft.json': 'a00ac933427dbb78a935950162f9a4c0c61a460bab3b30c1f72bf33825da6c3a',
 'scratch/finnish_language_bound.py': '1dcaae420778a66459567f624b670eed47d317367e89b283bb56723f69ae4f33',
 'scratch/finnish_language_bound_independent.json': 'ffacaa7182641f7fa64b102aacc5bb427ada26f1b3663cbc5ea61cb5a7ccc4b6',
 'scratch/finnish_language_bound_model_independent.json': 'e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3',
 'scratch/finnish_language_bound_recipe.json': '8a1704c81ea95cd1f19f5618cd2931c91f0263b7ff1d73dfb8c1e3a7b9884966',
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
 'scratch/language_return_native_backend_feasibility.md': '8235316d30eaa14b1b3115611bd388786394303dd9fbdf4a2ed91bcb5b9d2932',
 'scratch/language_root_return_bound_design.md': 'b18d6e95239e4cc36548fa3c78b36c970519a1c9dd8d664f226efe5b69776da8',
 'scratch/language_root_return_bound_peer_review.md': '803369fd7151970a505a79347a4230fb5e68a6242697a51a500352ba90171708',
 'scratch/language_suffix_bound_resource_metadata.json': '6a6ae13ac05721a315f97a463daeec6d8e422b1741aac1deb1accc502c569b07',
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
 'scratch/language_suffix_return_bound_design.md': 'd0a3b405c699885e5d6bfd2bfaf858a037c8d4047c2bf5c7fb1c26c31ee64f40',
 'scratch/language_suffix_return_bound_peer_review.md': 'de7b8f0cb34762ba80ece772f276abb52d264f738ac1328f925887d3a62f1447',
 'scratch/prepare_suffix_kernel_build_admission.py': '169a7c338ab8bc5011b7de20a7dea0a844f41e1fa531a9e3703d78d620adb237',
 'scratch/prepare_suffix_kernel_preflight_original_build_admission.py': '24015c316b2cf0f9c1cefe5349d68710d7fa24901fdc7a4b76da944989ba06df'}

EXPECTED_SOURCE_AST_PROOF = {'None_no_path_dropped_before_identity_and_heap': True,
 'equal_higher_g_dominance_lower_g_reopen_source_proof': True,
 'full_continuation_identity_excludes_only_g': True,
 'pure_engine_has_no_owner_native_or_file_call': True,
 'runtime_stale_goal_activation_proved': False,
 'shared_physical_language_identity_AST_sha256': {'BestFirst.advance': 'f1edc5fb3271f6c4b132df8957a5f7f672bb24c92ca138235055e9c1dea33aea',
                                                  'BestFirst.consume': '7d464036ff56e7e8699cf02c121fe134246bd2f4786684c250f9186943b1f54b',
                                                  'BestFirst.exposed_tokens': '31182a383cb4f6dd20e6d934ed4b7ba6a4982e94facefe339bfdd5ab9817c6c2',
                                                  'IntegerLanguage': 'e25a3ef91f7e6098a507dda0fa8bcd9e541edd428a07eb16170e234e47acef7d',
                                                  'Node': '606ce62030e1ea611cb88b9e1cc1f1796660ea2e3ccbc6005a965d3607a36e80',
                                                  'State': 'af1296de6b99306457fb6630aee9971a74fd5be66b986602ffb3095d69536162',
                                                  'continuation_identity': '4af0913a41da6a51b8cdfb11bcbf8caced7cb2b616e8741b6551193007f3d8e7',
                                                  'integer_language_from_values': 'cd6ae3dbe939ff2dbdc22095ae89f1d1e8827213625dc2b718a555335901cefb',
                                                  'public_trie': '432679ffb1e476068b494f8592a715a9a5255ce5cc1a33d05ffafc32bc921450',
                                                  'transition': '0bd57c926ef603686161ebdc9299cbd3c03e5eef80b96bcbf63490a69c6dd05a'},
 'stale_before_goal_source_order_proof': True,
 'suffix_container_frozen_dataclasses_source_proof': True}

EXPECTED_CASE_PROOFS = [{'N': 4,
  'captured_actual_states_and_query_terms': 116,
  'captured_infinite_children': 0,
  'complete_key_set_and_per_key_cost_exact': True,
  'first_popped_physical_goal_C_d_minimum': True,
  'inherited_F_U_cost_proofs_not_rerun': True,
  'literal_full_keys': 24,
  'literal_quantized_minimum': 715,
  'name': 'N4_single_assigned_repeats',
  'valid_literal_keys': 18},
 {'N': 4,
  'captured_actual_states_and_query_terms': 119,
  'captured_infinite_children': 0,
  'complete_key_set_and_per_key_cost_exact': True,
  'first_popped_physical_goal_C_d_minimum': True,
  'inherited_F_U_cost_proofs_not_rerun': True,
  'literal_full_keys': 24,
  'literal_quantized_minimum': 939,
  'name': 'N4_independent_resets_multiple_heads',
  'valid_literal_keys': 12},
 {'N': 5,
  'captured_actual_states_and_query_terms': 122,
  'captured_infinite_children': 0,
  'complete_key_set_and_per_key_cost_exact': True,
  'first_popped_physical_goal_C_d_minimum': True,
  'inherited_F_U_cost_proofs_not_rerun': True,
  'literal_full_keys': 120,
  'literal_quantized_minimum': 1330,
  'name': 'N5_copied_prefix_unequal_progress',
  'valid_literal_keys': 72},
 {'N': 4,
  'captured_actual_states_and_query_terms': 37,
  'captured_infinite_children': 0,
  'complete_key_set_and_per_key_cost_exact': True,
  'first_popped_physical_goal_C_d_minimum': True,
  'inherited_F_U_cost_proofs_not_rerun': True,
  'literal_full_keys': 24,
  'literal_quantized_minimum': 66,
  'name': 'N4_unseen_terminal_label_permutations',
  'valid_literal_keys': 18},
 {'N': 4,
  'captured_actual_states_and_query_terms': 2,
  'captured_infinite_children': 0,
  'complete_key_set_and_per_key_cost_exact': True,
  'first_popped_physical_goal_C_d_minimum': False,
  'inherited_F_U_cost_proofs_not_rerun': True,
  'literal_full_keys': 24,
  'literal_quantized_minimum': None,
  'name': 'N4_immediate_repeat_hard_empty',
  'valid_literal_keys': 0}]

EXPECTED_BOUNDED_PROOFS = [{'cap': 0,
  'captured_states': 2,
  'case_index': 3,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': False,
  'queued_goal_count_is_captured_telemetry': 0,
  'status': 'unknown',
  'stop_reason': 'generated_child_limit_mid_observed_parent',
  'whole_heap_not_reconstructed': True},
 {'cap': 1,
  'captured_states': 4,
  'case_index': 3,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': False,
  'queued_goal_count_is_captured_telemetry': 0,
  'status': 'unknown',
  'stop_reason': 'generated_child_limit_mid_observed_parent',
  'whole_heap_not_reconstructed': True},
 {'cap': 3,
  'captured_states': 9,
  'case_index': 3,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': False,
  'queued_goal_count_is_captured_telemetry': 0,
  'status': 'unknown',
  'stop_reason': 'generated_child_limit_mid_terminal_parent',
  'whole_heap_not_reconstructed': True},
 {'cap': 4,
  'captured_states': 9,
  'case_index': 3,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': False,
  'queued_goal_count_is_captured_telemetry': 1,
  'status': 'unknown',
  'stop_reason': 'generated_child_limit_mid_terminal_parent',
  'whole_heap_not_reconstructed': True},
 {'cap': 8,
  'captured_states': 9,
  'case_index': 3,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': False,
  'queued_goal_count_is_captured_telemetry': 5,
  'status': 'unknown',
  'stop_reason': 'generated_child_limit_mid_terminal_parent',
  'whole_heap_not_reconstructed': True},
 {'cap': 9,
  'captured_states': 10,
  'case_index': 3,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': False,
  'queued_goal_count_is_captured_telemetry': 5,
  'status': 'sat',
  'stop_reason': 'first_complete_quantized_goal_popped',
  'whole_heap_not_reconstructed': True},
 {'cap': 0,
  'captured_states': 1,
  'case_index': 4,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': True,
  'queued_goal_count_is_captured_telemetry': 0,
  'status': 'unsat',
  'stop_reason': 'initial_suffix_bound_infeasible',
  'whole_heap_not_reconstructed': True},
 {'cap': 5,
  'captured_states': 1,
  'case_index': 4,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': True,
  'queued_goal_count_is_captured_telemetry': 0,
  'status': 'unsat',
  'stop_reason': 'initial_suffix_bound_infeasible',
  'whole_heap_not_reconstructed': True},
 {'cap': 6,
  'captured_states': 1,
  'case_index': 4,
  'necessary_bound_root_infeasibility_distinct_from_capped_traversal': True,
  'queued_goal_count_is_captured_telemetry': 0,
  'status': 'unsat',
  'stop_reason': 'initial_suffix_bound_infeasible',
  'whole_heap_not_reconstructed': True}]

EXPECTED_SYNTHETIC_PROOF = {'captured_states': 27,
 'runtime_stale_goal_activation_proved': False,
 'same_identity_g_offsets_only': True,
 'stale_goal_rejection_source_order_only': True,
 'stale_prefix_count_captured': 1,
 'synthetic_goal_costs_equal_physical_cost_plus7': True,
 'synthetic_goals_not_claimed_to_have_true_plaintext_C_d': True}

EXPECTED_AUDIT_SCOPE = {'all_captured_actual_query_terms_reconstructed': True,
 'all_nine_Eye_messages_solved': False,
 'full_model_public83_count_raw_private_ninth_read': False,
 'full_uncaptured_heap_operator_counters_or_time_reconstructed': False,
 'model_F_U_rows_regenerated_or_old_kernel_suite_rerun': False,
 'native_DLL_or_ABI_executed': False,
 'new_small_fullkey_oracle_independent': True,
 'owner_import_constructor_or_heap_replay': False,
 'physical83_or_language_recovery_gate_passed': False,
 'runtime_immutability_rejections_captured_metadata_only': True,
 'runtime_stale_goal_activation_proved': False}

EXPECTED_SAVED_PROOF = {'C_d_minima': [715, 939, 1330, 66, None],
 'C_d_only_not_true_MAP': True,
 'bounded_cases': 9,
 'independent_audit_sha256': 'fbef3b38ef6846e59dae8379832ae75ab30c949d0d07c9c0501513c363e064d0',
 'independent_saved_output_proof_only': True,
 'inherited_kernel_audit_sha256': 'e9491b108eb38467749bfa0b076275c6af4823fefa542bbf51c269d264cb1c23',
 'literal_keys': 216,
 'numerical_result_sha256': '445583bd7ff82a1d3668d960613e962331e16fd07976e84f85417c5667b5ff11',
 'physical_cap_captures': 46,
 'physical_fullcase_captures': 396,
 'producer_terminal_chunk_id_captured': '185aed',
 'producer_terminal_exit_code_captured': 0,
 'producer_wall_time_seconds_captured_telemetry': 0.5094172,
 'synthetic_bookkeeping_captures': 27,
 'valid_counts': [18, 12, 72, 18, 0],
 'whole_heap_uncaptured_counts_runtime_or_mutation_proof': False}

BINARY_NAMES = {
    'scratch/language_suffix_native_build/producer.obj',
    'scratch/language_suffix_native_build/producer.dll',
    'scratch/language_suffix_native_build/checker.obj',
    'scratch/language_suffix_native_build/checker.dll',
}
OPAQUE_LOCAL_JSON = {STEM+'_controls.json'}
FORBIDDEN_CLAIMS = [
    'owner_engine_auditor_or_old_validator_imported_or_executed_by_default',
    'numerical_cost_F_U_word_key_deck_bound_heap_or_control_proof_replayed_by_default',
    'native_binary_written_loaded_compiled_or_ABI_called_by_default',
    'full_uncaptured_heap_counters_runtime_or_mutation_proof_replayed_by_default',
    'true_rational_MAP_old_float_order_unique_key_or_lex_tie_proved',
    'runtime_stale_goal_activation_proved',
    'fullsize_table_compiler_physical83_or_search_executed',
    'historical_random_Q_recovery_gate_passed','language_conditioned_recovery_gate_passed',
    'actual_Eye_key_or_plaintext_recovered','new_blind_calibration_fixture',
    'private_public83_raw_count_fulltable_or_ninth_live_read',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def assert_digest(value):
    assert type(value) is str and len(value) == 64
    assert all(c in '0123456789abcdef' for c in value)


def decode_member(name,item):
    path = PurePosixPath(name)
    assert name.startswith('scratch/') and str(path) == name
    assert not path.is_absolute() and '..' not in path.parts and '\\' not in name
    assert name != 'scratch/finnish_language_fixture_private.json'
    binary = name in BINARY_NAMES
    field = 'base64_exact_contents' if binary else 'utf8_exact_contents'
    assert set(item) == {'sha256','byte_length',field}
    assert_digest(item['sha256'])
    assert type(item['byte_length']) is int and item['byte_length'] >= 0 and type(item[field]) is str
    if binary:
        raw = base64.b64decode(item[field],validate=True)
        assert base64.b64encode(raw).decode('ascii') == item[field]
    else:
        raw = item[field].encode('utf-8')
        if name.endswith('.py'): ast.parse(item[field],filename=name)
    assert len(raw) == item['byte_length'] and sha(raw) == item['sha256'],name
    return raw


def check_map(mapping,members,hash_only):
    assert type(mapping) is dict
    for name,value in mapping.items():
        assert_digest(value)
        assert value == (members[name]['sha256'] if name in members else hash_only[name]),name


def check_stage(members,d):
    recipe,review,frozen,admission,started,terminal,audit = [d[STEM+suffix+'.json'] for suffix in
        ['_recipe','_root_review','_independent_frozen','_run_admission','_controls_started','_root_terminal','_independent']]
    plan = d[STEM+'_recipe_draft.json']
    scope_path = 'scratch/language_suffix_bestfirst_root_preparation_scope.json'
    scope = d[scope_path]
    scope_sha = members[scope_path]['sha256']
    assert review['status'].startswith('PASS') and review['metadata_freeze_admitted'] is True
    assert review['numerical_control_or_search_admitted_by_this_review'] is False
    assert review['native_fullsize_old_suite_private_raw_ninth_work_admitted'] is False
    assert recipe['status'].startswith('FROZEN') and recipe['schema'] == 'suffix-bestfirst-tiny-recipe-v1'
    assert recipe['plan'] == plan and recipe['saved_numeric_payloads_only_byte_hashed'] is True
    assert recipe['physical_or_native_or_fullsize_execution_admitted_by_freeze'] is False
    assert plan['schema'] == 'suffix-bestfirst-tiny-source-plan-v1'
    assert plan['generated_child_default_limit'] == 100000 and plan['capture_limit'] == 20
    assert plan['native_calls_F_generation_old_suite_replay'] is plan['numeric_input_parse_before_exclusive_STARTED'] is False
    assert plan['full_model_public83_count_raw_private_ninth_parse'] is plan['full_size_table_compile_or_search'] is False
    assert plan['true_rational_MAP_or_key_uniqueness_claim'] is False
    assert plan['physical_valid_key_counts'] == [18,12,72,18,0] and len(plan['cases']) == 5
    assert len(plan['bounded_controls']) == 9
    assert len(scope['fixed_evidence']) == 63
    assert review['bindings'] == {**scope['fixed_evidence'],
        **{name:members[name]['sha256'] for name in plan['source_cohort']},
        'scratch/language_suffix_bestfirst_source_peer_review.md':members['scratch/language_suffix_bestfirst_source_peer_review.md']['sha256']}
    assert len(review['bindings']) == 70
    assert review['peer_source_review_sha256'] == members['scratch/language_suffix_bestfirst_source_peer_review.md']['sha256']
    assert recipe['bindings'] == {**review['bindings'],STEM+'_root_review.json':members[STEM+'_root_review.json']['sha256']}
    assert len(recipe['bindings']) == 71
    assert frozen['status'].startswith('FROZEN') and admission['status'].startswith('ADMITTED')
    assert all(obj['bindings'] == recipe['bindings'] for obj in [frozen,admission,started])
    assert admission['tiny_physical_suffix_controls_only'] is True
    assert admission['native_load_DP_or_old_suite_replay_admitted'] is admission['full_model_public83_count_raw_private_ninth_parse_admitted'] is False
    assert started['status'].startswith('STARTED') and started['schema'] == 'suffix-bestfirst-tiny-started-v1'
    assert started['no_native_DP_old_suite_or_fullsize_work'] is True
    assert all(obj['preparation_scope_sha256'] == scope_sha for obj in [review,recipe,started])
    recipe_sha = members[STEM+'_recipe.json']['sha256']
    assert all(obj['recipe_sha256'] == recipe_sha for obj in [frozen,admission,started,terminal,audit])
    frozen_sha = members[STEM+'_independent_frozen.json']['sha256']
    assert all(obj['independent_frozen_sha256'] == frozen_sha for obj in [admission,started,terminal,audit])
    assert frozen['audit_source_sha256'] == frozen['independent_source_sha256'] == audit['audit_source_sha256'] == audit['independent_source_sha256'] == members[STEM+'_independent.py']['sha256']
    assert frozen['source_AST_review'] == audit['source_AST_review'] == EXPECTED_SOURCE_AST_PROOF
    assert frozen['kernel_cell_proof_inherited_not_rerun'] is True
    assert frozen['scope'] == {'numerical_inputs_parsed':False,
        'owner_import_constructor_heap_native_DLL_DP_or_literal_enumeration_executed':False,'source_or_metadata_only':True}
    assert terminal['terminal_exit_code'] == 0 and terminal['terminal_chunk_id'] == '185aed'
    assert terminal['unified_session_id'] is None and terminal['fullsize_native_old_suite_or_Eye_work'] is False
    assert terminal['status'] == 'COMPLETED sole tiny suffix BestFirst controls terminal'
    elapsed = terminal['captured_wall_time_seconds']
    assert type(elapsed) in (int,float) and math.isfinite(elapsed) and elapsed == 0.5094172
    assert all(obj['root_review_sha256'] == members[STEM+'_root_review.json']['sha256'] for obj in [admission,terminal])
    assert started['run_admission_sha256'] == terminal['run_admission_sha256'] == members[STEM+'_run_admission.json']['sha256']
    assert terminal['started_sha256'] == audit['started_sha256'] == members[STEM+'_controls_started.json']['sha256']
    assert terminal['result_sha256'] == audit['result_sha256'] == members[STEM+'_controls.json']['sha256']
    assert audit['root_terminal_sha256'] == members[STEM+'_root_terminal.json']['sha256']
    assert audit['bindings'] == {**recipe['bindings'],
        **{STEM+suffix+'.json':members[STEM+suffix+'.json']['sha256'] for suffix in
           ['_recipe','_independent_frozen','_run_admission','_controls_started','_controls','_root_terminal']}}
    assert len(audit['bindings']) == 77
    assert audit['status'] == 'PASS independent fixed tiny physical suffix-bestfirst saved-record proof'
    assert audit['literal_complete_keys'] == 216
    assert audit['case_proofs'] == EXPECTED_CASE_PROOFS and audit['bounded_proofs'] == EXPECTED_BOUNDED_PROOFS
    assert audit['synthetic_bookkeeping_proof'] == EXPECTED_SYNTHETIC_PROOF
    assert audit['scope'] == EXPECTED_AUDIT_SCOPE
    assert audit['finite_aggregate_at_cell_sentinel_distinct_from_no_path'] is True
    assert audit['synthetic_outside_Q_proof']['synthetic_direct_assignment_not_a_processed_prefix'] is True
    assert audit['synthetic_outside_Q_proof']['necessary_bound_infinite'] is True
    assert audit['synthetic_outside_Q_proof']['hypothetical_query_did_not_emit_or_assign_further'] is True
    assert audit['synthetic_outside_Q_proof']['valid_literal_extensions'] == 0
    assert audit['inherited_kernel_audit_sha256'] == members['scratch/finnish_language_suffix_kernel_independent.json']['sha256']
    return EXPECTED_SAVED_PROOF


def replay():
    if not __debug__: raise AssertionError('Optimized Python is forbidden for archive validation.')
    assert ARCHIVE_SHA is not None,'ROOT REVIEW PENDING: own archive is not built/pinned.'
    assert_digest(ARCHIVE_SHA)
    raw = (ROOT/ARCHIVE_PATH).read_bytes()
    assert sha(raw) == ARCHIVE_SHA
    archive = json.loads(raw)
    assert archive['schema'] == SCHEMA and archive['validation_role'] == ROLE
    assert archive['dependencies'] == DEPENDENCIES
    priors = []
    for descriptor in DEPENDENCIES:
        old_raw = (ROOT/descriptor['path']).read_bytes()
        assert sha(old_raw) == descriptor['sha256']
        prior = json.loads(old_raw)
        assert prior['frozen_member_count'] == len(prior['frozen_members']) == descriptor['frozen_member_count']
        priors.append(prior)
    old40,old39,old37,old38 = priors
    assert old40['schema'] == 'adjacent_language_suffix_kernel_optional_archive_v1'
    assert old39['schema'] == 'adjacent_language_bestfirst_optional_archive_v1'
    assert old37['schema'] == 'adjacent_language_optional_archive_v1'
    assert old38['schema'] == 'adjacent_language_block_optional_archive_v1'
    assert old40['dependencies'] == DEPENDENCIES[1:]
    assert old39['dependencies'] == DEPENDENCIES[2:] and old38['dependency'] == DEPENDENCIES[2]
    local = archive['frozen_members']
    assert archive['frozen_member_count'] == len(local) == len(LOCAL_SHA) == 18
    assert list(local) == sorted(LOCAL_SHA)
    assert len(FIXED_EVIDENCE) == 78 and len(INHERITED_SELECTED_SHA) == 63
    members,seen = dict(local),set(local)
    hash_only = {}
    for prior in priors:
        assert not seen&set(prior['frozen_members'])
        seen.update(prior['frozen_members']);members.update(prior['frozen_members'])
        for name,value in prior['binding_only_snapshot_hashes'].items():
            assert name not in hash_only or hash_only[name] == value
            hash_only[name] = value
    assert len(members) == 188 and not set(LOCAL_SHA)&set(INHERITED_SELECTED_SHA)
    hash_only.update({item['path']:item['sha256'] for item in DEPENDENCIES})
    assert archive['binding_only_snapshot_hashes'] == dict(sorted(hash_only.items()))
    assert archive['fixed_evidence'] == FIXED_EVIDENCE and archive['inherited_selected_bindings'] == INHERITED_SELECTED_SHA
    for name,value in {**LOCAL_SHA,**INHERITED_SELECTED_SHA}.items():
        assert members[name]['sha256'] == value,name
    d = {}
    for name,item in members.items():
        member_raw = decode_member(name,item)
        if name in local and name.endswith('.json') and name not in OPAQUE_LOCAL_JSON:
            d[name] = json.loads(member_raw)
    assert all('utf8_exact_contents' in item for item in local.values())
    for record in d.values():
        for key in ('bindings','fixed_evidence'):
            if key in record: check_map(record[key],members,hash_only)
    proof = check_stage(members,d)
    assert archive['saved_tiny_physical_proof'] == proof
    assert archive['captured_inherited_summaries'] == {'optional40':old40['saved_tiny_kernel_proof'],
        'optional39':old39['captured_trial_summary'],'optional37':old37['summary'],'optional38':old38['summary']}
    assert archive['inherited_omitted_draft_commitments'] == old40['omitted_draft_commitments']
    assert archive['private_evidence_policy'] == 'inherited commitments only; no private or raw payload'
    assert archive['all_nine_Eye_messages_unsolved'] is True
    assert all(archive[field] is False for field in FORBIDDEN_CLAIMS)
    return {'status':'PASS exact archive/source/config/provenance; tiny physical and numerical proofs remain saved',
        'archive_sha256':ARCHIVE_SHA,'default_data_reads':5,'local_exact_byte_members':18,
        'inherited_exact_byte_members':170,'resolved_exact_byte_members':188,
        'inherited_selected_members':63,'saved_tiny_physical_proof':proof,
        'inherited_native_bytes_integrity_only':True,'all_inherited_JSON_and_new_controls_body_opaque':True,
        'owner_native_numerical_or_physical_proof_executed':False,
        'private_public83_raw_count_fulltable_or_ninth_live_read':False,'all_nine_Eye_messages_unsolved':True}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
