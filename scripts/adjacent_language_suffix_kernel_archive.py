"""SOURCE DRAFT: exact archive provenance only; no native/numerical replay.

Own archive pin is deliberately unfilled. Future default reads exactly four
archives, checks exact text/binary bytes, Python AST syntax and small metadata.
Captured source, DLL/object bytes and numerical payloads are never executed.
"""
import ast
import base64
import hashlib
import json
import math
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_PATH = 'results/adjacent_language_suffix_kernel_attempt.json'
ARCHIVE_SHA = '1e75d691dada9c5ed73b232440fe07a10e2b25ed0c0fc02995bbcdfdfecfc0ea'
SCHEMA = 'adjacent_language_suffix_kernel_optional_archive_v1'
ROLE = 'byte/source/config/native-payload/provenance validation; numerical proofs remain saved'
STEM = 'scratch/finnish_language_suffix_kernel'
DEPENDENCIES = [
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

LOCAL_SHA = {'scratch/finnish_language_suffix_kernel.c': '21b66a9b4790c839083d4483dfc558b977ffa1291d97c97194f84efef23e90b2',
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
 'scratch/language_suffix_kernel_archive_design.md': '77311c73dd94dc310de7bdcf7e95ffabbf0be13e1943f076c8a6df440ead5fe8',
 'scratch/language_suffix_kernel_archive_root_preparation_scope.json': 'e8293a375da63711c3772d69194ee2b31ee74dccf8df96b5d8873aad975b5089',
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

INHERITED_SELECTED_SHA = {'scratch/finnish_language_bestfirst.py': '671b363e5c32e818267bc39779a058d979a22352c043470b2a2e893a3f1927e5',
 'scratch/finnish_language_bestfirst_controls.json': '9e5d1e69a435f2d1eee0709f0cbe4035490990a68f75a12089d19b9dd013455e',
 'scratch/finnish_language_bestfirst_independent.json': '8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa',
 'scratch/finnish_language_bestfirst_recipe_draft.json': 'a00ac933427dbb78a935950162f9a4c0c61a460bab3b30c1f72bf33825da6c3a',
 'scratch/finnish_language_bound.py': '1dcaae420778a66459567f624b670eed47d317367e89b283bb56723f69ae4f33',
 'scratch/finnish_language_bound_independent.json': 'ffacaa7182641f7fa64b102aacc5bb427ada26f1b3663cbc5ea61cb5a7ccc4b6',
 'scratch/finnish_language_bound_model_independent.json': 'e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3',
 'scratch/finnish_language_bound_recipe.json': '8a1704c81ea95cd1f19f5618cd2931c91f0263b7ff1d73dfb8c1e3a7b9884966'}

EXPECTED_BUILD_CONFIGURATION = {'backends': {'checker': {'exports': ['noita_suffix_checker_abi_v1',
                                      'noita_suffix_check_row_v1',
                                      'noita_suffix_check_terminal_v1'],
                          'source': 'scratch/finnish_language_suffix_kernel_independent.c'},
              'producer': {'exports': ['noita_suffix_abi_v1', 'noita_suffix_row_v1'],
                           'source': 'scratch/finnish_language_suffix_kernel.c'}},
 'command_timeout_seconds': 60,
 'compiler_flags': ['--no-default-config',
                    '--target=x86_64-pc-windows-msvc',
                    '-std=c11',
                    '-O3',
                    '-ffreestanding',
                    '-fno-builtin',
                    '-fno-stack-protector',
                    '-fdeclspec',
                    '-fno-lto',
                    '-c'],
 'expected_entry_point': 0,
 'expected_imports': [],
 'expected_machine': 'x64',
 'expected_tls_directory': [0, 0],
 'expected_undefined_object_symbols': [],
 'linker_flags': ['/dll', '/noentry', '/nodefaultlib', '/lldignoreenv', '/noimplib', '/machine:x64'],
 'nm_flags': ['--undefined-only', '--format=just-symbols'],
 'no_Dll_load_ABI_or_numerical_action': True,
 'output_directory': 'scratch/language_suffix_native_build',
 'readobj_flags': ['--file-header', '--coff-imports', '--coff-exports', '--coff-tls-directory'],
 'removed_environment_names': ['CCC_OVERRIDE_OPTIONS', 'CL', '_CL_', 'CFLAGS', 'CXXFLAGS', 'LDFLAGS'],
 'source_kind': 'header-free C11',
 'tiny_only': True,
 'tools': {'clang': {'path': 'C:/Program Files/LLVM/bin/clang.exe',
                     'sha256': '812f6a0e80a5541108c0f4ae31121bcd5b692707041ac83a86e595f4729f5c8a',
                     'version_fragment': 'clang version 21.1.8'},
           'linker': {'path': 'C:/Program Files/LLVM/bin/lld-link.exe',
                      'sha256': '89c1209acd8d69b83d7c1a95173c59f036890de4cce713b508270ec4ac71c795',
                      'version_fragment': 'LLD 21.1.8'},
           'nm': {'path': 'C:/Program Files/LLVM/bin/llvm-nm.exe',
                  'sha256': '9cf35cdc95dcbfdbc7b634799651cbb2ecf858950474ed05312f0abb5fc7fe15',
                  'version_fragment': 'LLVM version 21.1.8'},
           'readobj': {'path': 'C:/Program Files/LLVM/bin/llvm-readobj.exe',
                       'sha256': 'c41504330830f6e10aa2909638adea0fd848953597eb6544441b391960d44ddf',
                       'version_fragment': 'LLVM version 21.1.8'}}}

EXPECTED_CASE_PROOFS = [{'N': 4,
  'all_saved_F_cells_literal_minimum_exact': 648,
  'all_saved_unrestricted_cells_exact': 162,
  'histories': 18,
  'literal_full_keys': 24,
  'literal_prefix_states_exact': 162,
  'marked_deck_word_trials': 39364,
  'name': 'N4_single_assigned_repeats',
  'valid_full_keys': 18},
 {'N': 4,
  'all_saved_F_cells_literal_minimum_exact': 1008,
  'all_saved_unrestricted_cells_exact': 144,
  'histories': 18,
  'literal_full_keys': 24,
  'literal_prefix_states_exact': 156,
  'marked_deck_word_trials': 14576,
  'name': 'N4_independent_resets_multiple_heads',
  'valid_full_keys': 12},
 {'N': 5,
  'all_saved_F_cells_literal_minimum_exact': 2210,
  'all_saved_unrestricted_cells_exact': 208,
  'histories': 26,
  'literal_full_keys': 120,
  'literal_prefix_states_exact': 864,
  'marked_deck_word_trials': 111355,
  'name': 'N5_copied_prefix_unequal_progress',
  'valid_full_keys': 72},
 {'N': 4,
  'all_saved_F_cells_literal_minimum_exact': 144,
  'all_saved_unrestricted_cells_exact': 36,
  'histories': 18,
  'literal_full_keys': 24,
  'literal_prefix_states_exact': 36,
  'marked_deck_word_trials': 16,
  'name': 'N4_unseen_terminal_label_permutations',
  'valid_full_keys': 18},
 {'N': 4,
  'all_saved_F_cells_literal_minimum_exact': 216,
  'all_saved_unrestricted_cells_exact': 54,
  'histories': 18,
  'literal_full_keys': 24,
  'literal_prefix_states_exact': 0,
  'marked_deck_word_trials': 52,
  'name': 'N4_immediate_repeat_hard_empty',
  'valid_full_keys': 0}]

EXPECTED_SAVED_COUNTS = {'all_saved_F_cells_literal_minimum_exact': 4226,
 'fixed_extra_rows_all_cells_exact': 8,
 'independent_checker_calls': 58,
 'literal_prefix_states_exact': 1218,
 'marked_deck_word_trials': 165363,
 'physical_action_basis_maps': 696,
 'rank1_micro_rows_all_cells_exact': 4}

EXPECTED_AUDIT_SCOPE = {'all216_literal_keys_and_validkey_prefix_bound_proofs_independent': True,
 'all_nine_eye_messages_solved': False,
 'all_saved_recurrence_cells_and_success_counters_checked_from_saved_next': True,
 'all_saved_tiny_F_cells_checked_by_literal_complete_word_minima': True,
 'full_model_table_public83_count_raw_private_ninth_read': False,
 'fullsize_capacity_or_language_recovery_gate_passed': False,
 'heap_or_search_or_bestfirst_runtime_replayed': False,
 'historical_random_Q_gate_passed': False,
 'independent_C_checker_loaded_only_after_control_terminal': True,
 'old_control_payload_parsed_or_old_suite_rerun': False,
 'producer_C_DLL_or_Python_owner_imported_or_rerun': False,
 'wrapper_badinput_runtime_rejections_captured_metadata_not_rerun': True}

EXPECTED_PROOF_SUMMARY = {'fullsize_table_or_physical_heap_integration_or_recovery_proved': False,
 'independent_checker_calls': 58,
 'literal_full_keys': 216,
 'literal_prefix_states': 1218,
 'native_expected_overflow_rows': 1,
 'native_success_rows': 49,
 'saved_F_cells': 4226,
 'saved_audit_sha256': 'e9491b108eb38467749bfa0b076275c6af4823fefa542bbf51c269d264cb1c23',
 'saved_build_manifest_sha256': '94d50576574d9a48f9e26195e733e09b3b5a0aca2b33440e2a62959e3bfc40ff',
 'saved_controls_sha256': 'f8a1bf0a659a0d2643344b409edfd83d3935e47aa4fc80cfaa8b6906eea92b4b',
 'valid_key_counts': [18, 12, 72, 18, 0],
 'word_key_row_counter_or_prefix_proof_replayed_by_default': False}

OMITTED_DRAFT_COMMITMENTS = {'exact_bytes_preserved': False,
 'final_rejected_and_successful_cohorts_exact': True,
 'provisional_preplan_sha256': 'eb712a5945cb4635b68064a41ecd6b7fc57f9b161c36e6e2479a85f5280caa4e',
 'terminal_labels_are_captured_metadata': True,
 'transient_independent_python_draft_sha256': 'dfd6746c7abe92f9d889dcfabb112b6a61c9c132bce2e802930b13f4b447be03'}

BINARY_NAMES = {
    'scratch/language_suffix_native_build/producer.obj',
    'scratch/language_suffix_native_build/producer.dll',
    'scratch/language_suffix_native_build/checker.obj',
    'scratch/language_suffix_native_build/checker.dll',
}
OPAQUE_LOCAL_JSON = {STEM+'_controls.json'}
HISTORICAL_NAMES = {
    STEM+'_preflight_original_build_preplan.json',
    STEM+'_preflight_original_root_review.json',
    STEM+'_preflight_original_root_admission.json',
}
FORBIDDEN_CLAIMS = [
    'numerical_rows_words_keys_or_bounds_replayed_by_default',
    'native_DLL_loaded_or_ABI_called_by_default',
    'native_compiler_or_owner_source_executed_by_default',
    'binary_payload_written_or_machine_code_equivalence_proved_by_default',
    'fullsize_suffix_table_compiled_or_physical_search_executed',
    'language_conditioned_recovery_gate_passed',
    'historical_random_Q_recovery_gate_passed',
    'actual_Eye_key_or_plaintext_recovered',
    'new_blind_calibration_fixture',
    'private_public83_raw_count_fulltable_or_ninth_live_read',
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def assert_digest(value):
    assert type(value) is str and len(value) == 64
    assert all(c in '0123456789abcdef' for c in value)


def safe_name(name):
    path = PurePosixPath(name)
    assert name.startswith('scratch/') and str(path) == name
    assert not path.is_absolute() and '..' not in path.parts and '\\' not in name
    assert name not in {'scratch/finnish_language_fixture_private.json','data/raw/gutenberg_45046_finnish.txt'}


def decode_member(name, item, binary=False):
    safe_name(name)
    payload = 'base64_exact_contents' if binary else 'utf8_exact_contents'
    assert set(item) == {'sha256','byte_length',payload}
    assert_digest(item['sha256'])
    assert type(item['byte_length']) is int and item['byte_length'] >= 0
    assert type(item[payload]) is str
    if binary:
        raw = base64.b64decode(item[payload],validate=True)
        assert base64.b64encode(raw).decode('ascii') == item[payload]
    else:
        raw = item[payload].encode('utf-8')
        if name.endswith('.py'):
            ast.parse(item[payload],filename=name)
    assert len(raw) == item['byte_length'] and sha(raw) == item['sha256'],name
    return raw


def check_map(mapping, members, hash_only, historical_aliases=None):
    assert type(mapping) is dict
    for name,value in mapping.items():
        assert_digest(value)
        if historical_aliases and (name,value) in historical_aliases:
            assert members[historical_aliases[name,value]]['sha256'] == value
        elif name in members:
            assert members[name]['sha256'] == value,name
        else:
            assert name in hash_only and hash_only[name] == value,name


def check_metadata_maps(value, members, hash_only, aliases=None):
    fields = {'bindings','source_bindings','fixed_evidence','peer_bindings',
              'preserved_preflight_original_bindings','source_control_cohort_bindings'}
    for key,item in value.items():
        if key in fields:
            check_map(item,members,hash_only,aliases)


def check_preflight(members, d):
    receipt = d[STEM+'_build_preflight_rejection.json']
    assert receipt['status'] == 'REJECTED preflight before BUILD_STARTED; no compiler command or output'
    assert receipt['terminal_exit_code'] == 1 and receipt['terminal_chunk'] == 'f048a6'
    assert receipt['compiler_linker_inspection_DLL_ABI_DP_or_numerical_execution'] is False
    assert receipt['other_three_tool_hashes_match'] is True
    assert receipt['metadata_correction_requires_fresh_source_review_admission'] is True
    assert receipt['absent_paths'] == [STEM+'_build_started.json',STEM+'_build_manifest.json',
                                      'scratch/language_suffix_native_build']
    assert len(receipt['preserved_originals']) == 5
    aliases = {}
    for row in receipt['preserved_originals']:
        assert row['mode'] in {'copy','move'}
        assert members[row['preserved_path']]['sha256'] == row['sha256']
        aliases[row['original_path'],row['sha256']] = row['preserved_path']
    old = receipt['declared_readobj_sha256']
    new = receipt['actual_readobj_sha256']
    assert len(old) == 65 and all(c in '0123456789abcdef' for c in old)
    assert_digest(new)
    old_builder = members[STEM+'_preflight_original_build.py']['utf8_exact_contents']
    current_builder = members[STEM+'_build.py']['utf8_exact_contents']
    assert old_builder.count(old) == 1 and current_builder == old_builder.replace(old,new)
    old_plan = members[STEM+'_preflight_original_build_preplan.json']['utf8_exact_contents']
    current_plan = members[STEM+'_build_preplan.json']['utf8_exact_contents']
    assert current_plan == old_plan.replace(old,new).replace(
        members[STEM+'_preflight_original_build.py']['sha256'],members[STEM+'_build.py']['sha256'])
    assert d[STEM+'_preflight_original_build_preplan.json']['configuration']['tools']['readobj']['sha256'] == old
    assert d[STEM+'_build_preplan.json']['configuration']['tools']['readobj']['sha256'] == new
    original_plan = d[STEM+'_preflight_original_build_preplan.json']
    original_review = d[STEM+'_preflight_original_root_review.json']
    original_admission = d[STEM+'_preflight_original_root_admission.json']
    original_cohort = original_plan['source_bindings']
    assert len(original_cohort) == 6
    assert original_review['source_bindings'] == original_admission['source_bindings'] == original_cohort
    assert original_review['configuration'] == original_admission['configuration'] == original_plan['configuration']
    preserved_plan_sha = members[STEM+'_preflight_original_build_preplan.json']['sha256']
    assert original_review['preplan_sha256'] == original_admission['preplan_sha256'] == preserved_plan_sha
    assert original_admission['root_review_sha256'] == members[STEM+'_preflight_original_root_review.json']['sha256']
    assert original_review['root_helper_sha256'] == members['scratch/prepare_suffix_kernel_preflight_original_build_admission.py']['sha256']
    assert original_review['prior_preplan_reviewed_sha256'] == d[STEM+'_build_root_review.json']['prior_preplan_reviewed_sha256'] == OMITTED_DRAFT_COMMITMENTS['provisional_preplan_sha256']
    return aliases


def check_build(members, d):
    preplan,review,admission,started,manifest,terminal = [d[STEM+suffix+'.json'] for suffix in
        ['_build_preplan','_build_root_review','_build_root_admission','_build_started','_build_manifest','_build_root_terminal']]
    assert review['status'].startswith('PASS') and admission['status'].startswith('ADMITTED')
    assert manifest['status'] == 'PASS inspected native backends; no DLL loaded'
    assert manifest['stage'] == 'tiny_suffix_kernel_backend_build_v1' and manifest['failure'] is None
    config = preplan['configuration']
    assert config == EXPECTED_BUILD_CONFIGURATION
    assert all(obj['configuration'] == config for obj in [review,admission,started,manifest])
    cohort = preplan['source_bindings']
    assert len(cohort) == 6 and all(obj['source_bindings'] == cohort for obj in [review,admission,started,manifest])
    assert all(obj['preplan_sha256'] == members[STEM+'_build_preplan.json']['sha256'] for obj in [review,admission,started,manifest])
    assert admission['root_review_sha256'] == members[STEM+'_build_root_review.json']['sha256']
    assert started['admission_sha256'] == manifest['admission_sha256'] == members[STEM+'_build_root_admission.json']['sha256']
    assert manifest['started_sha256'] == terminal['started_sha256'] == members[STEM+'_build_started.json']['sha256']
    assert terminal['manifest_sha256'] == members[STEM+'_build_manifest.json']['sha256']
    assert terminal['root_admission_sha256'] == members[STEM+'_build_root_admission.json']['sha256']
    assert terminal['terminal_exit_code'] == 0 and terminal['terminal_chunk'] == '78bd3b'
    assert terminal['compiler_invocations'] == terminal['linker_invocations'] == 2
    assert terminal['command_count'] == len(manifest['commands']) == 12
    assert started['compiler_not_yet_invoked'] is True
    assert manifest['all_Dll_loads_or_ABI_calls'] is manifest['numerical_execution'] is False
    assert started['all_Dll_loads_or_ABI_calls'] is started['numerical_execution'] is False
    assert terminal['DLL_load_ABI_or_numerical_execution'] is False
    assert manifest['private_public_model_count_raw_ninth_parse'] is False
    rejection_sha = members[STEM+'_build_preflight_rejection.json']['sha256']
    assert terminal['preflight_rejection_preserved_sha256'] == review['preserved_preflight_rejection_sha256'] == rejection_sha
    assert review['tool_hashes_exact_64_lowercase_and_installed_bytes_checked'] is True
    assert review['root_helper_sha256'] == members['scratch/prepare_suffix_kernel_build_admission.py']['sha256']
    for tool in config['tools'].values():
        assert_digest(tool['sha256'])
    for kind,entry in manifest['backends'].items():
        assert kind in {'producer','checker'}
        assert entry['machine'] == 'x64' and entry['entry_point'] == 0
        for field in ['imports','undefined_object_symbols']:
            assert entry[field] == []
        for field in ['tls_directory','bound_import_directory','clr_directory','delay_import_directory']:
            assert entry[field] == [0,0]
        assert entry['exports'] == sorted(config['backends'][kind]['exports'])
        assert entry['PE_bytes_inspected_without_loading'] is True
        assert all(value is True for value in entry['inspection_checks'].values())
        assert members[entry['dll_path']]['sha256'] == entry['dll_sha256']
        assert members[entry['object_path']]['sha256'] == entry['object_sha256']
        for report in entry['inspection_reports']:
            assert members[report['path']]['sha256'] == report['sha256']
    assert set(manifest['backends']) == {'producer','checker'}
    for command in manifest['commands']:
        log_name = command['log_path']
        assert members[log_name]['sha256'] == command['log_sha256']
        assert d[log_name] == {key:value for key,value in command.items() if key not in {'log_path','log_sha256'}}
        assert command['returncode'] == 0 and command['shell'] is False
        elapsed = command['elapsed_seconds_captured_telemetry']
        assert type(elapsed) in (int,float) and math.isfinite(elapsed) and elapsed >= 0


def check_saved_kernel(members, d):
    recipe,review,admission,started,terminal,frozen,audit = [d[STEM+suffix+'.json'] for suffix in
        ['_recipe','_root_review','_run_admission','_controls_started','_root_terminal','_independent_frozen','_independent']]
    assert recipe['status'].startswith('FROZEN') and review['status'].startswith('PASS')
    assert admission['status'].startswith('ADMITTED') and frozen['status'].startswith('FROZEN')
    assert audit['status'] == 'PASS independent all-tiny-cell literal and saved-recurrence proof'
    recipe_sha = members[STEM+'_recipe.json']['sha256']
    assert all(obj['recipe_sha256'] == recipe_sha for obj in [admission,started,terminal,frozen,audit])
    assert recipe['root_review_sha256'] == members[STEM+'_root_review.json']['sha256']
    assert recipe['source_bindings'] == review['source_bindings'] and len(recipe['source_bindings']) == 24
    assert recipe['bindings'] == {**recipe['source_bindings'],
        STEM+'_root_review.json':members[STEM+'_root_review.json']['sha256'],
        STEM+'_build_manifest.json':members[STEM+'_build_manifest.json']['sha256']}
    assert len(recipe['bindings']) == 26 and recipe['bindings'] == started['bindings'] == admission['bindings']
    assert frozen['source_control_cohort_bindings'] == recipe['bindings']
    assert frozen['bindings'] == {**recipe['bindings'],STEM+'_recipe.json':recipe_sha}
    assert audit['bindings'] == {**frozen['bindings'],
        STEM+'_independent_frozen.json':members[STEM+'_independent_frozen.json']['sha256'],
        STEM+'_run_admission.json':members[STEM+'_run_admission.json']['sha256'],
        STEM+'_controls_started.json':members[STEM+'_controls_started.json']['sha256'],
        STEM+'_controls.json':members[STEM+'_controls.json']['sha256'],
        STEM+'_root_terminal.json':members[STEM+'_root_terminal.json']['sha256']}
    assert audit['audit_source_sha256'] == frozen['audit_source_sha256'] == members[STEM+'_independent.py']['sha256']
    assert audit['checker_source_sha256'] == frozen['checker_source_sha256'] == members[STEM+'_independent.c']['sha256']
    assert audit['result_sha256'] == terminal['result_sha256'] == members[STEM+'_controls.json']['sha256']
    assert audit['started_sha256'] == terminal['started_sha256'] == members[STEM+'_controls_started.json']['sha256']
    assert audit['root_terminal_sha256'] == members[STEM+'_root_terminal.json']['sha256']
    assert audit['auditor_frozen_sha256'] == admission['independent_frozen_sha256'] == terminal['independent_frozen_sha256'] == members[STEM+'_independent_frozen.json']['sha256']
    assert terminal['run_admission_sha256'] == members[STEM+'_run_admission.json']['sha256']
    assert terminal['terminal_exit_code'] == 0 and terminal['terminal_chunk'] == 'bdbbf7'
    assert terminal['captured_native_success_rows'] == 49 and terminal['captured_native_overflow_rows'] == 1
    assert terminal['independent_audit_not_yet_executed'] is True
    assert terminal['physical_search_or_fullsize_input_or_all_nine_solution'] is False
    assert recipe['no_physical_engine_or_full_input_work'] is recipe['old_control_payloads_byte_hash_only'] is True
    assert frozen['no_DLL_load_toy_construction_word_enumeration_DP_or_physical_search_at_freeze'] is True
    assert started['scope'] == {'admitted_sizes':[4,5],'full_model_public83_count_raw_private_ninth_parse':False,
                               'physical_engine_or_search':False,'tiny_kernel_only':True}
    assert audit['independent_case_checks'] == EXPECTED_CASE_PROOFS
    assert frozen['literal_key_total'] == audit['literal_full_keys_checked'] == 216
    assert frozen['valid_key_counts'] == [18,12,72,18,0]
    for field,value in EXPECTED_SAVED_COUNTS.items():
        assert audit[field] == value
    assert audit['scope'] == EXPECTED_AUDIT_SCOPE
    assert recipe['build_manifest_sha256'] == review['build_manifest_sha256'] == members[STEM+'_build_manifest.json']['sha256']
    return EXPECTED_PROOF_SUMMARY


def replay():
    assert ARCHIVE_SHA is not None,'ROOT REVIEW PENDING: own archive has not been built/pinned.'
    assert_digest(ARCHIVE_SHA)
    own_raw = (ROOT/ARCHIVE_PATH).read_bytes()
    assert sha(own_raw) == ARCHIVE_SHA
    archive = json.loads(own_raw)
    assert archive['schema'] == SCHEMA and archive['validation_role'] == ROLE
    assert archive['dependencies'] == DEPENDENCIES
    priors = []
    for descriptor in DEPENDENCIES:
        raw = (ROOT/descriptor['path']).read_bytes()
        assert sha(raw) == descriptor['sha256']
        prior = json.loads(raw)
        assert prior['frozen_member_count'] == len(prior['frozen_members']) == descriptor['frozen_member_count']
        priors.append(prior)
    old39,old37,old38 = priors
    assert old39['schema'] == 'adjacent_language_bestfirst_optional_archive_v1'
    assert old37['schema'] == 'adjacent_language_optional_archive_v1'
    assert old38['schema'] == 'adjacent_language_block_optional_archive_v1'
    assert old39['dependencies'] == DEPENDENCIES[1:]
    assert old38['dependency'] == DEPENDENCIES[1]
    local = archive['frozen_members']
    assert list(local) == sorted(LOCAL_SHA) and archive['frozen_member_count'] == len(local) == 57
    assert len(LOCAL_SHA) == 57 and len(INHERITED_SELECTED_SHA) == 8 and len(FIXED_EVIDENCE) == 63
    seen = set(local)
    members = dict(local)
    for prior in priors:
        assert not seen & set(prior['frozen_members'])
        seen.update(prior['frozen_members'])
        members.update(prior['frozen_members'])
    assert len(members) == 170
    assert archive['inherited_selected_bindings'] == INHERITED_SELECTED_SHA
    assert archive['fixed_evidence'] == FIXED_EVIDENCE
    for name,value in {**LOCAL_SHA,**INHERITED_SELECTED_SHA}.items():
        assert members[name]['sha256'] == value,name
    assert not set(LOCAL_SHA)&set(INHERITED_SELECTED_SHA)
    decoded = {}
    for name,item in members.items():
        raw = decode_member(name,item,name in BINARY_NAMES)
        # Every inherited JSON body, including models/controls, stays opaque.
        if name in local and name.endswith('.json') and name not in OPAQUE_LOCAL_JSON:
            decoded[name] = json.loads(raw)
    assert sum('base64_exact_contents' in item for item in local.values()) == 4
    hash_only = {}
    for prior in priors:
        for name,value in prior['binding_only_snapshot_hashes'].items():
            assert name not in hash_only or hash_only[name] == value
            hash_only[name] = value
    hash_only.update({item['path']:item['sha256'] for item in DEPENDENCIES})
    assert archive['binding_only_snapshot_hashes'] == dict(sorted(hash_only.items()))
    assert archive['captured_inherited_summaries'] == {
        'optional39':old39['captured_trial_summary'],'optional37':old37['summary'],'optional38':old38['summary']}
    aliases = check_preflight(members,decoded)
    for name,value in decoded.items():
        check_metadata_maps(value,members,hash_only,aliases if name in HISTORICAL_NAMES else None)
    check_build(members,decoded)
    proof = check_saved_kernel(members,decoded)
    assert archive['saved_tiny_kernel_proof'] == proof
    assert archive['omitted_draft_commitments'] == OMITTED_DRAFT_COMMITMENTS
    assert archive['private_evidence_policy'] == 'inherited commitments only; no private or raw payload'
    assert archive['all_nine_Eye_messages_unsolved'] is True
    assert all(archive[field] is False for field in FORBIDDEN_CLAIMS)
    return {'status':'PASS exact archive/source/config/native-bytes/provenance; numerical proofs remain saved',
        'archive_sha256':ARCHIVE_SHA,'default_data_reads':4,
        'local_exact_byte_members':57,'local_UTF8_members':53,'local_base64_binary_members':4,
        'inherited_exact_byte_members':113,'inherited_selected_members':8,
        'saved_tiny_kernel_proof':proof,'preflight_rejection_preserved':True,
        'owner_source_native_numerics_or_search_executed':False,
        'private_public83_raw_count_fulltable_or_ninth_live_read':False,
        'all_nine_Eye_messages_unsolved':True}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
