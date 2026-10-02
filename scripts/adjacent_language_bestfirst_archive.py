"""Final optional39 validator SOURCE DRAFT; sole trial and postcheck completed.

Default validation eventually reads exactly own optional39 and optional37/38.
It checks UTF8 bytes, SHA256, Python AST and small saved provenance metadata.
Saved numerical proofs remain saved proofs: no archived source is imported or
executed, no training/compiler/U/fixture/trie/key/heap/control is reconstructed.
Runtime/counters are captured telemetry. No private, raw or ninth live read.

The own archive pin remains pending until a separate root-reviewed build.
Do not execute this draft or build/write tracked artifacts before root review.
The completed fixed result is UNKNOWN; numerical proofs remain saved proofs.
"""
import ast
import hashlib
import json
import math
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_PATH = 'results/adjacent_language_bestfirst_attempt.json'
ARCHIVE_SHA = '33a8c85b0ad9d9b5d5a8afdcebe6821662ce7e3f0e23fb98b12d140f7b0fe571'  # Only after completed root-reviewed archive construction.
DEPENDENCIES = [
    {'path':'results/adjacent_language_attempt.json',
     'sha256':'558171d16240d8791c79ea5fe78e8b844f3bc49125d8d856f1c1c49193441079',
     'frozen_member_count':32,'payload_reembedded':False},
    {'path':'results/adjacent_language_block_attempt.json',
     'sha256':'ae04e698aca9662f933bb27a972e147386751b9b55f2472db1307df5e21ee7fa',
     'frozen_member_count':16,'payload_reembedded':False},
]
PRIVATE = 'scratch/finnish_language_fixture_private.json'
RAW = 'data/raw/gutenberg_45046_finnish.txt'
PRIVATE_SHA = '4e9abbf7d49d8d34fe1cce31b557fdcf0c72a3409a6359780af61a8117ad2d19'
RAW_SHA = 'b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
PUBLIC = 'scratch/finnish_language_fixture_public.json'
COUNTS = 'scratch/finnish_char_model_counts.json'
TABLE = 'scratch/finnish_language_bound_model.json'
PUBLIC_SHA = '72c1274b5bf92c4399cdad4aa6526bbe91692f46359aed143ade698e52ebaf72'
COUNTS_SHA = '678ff475443f4bd9bdca91150524a4a14e5ea1af3a8802a55424561311548d3f'
TABLE_SHA = '522b796768d02f68d1a7710f4cb7a6a2715dd47a94ad6fb554f36a9386d517c9'
MODEL_SIGNATURE = '852d41b5fa0dc5b979916a03d35b490e2cb59a6556233ec8069dff90838144eb'
BOUND = 'scratch/finnish_language_bound'
MODEL = BOUND+'_model'
TINY = 'scratch/finnish_language_bestfirst'
TRIAL = TINY+'_trial'

# Exact current completed-stage pins; no new trial or archive outcome here.
BASE_SHA = {
    "scratch/admit_finnish_language_bound_model.py": "4d238ddbf31ccc0ab116b806a6dbe1e65ebcc8090b5e4d4ca2e0b05ab2813efb",
    "scratch/finnish_language_bestfirst.py": "671b363e5c32e818267bc39779a058d979a22352c043470b2a2e893a3f1927e5",
    "scratch/finnish_language_bestfirst_controls.json": "9e5d1e69a435f2d1eee0709f0cbe4035490990a68f75a12089d19b9dd013455e",
    "scratch/finnish_language_bestfirst_controls.py": "6753d54ad1810d219171a11e739bc8173501b2a8a1759ccb3b33083ed9573dea",
    "scratch/finnish_language_bestfirst_controls_started.json": "c4ac9c091788e3bfa11c381030cab49a0eb3c5e8d348c3595a924984d49886b5",
    "scratch/finnish_language_bestfirst_draft.md": "a630787329378e8b2ef08b76ad385d51b0bc4f1e98b1c5f8b5672cb4d8044782",
    "scratch/finnish_language_bestfirst_independent.json": "8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa",
    "scratch/finnish_language_bestfirst_independent.py": "917017d13b28a39a39f15da6c7ee945908c7364048b65760f5169d8c99f9a8df",
    "scratch/finnish_language_bestfirst_independent_frozen.json": "78d13062235c1de2ec2d12754dbc85cc813201f27867ba4fdb6f8fa10c9afc06",
    "scratch/finnish_language_bestfirst_recipe.json": "d04b47bec5eb72c8aa3edd531de55a4b82bf3ddfc1f415db47463ed1d9345ba7",
    "scratch/finnish_language_bestfirst_recipe_draft.json": "a00ac933427dbb78a935950162f9a4c0c61a460bab3b30c1f72bf33825da6c3a",
    "scratch/finnish_language_bestfirst_root_review.json": "4c6d3ba1feb32029900c6f5d56795c3dd957a8aa614be657097ef774edad15d6",
    "scratch/finnish_language_bestfirst_root_scope.json": "3c8fa1439057a82e244e90df013f08b1194601115e9dca144caaa817beef062b",
    "scratch/finnish_language_bestfirst_root_terminal.json": "41e6ba1772e302ff9299118d62eb2720fd515fe8d3c881dc16bca67886c1cf0f",
    "scratch/finnish_language_bound.md": "0f9f2983674b8144876d43c190fa7fe42b642e108bb0be21dd757208f7bc22b2",
    "scratch/finnish_language_bound.py": "1dcaae420778a66459567f624b670eed47d317367e89b283bb56723f69ae4f33",
    "scratch/finnish_language_bound_controls.json": "af5e9ed291c30e3cae221051542919207b191a421ea27035b6fc73c4ad5958ba",
    "scratch/finnish_language_bound_controls.py": "cccb3645e3f0315d85a6fd81e48e779f9da8cc38292ced4759c457aaa41d115a",
    "scratch/finnish_language_bound_controls_started.json": "68ecba3e0eefce0557e9a292b703b579c49e2cc284c17cf8a02fc4af23bb1a47",
    "scratch/finnish_language_bound_draft.md": "6a395338868854891947742c1b1ede9dc1fae95eeb62fb5c31c29589f7b629ee",
    "scratch/finnish_language_bound_independent.json": "ffacaa7182641f7fa64b102aacc5bb427ada26f1b3663cbc5ea61cb5a7ccc4b6",
    "scratch/finnish_language_bound_independent.py": "ee7abb3e3c295cbeb19b102308f4400bb3d46abdd0621af4345665298b04f411",
    "scratch/finnish_language_bound_independent_frozen.json": "e4ca3f2cb70fada655fae2d3c2509d695e4587e6a60a72de224212b21430c8db",
    "scratch/finnish_language_bound_model.json": "522b796768d02f68d1a7710f4cb7a6a2715dd47a94ad6fb554f36a9386d517c9",
    "scratch/finnish_language_bound_model.py": "67f7e2316816f6604c57c5f1b50437342921e9390d7398b935a7048abc5cb99c",
    "scratch/finnish_language_bound_model_independent.json": "e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3",
    "scratch/finnish_language_bound_model_independent.py": "5ddedc2e9ce9cfd4001742052e64ff900d5b449bb09106b3b9a57830a0863f3b",
    "scratch/finnish_language_bound_model_independent_frozen.json": "f102abe427c894e7affda3896bd08da40edd95848c2b941c7ce3a05b61d7b0d4",
    "scratch/finnish_language_bound_model_preplan.json": "ef148bba73c66ff8715a354056bb717112d266d9bb5768ff49c9bed50606c7ee",
    "scratch/finnish_language_bound_model_recipe.json": "b338d8eac76162999f649ff7a6dea3021fc5e154fba810f256cbdd934492d7c9",
    "scratch/finnish_language_bound_model_result.json": "f06c7c8bcf4f88e60ac9e9d8cd0c52afe63dd383199351e6d6dbacd3b77b3819",
    "scratch/finnish_language_bound_model_root_admission.json": "089013756946a2ae48e7297b5ab70d08d72dad46368ab733da6762ba8f5c3b28",
    "scratch/finnish_language_bound_model_root_scope.json": "0262be5f0058da99c1a583c186b244dc2096eb374b8316a1e95a3297b17255a0",
    "scratch/finnish_language_bound_model_root_source_review.json": "a4809e064e186b4e6bcc43906354eff6e4d163126288558639807bf24bd6a026",
    "scratch/finnish_language_bound_model_root_terminal.json": "8f683125bb3de8ee043d5ef776b1c76e6a7e25714634d07923523be093e7a3a5",
    "scratch/finnish_language_bound_model_started.json": "bba9b6a32dea296e2412f9be9fae851de0399ba8aaf534abb9582fe5bbf528ba",
    "scratch/finnish_language_bound_recipe.json": "8a1704c81ea95cd1f19f5618cd2931c91f0263b7ff1d73dfb8c1e3a7b9884966",
    "scratch/finnish_language_bound_recipe_draft.json": "dec6a0beeb2b1654dbc3d68a2e91919168a1c0a7668ba15edf5878c8d72e658d",
    "scratch/finnish_language_bound_root_scope.json": "d105bd9ba68a3c8508d98d8a333d55e69bf7f4b82e7d9e3e5c7a4a0cfaad26f8",
    "scratch/finnish_language_bound_root_source_review.json": "3322baea77ba1c9461af96c8d6a87cf2c32e1c004d18ad7bb8687924a9048dc5",
    "scratch/language_bestfirst_integration_sketch.md": "fdb17b9e9724b03ea2a79705b1557dd403c1ee47f6d08fe60558ace2a52f614d",
    "scratch/language_bestfirst_source_peer_review.md": "ee67bcc64656f866bdbb7c448c5c386fd279e7eb8e6eff4cf0c4165516a6b624",
    "scratch/language_bound_feasibility_review.md": "f6298d4585499e70f6470b154a53150ab9c00d47b6e98226e4413cd3246bc7b4",
    "scratch/language_next_algorithm_review.md": "a2d8381bce9ec2c316659bc45dc5b9246974a8b36f160f52c3c4b2621b9e56e1",
    "scratch/record_finnish_language_bestfirst_terminal.py": "634b3de836a30ae4df49ec257fb26701785a1b5758cd0672f8b99245a1b11603",
    "scratch/record_finnish_language_bound_model_terminal.py": "3313842af32ba9171de7fb822f40458af9c1ce52330a42acdb1dac95059deb6a",
    "scratch/review_finnish_language_bestfirst_sources.py": "8600166e2fb05aa81c89c7f3834c0b13d29c57e4715350267c305110e6b2de1b",
    "scratch/review_finnish_language_bound_model_source.py": "54b0b8519acf4be18b27702d0af9e0d083129b4c9b073f8894b39e0a46859f4c",
    "scratch/review_finnish_language_bound_sources.py": "84122a0c4f3abcc75d6d74582a60a7630160e735793dd51f8c656a38cb9cbe87"
}

# Completed trial/root-helper pins; design pin finalized after this source review draft.
FINAL_SHA = {'scratch/admit_finnish_language_bestfirst_trial.py': 'a78e03e33670021557fbd0600439233b10e71badb5266cdad9e78bb80694603f',
 'scratch/finnish_language_bestfirst_trial.py': '1847cfa0bf193672956265468fea60e9ccaec34244624392dfcaf76dd1fcd574',
 'scratch/finnish_language_bestfirst_trial_postcheck.json': 'a10ba87c39d96eac05dff47ca1d88d4b8508c2444f7a1e72b93fdf5aad586ab0',
 'scratch/finnish_language_bestfirst_trial_postcheck.py': 'd7bb7c49cd649021716365e24aea6c422bf68d5a2fff01743fa1a754ba845608',
 'scratch/finnish_language_bestfirst_trial_postcheck_frozen.json': 'f7f8f114a00a4a7e9a0480d7268cb86b98fccaca0e11c49a4c86a014d3f649dc',
 'scratch/finnish_language_bestfirst_trial_preparation_scope.json': 'b41d89e6791287dc0a3923d9a091ddd1aa100a3b20f4d76cd44cc72ab7e5b1ca',
 'scratch/finnish_language_bestfirst_trial_preplan.json': '5264804b637048a7852d727afd6547b3f6177ec8ef4004535cc9c1612d177a86',
 'scratch/finnish_language_bestfirst_trial_recipe.json': '9ad9081341159d344727bae61823e033fd13a997795ef90e286458eae40a5d17',
 'scratch/finnish_language_bestfirst_trial_result.json': '7485f82125b275f31148de8c2c16d20860cf7bd39b3528c6951544dfb58fb239',
 'scratch/finnish_language_bestfirst_trial_root_admission.json': 'fbf24a66a07fa8d0f9a69201c3cc053f1d7412496f79d2d5736b72130ae9c707',
 'scratch/finnish_language_bestfirst_trial_root_source_review.json': 'd6619cd4ac9b8dabbe2daebcbc6a797e0a1e476c6244378398c5986bb902f179',
 'scratch/finnish_language_bestfirst_trial_root_terminal.json': '122d10cbd1e8505222d9cfb6e54344b3f4a3d41c05508fe7c43167b230cf0214',
 'scratch/finnish_language_bestfirst_trial_started.json': '99736970a293b83a050f6c9a50a017eb6ee9649e01b8d49877dcb1f0d1834771',
 'scratch/language_bestfirst_archive_design.md': 'ed53536637519e9c9ce63ead3118dc4237c7752f4b0c429ac83fc6338e528a5a',
 'scratch/record_finnish_language_bestfirst_trial_terminal.py': '658a01f18e572aced05679a4a2e8ae4a21eb51db2258931f375c5a9e27416c0e',
 'scratch/review_finnish_language_bestfirst_trial_sources.py': 'c74d0ae4d4538e34de53b39bc1553b79a2e1ed0901812f2a52321a322585bd78'}
NEW_NAMES = sorted(set(BASE_SHA)|set(FINAL_SHA))

# Large saved arrays and inherited input payloads stay opaque. Their exact
# bytes and small independent audit records bind them without numerical replay.
OPAQUE_JSON = {TABLE,PUBLIC,COUNTS,BOUND+'_controls.json',TINY+'_controls.json'}
METADATA_NAMES = {name for name in NEW_NAMES if name.endswith('.json')} - OPAQUE_JSON
MODEL_CONFIGURATION = {'alphabet':' ABCDEFGHIJKLMNOPQRSTUVWXYZ','cost_scale':64,
    'state_count':3138,'state_symbol_arcs':84726,'symbol_count':27,
    'suffix_lengths':[0,136],'suffix_rows':137,'suffix_cells':429906,
    'full_suffix_recurrence_transition_envelope':11522736}
TRIAL_POLICY = {'size':83,'cost_scale':64,'generated_child_limit':100000,
    'time_limit':None,'beam_width':None,'reset_each_message':True}
FORBIDDEN_CLAIMS = [
    'actual_Eye_inference_executed','Eye_key_or_plaintext_recovered',
    'historical_random_Q_recovery_gate_passed','new_blind_calibration_fixture',
    'fresh_all_arc_or_all_cell_or_literal_key_proof_replayed_by_default',
    'captured_heap_work_or_runtime_independently_regenerated_by_default',
    'equivalent_coverage_or_speed_or_recovery_benefit_established',
    'true_rational_MAP_old_binary64_order_or_unique_key_established',
]


# Fixed completed metadata; every work/time value remains captured telemetry.
EXPECTED_TRIAL_CONFIGURATION = {'alphabet': ' ABCDEFGHIJKLMNOPQRSTUVWXYZ',
 'beam_width': None,
 'body_lengths': [98, 102, 117, 101, 136, 123, 118, 119],
 'control_exhaustive': False,
 'cost_scale': 64,
 'generated_child_limit': 100000,
 'initial_common_first_normalized': False,
 'message_names': ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4'],
 'model_signature': '852d41b5fa0dc5b979916a03d35b490e2cb59a6556233ec8069dff90838144eb',
 'no_width_time_or_incumbent_score_pruning': True,
 'objective': 'occurrence-weighted compiled S64 floor costs only',
 'priority': ['bound', 'negative_layer', 'full_continuation_identity', 'insertion_serial'],
 'reset_each_message': True,
 'same_consumed_fixture_new_blind': False,
 'selection': 'first_fully_bijective_nonstale_key_popped',
 'size': 83,
 'suffix_cells': 429906,
 'suffix_lengths': [0, 136],
 'suffix_rows': 137,
 'table_arcs': 84726,
 'table_states': 3138,
 'time_limit': None,
 'training_events': 914}
EXPECTED_STAGE_PROOFS = {'full_saved_model_table': {'all_arc_or_cell_equations_replayed_by_default': False,
                            'captured_elapsed_seconds': 2.7750741000054404,
                            'saved_audit_sha256': 'e2487cca6648f54e898ed9455a04ab05ede6c9fc8619593bdb5a5ea5f5dd93c3',
                            'saved_state_symbol_arcs': 84726,
                            'saved_suffix_cells': 429906,
                            'saved_table_arrays_JSON_parsed_by_default': False,
                            'saved_table_sha256': '522b796768d02f68d1a7710f4cb7a6a2715dd47a94ad6fb554f36a9386d517c9'},
 'small_S64_bound': {'cost_scale': 64,
                     'numerical_proof_replayed_by_default': False,
                     'saved_BOS_domain_words': 373,
                     'saved_all_state_suffix_words': 6552,
                     'saved_audit_sha256': 'ffacaa7182641f7fa64b102aacc5bb427ada26f1b3663cbc5ea61cb5a7ccc4b6',
                     'saved_rolling_words': 364,
                     'saved_toy_contexts': 18},
 'tiny_bestfirst': {'literal_keys_bounds_or_heap_replayed_by_default': False,
                    'runtime_stale_goal_activation_claim': False,
                    'saved_audit_sha256': '8ea171ac53fb33d3f9be108e08f570a009ccd50a65dbf8335ddbb8951f7b35fa',
                    'saved_literal_keys_checked': 216,
                    'saved_physical_bound_checks': 415}}
EXPECTED_TRIAL_SUMMARY = {'candidate_count': 0,
 'captured_best_g_identities': 100001,
 'captured_elapsed_inference_seconds': 5.065705799963325,
 'captured_elapsed_total_seconds': 5.229765299940482,
 'captured_heap_entries_pending': 95605,
 'captured_work': {'assigned_card_attempts': 0,
                   'best_g_improvements': 0,
                   'bound_queries': 100001,
                   'captured_bound_recomputations': 60,
                   'captured_suffix_table_lookups': 480,
                   'duplicates_or_dominated': 0,
                   'empty_unseen_token_images': 0,
                   'enqueued_records': 100001,
                   'expanded_observed_states': 4396,
                   'expanded_terminal_states': 0,
                   'generated_child_attempts': 100000,
                   'goals_popped': 0,
                   'heap_pops': 4396,
                   'invalid_observed_children': 0,
                   'maximum_best_g_identities': 100001,
                   'maximum_heap_entries': 95605,
                   'maximum_layer_popped': 6,
                   'stale_pops': 0,
                   'suffix_table_lookups': 800008,
                   'terminal_permutation_children': 0,
                   'unseen_card_attempts': 100000,
                   'valid_observed_children': 100000},
 'default_private_or_ninth_live_read': False,
 'full_heap_key_rank_text_or_bound_proof_replayed_by_default': False,
 'inference_status': 'unknown',
 'language_conditioned_recovery_gate': 'UNPASSED',
 'new_blind_calibration_fixture': False,
 'private_or_ninth_read_by_completed_postcheck': False,
 'record_status': 'COMPLETED public-only inference; independent capacity validation pending',
 'saved_candidate_sha256': None,
 'stop_reason': 'generated_child_limit_mid_observed_parent'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value,sort_keys=True,separators=(',',':')).encode())


def assert_digest(value):
    assert isinstance(value,str) and len(value) == 64
    assert all(c in '0123456789abcdef' for c in value)


def decode_members(members):
    """Integrity and AST only; never execute AST or decode large model arrays."""
    decoded = {}
    assert PRIVATE not in members and RAW not in members
    for name,item in members.items():
        path = PurePosixPath(name)
        assert name.startswith('scratch/') and str(path) == name
        assert not path.is_absolute() and '..' not in path.parts and '\\' not in name
        assert set(item) == {'sha256','byte_length','utf8_exact_contents'}
        assert_digest(item['sha256'])
        raw = item['utf8_exact_contents'].encode('utf-8')
        assert type(item['byte_length']) is int and len(raw) == item['byte_length']
        assert sha(raw) == item['sha256'],name
        if name.endswith('.py'):
            ast.parse(item['utf8_exact_contents'],filename=name)
        elif name in METADATA_NAMES:
            decoded[name] = json.loads(item['utf8_exact_contents'])
        else:
            assert name.endswith(('.json','.md'))
    return decoded


def check_binding_map(mapping,members,hash_only):
    assert isinstance(mapping,dict)
    for name,value in mapping.items():
        assert_digest(value)
        assert name in members or name in hash_only,name
        assert value == (members[name]['sha256'] if name in members else hash_only[name]),name


def check_saved_binding_maps(value,members,hash_only):
    """Follow only named provenance maps; do not visit saved numerical traces."""
    fields = {'bindings','source_bindings','owner_bindings','review_bindings',
        'fixed_bindings','fixed_evidence','protected_inputs','evidence_bindings',
        'source_control_cohort_bindings','inherited_metadata_bindings',
        'prospective_evidence_sha256'}
    if isinstance(value,dict):
        for key,item in value.items():
            if key in fields:
                check_binding_map(item,members,hash_only)
            elif key in {'plan','audited_preparation','captured_producer_result_metadata'}:
                check_saved_binding_maps(item,members,hash_only)


def pin_member(members,name,value):
    assert members[name]['sha256'] == value,name


def check_small_bound(members,d):
    recipe,frozen,audit = [d[BOUND+suffix+'.json'] for suffix in
        ['_recipe','_independent_frozen','_independent']]
    review,started = d[BOUND+'_root_source_review.json'],d[BOUND+'_controls_started.json']
    assert review['status'].startswith('PASS') and recipe['status'].startswith('FROZEN')
    assert frozen['status'].startswith('FROZEN') and audit['status'].startswith('PASS')
    assert recipe['plan']['cost_intervals']['scale_frozen_before_controls'] == 64
    assert recipe['no_full_model_public_raw_private_ninth_or_physical_execution'] is True
    assert audit['audit_source_sha256'] == frozen['audit_source_sha256'] == members[BOUND+'_independent.py']['sha256']
    assert audit['owner_recipe_sha256'] == frozen['owner_recipe_sha256'] == members[BOUND+'_recipe.json']['sha256']
    assert frozen['owner_result_sha256'] == members[BOUND+'_controls.json']['sha256']
    assert frozen['owner_started_sha256'] == members[BOUND+'_controls_started.json']['sha256']
    assert started['recipe_sha256'] == members[BOUND+'_recipe.json']['sha256']
    assert frozen['audit_executed'] is frozen['owner_imports_or_suite_rerun'] is False
    assert audit['toy_observed_contexts'] == 18 and audit['rolling_words_fully_reconstructed'] == 364
    assert audit['BOS_domain_word_rows_and_minima_reconstructed'] == 373
    assert audit['all_state_suffix_lengths_0_to_5_literal_words_checked'] == 6552
    for name in ['producer_imports_or_control_suite_reruns','full_model_compilation_or_read_by_auditor',
                 'public_fixture_raw_private_ninth_read','physical_key_constructor_search_or_Eye_inference',
                 'historical_random_Q_and_language_recovery_gates_passed','all_nine_Eye_messages_solved']:
        assert audit[name] is False
    return {'saved_audit_sha256':members[BOUND+'_independent.json']['sha256'],
        'cost_scale':64,'saved_toy_contexts':18,'saved_rolling_words':364,
        'saved_BOS_domain_words':373,'saved_all_state_suffix_words':6552,
        'numerical_proof_replayed_by_default':False}


def check_full_model(members,d):
    recipe,admission,started,result,terminal,frozen,audit = [d[MODEL+suffix+'.json'] for suffix in
        ['_recipe','_root_admission','_started','_result','_root_terminal','_independent_frozen','_independent']]
    assert recipe['status'].startswith('FROZEN') and admission['status'].startswith('ADMITTED')
    assert frozen['status'].startswith('FROZEN') and audit['status'].startswith('PASS')
    assert recipe['configuration'] == admission['configuration'] == MODEL_CONFIGURATION
    assert recipe['protected_inputs'] == {COUNTS:COUNTS_SHA}
    recipe_sha = members[MODEL+'_recipe.json']['sha256']
    assert all(obj['recipe_sha256'] == recipe_sha for obj in [admission,started,result,terminal,frozen,audit])
    for field,suffix in [('started_sha256','_started'),('result_sha256','_result'),
                         ('root_admission_sha256','_root_admission'),('root_terminal_sha256','_root_terminal')]:
        assert audit[field] == members[MODEL+suffix+'.json']['sha256']
    assert audit['auditor_frozen_sha256'] == members[MODEL+'_independent_frozen.json']['sha256']
    assert audit['audit_source_sha256'] == frozen['audit_source_sha256'] == members[MODEL+'_independent.py']['sha256']
    assert result['started_sha256'] == terminal['started_sha256'] == audit['started_sha256']
    assert terminal['terminal_exit_code'] == 0 and terminal['compiler_executed_once'] is True
    assert result['output_sha256'] == terminal['output_sha256'] == audit['output_sha256'] == TABLE_SHA
    assert result['model_input_sha256'] == audit['model_input_sha256'] == COUNTS_SHA
    assert result['artifact_contract_and_rows_sha256'] == terminal['artifact_contract_and_rows_sha256'] == audit['artifact_contract_and_rows_sha256'] == MODEL_SIGNATURE
    assert result['shape'] == terminal['shape'] == {**MODEL_CONFIGURATION,'max_U':9008}
    arcs,cells = audit['all_saved_arcs'],audit['all_saved_suffix_cells']
    assert arcs['state_histories_and_counts_exact'] == arcs['probability_rows_exact_sum1'] == 3138
    assert arcs['all_fraction_probability_arcs_exact'] == arcs['all_longest_observed_suffix_transitions_exact'] == arcs['all_unique_floor64_inequalities_exact'] == 84726
    assert cells['suffix_rows_all_unique_and_complete'] == 137 and cells['suffix_cells_checked'] == 429906
    assert cells['all_Bellman_min_over27_equations_exact'] is cells['zero_length_all_zero'] is True
    assert cells['recurrence_neighbor_arcs_examined'] == 11522736
    assert cells['independently_generated_machine_or_U_table'] is False
    for name in ['owner_or_peer_imported','compiler_called_or_machine_regenerated','U_table_regenerated',
                 'current_public_fixture_or_physical_constructor_or_search_executed','raw_public_private_or_ninth_read',
                 'producer_runtime_or_work_independently_regenerated','language_recovery_gate_passed',
                 'historical_random_Q_gate_passed','all_nine_eye_messages_solved']:
        assert audit['scope'][name] is False
    elapsed = result['elapsed_seconds_captured_telemetry']
    assert type(elapsed) in (int,float) and math.isfinite(elapsed) and elapsed >= 0
    assert elapsed == terminal['elapsed_seconds_captured_telemetry']
    return {'saved_audit_sha256':members[MODEL+'_independent.json']['sha256'],
        'saved_table_sha256':TABLE_SHA,'saved_state_symbol_arcs':84726,
        'saved_suffix_cells':429906,'captured_elapsed_seconds':elapsed,
        'all_arc_or_cell_equations_replayed_by_default':False,'saved_table_arrays_JSON_parsed_by_default':False}


def check_tiny_bestfirst(members,d):
    recipe,review,started,terminal,frozen,audit = [d[TINY+suffix+'.json'] for suffix in
        ['_recipe','_root_review','_controls_started','_root_terminal','_independent_frozen','_independent']]
    assert recipe['status'].startswith('FROZEN') and review['status'].startswith('PASS')
    assert frozen['status'].startswith('FROZEN') and audit['status'].startswith('PASS')
    assert review['review_helper_sha256'] == members['scratch/review_finnish_language_bestfirst_sources.py']['sha256']
    recipe_sha = members[TINY+'_recipe.json']['sha256']
    assert all(obj['recipe_sha256'] == recipe_sha for obj in [started,terminal,frozen,audit])
    assert audit['result_sha256'] == terminal['result_sha256'] == members[TINY+'_controls.json']['sha256']
    assert audit['started_sha256'] == terminal['started_sha256'] == members[TINY+'_controls_started.json']['sha256']
    assert audit['root_terminal_sha256'] == members[TINY+'_root_terminal.json']['sha256']
    assert audit['auditor_frozen_sha256'] == members[TINY+'_independent_frozen.json']['sha256']
    assert audit['audit_source_sha256'] == frozen['audit_source_sha256'] == members[TINY+'_independent.py']['sha256']
    assert terminal['terminal_exit_code'] == 0 and terminal['physical_tiny_suite_executed_once'] is True
    assert frozen['started_result_terminal_absent'] is True
    assert frozen['literal_key_total'] == terminal['literal_full_keys_checked'] == audit['literal_full_keys_checked'] == 216
    assert frozen['valid_key_counts'] == terminal['valid_key_counts'] == [18,12,72,18,0]
    checks = audit['independent_full_key_controls']
    assert len(checks) == 5 and sum(row['partial_bound_and_consistency_replays'] for row in checks) == 415
    assert [row['valid_literal_keys'] for row in checks] == [18,12,72,18,0]
    assert audit['source_branch_order_review'] == frozen['source_branch_order_review']
    assert audit['independent_bookkeeping_checks']['full_heap_or_runtime_counter_trace_independently_replayed'] is False
    for name in ['owner_or_peer_imported_or_AST_executed','owner_controls_or_heap_traversal_rerun',
                 'full_queue_cap_counter_or_immutability_runtime_trace_independently_rebuilt',
                 'runtime_stale_goal_activation_claim','full_model_or_table_or_public83_raw_private_ninth_read',
                 'fullsize_capacity_or_language_recovery_gate_passed','historical_random_Q_gate_passed','all_nine_eye_messages_solved']:
        assert audit['scope'][name] is False
    return {'saved_audit_sha256':members[TINY+'_independent.json']['sha256'],
        'saved_literal_keys_checked':216,'saved_physical_bound_checks':415,
        'literal_keys_bounds_or_heap_replayed_by_default':False,'runtime_stale_goal_activation_claim':False}


def check_trial(members,d):
    """Exact completed UNKNOWN record provenance; no counters/time proof replay."""
    review,recipe,admission,started,record,terminal,frozen,post = [d[TRIAL+suffix+'.json'] for suffix in
        ['_root_source_review','_recipe','_root_admission','_started','_result','_root_terminal','_postcheck_frozen','_postcheck']]
    assert review['status'].startswith('PASS') and recipe['status'].startswith('FROZEN')
    assert admission['status'].startswith('ADMITTED') and frozen['status'].startswith('FROZEN')
    assert post['status'].startswith('PASS')
    for obj,field,name in [
        (review,'review_helper_sha256','scratch/review_finnish_language_bestfirst_trial_sources.py'),
        (admission,'admission_helper_sha256','scratch/admit_finnish_language_bestfirst_trial.py'),
        (terminal,'terminal_helper_sha256','scratch/record_finnish_language_bestfirst_trial_terminal.py')]:
        assert obj[field] == members[name]['sha256']
    assert review['no_protected_input_parse_or_constructor_execution'] is True
    assert admission['admitted_action'] == 'one_consumed_public_bestfirst_trial'
    assert admission['no_physical_constructor_or_trial_execution_at_admission'] is True
    recipe_sha = members[TRIAL+'_recipe.json']['sha256']
    assert all(obj['recipe_sha256'] == recipe_sha for obj in [admission,started,record,terminal,frozen,post])
    protected = {PUBLIC:PUBLIC_SHA,TABLE:TABLE_SHA}
    assert all(obj['protected_inputs'] == protected for obj in [review,recipe,admission,started,record,frozen])
    configuration = recipe['configuration']
    assert configuration == EXPECTED_TRIAL_CONFIGURATION
    assert all(obj['configuration'] == configuration for obj in [review,admission,started,record,frozen])
    assert frozen['source_bindings'] == recipe['source_bindings']
    assert recipe['source_bindings'] == {**review['bindings'],TRIAL+'_root_source_review.json':members[TRIAL+'_root_source_review.json']['sha256']}
    assert len(review['bindings']) == 28 and len(recipe['source_bindings']) == 29
    post_bindings = {**recipe['source_bindings'],TRIAL+'_recipe.json':recipe_sha}
    assert frozen['bindings'] == post_bindings and len(post_bindings) == 30
    inherited = {'scratch/finnish_language_trial_postcheck_frozen.json':
        '89ed25d5a74ca354a684ccc1e57364c0a66db8ee139e5d36939d095554e5a167'}
    assert frozen['inherited_metadata_bindings'] == post['inherited_metadata_bindings'] == inherited
    assert frozen['private_plant_commitment_sha256'] == PRIVATE_SHA
    assert frozen['protected_bodies_opened_or_parsed_at_freeze'] is False
    assert frozen['private_ninth_or_raw_read_at_freeze'] is False
    assert frozen['physical_hypotheses_constructed_at_freeze'] is False
    assert frozen['new_blind_calibration_fixture'] is False
    admission_bindings = {**post_bindings,TRIAL+'_postcheck_frozen.json':members[TRIAL+'_postcheck_frozen.json']['sha256']}
    assert admission['bindings'] == admission_bindings and len(admission_bindings) == 31
    consumed_bindings = {**admission_bindings,TRIAL+'_root_admission.json':members[TRIAL+'_root_admission.json']['sha256']}
    assert started['bindings'] == record['bindings'] == consumed_bindings and len(consumed_bindings) == 32
    assert post['bindings'] == {**post_bindings,
        TRIAL+'_postcheck_frozen.json':members[TRIAL+'_postcheck_frozen.json']['sha256'],
        TRIAL+'_root_admission.json':members[TRIAL+'_root_admission.json']['sha256'],
        TRIAL+'_started.json':members[TRIAL+'_started.json']['sha256'],
        TRIAL+'_result.json':members[TRIAL+'_result.json']['sha256'],
        TRIAL+'_root_terminal.json':members[TRIAL+'_root_terminal.json']['sha256']}
    assert len(post['bindings']) == 35
    assert post['audit_source_sha256'] == frozen['audit_source_sha256'] == members[TRIAL+'_postcheck.py']['sha256']
    assert post['frozen_sha256'] == members[TRIAL+'_postcheck_frozen.json']['sha256']
    assert record['started_sha256'] == post['started_sha256'] == terminal['started_sha256'] == members[TRIAL+'_started.json']['sha256']
    assert post['result_sha256'] == terminal['result_sha256'] == members[TRIAL+'_result.json']['sha256']
    assert started['protected_inputs_not_yet_opened_at_consumption'] is True
    assert record['candidate_fixed_before_any_truth_ninth_read'] is True
    assert started['scope'] == record['scope'] == terminal['scope']
    assert record['scope']['same_consumed_capacity_fixture'] is True
    for name in ['private_ninth_raw_read','truth_used_for_selection_or_reranking','actual_Eye_inference_executed',
                 'language_recovery_gate_passed','historical_random_Q_recovery_gate_passed',
                 'all_nine_eye_messages_solved','count_artifact_compiled_or_suffix_table_regenerated',
                 'new_blind_calibration_fixture','true_rational_MAP_or_old_float_order_claim']:
        assert record['scope'][name] is False
    inference,trial = record['inference'],post['trial']
    assert record['status'] == trial['record_status'] == EXPECTED_TRIAL_SUMMARY['record_status']
    assert record['failure'] is None
    assert inference['status'] == trial['inference_status'] == terminal['inference_status'] == 'unknown'
    assert inference['stop_reason'] == trial['stop_reason'] == terminal['stop_reason'] == 'generated_child_limit_mid_observed_parent'
    assert inference['candidate_initial_order'] is None and inference['complete_candidates'] == []
    assert record['candidate_initial_order_sha256'] is trial['saved_candidate_sha256'] is terminal['candidate_initial_order_sha256'] is None
    assert trial['candidate_count'] == terminal['candidate_count'] == 0
    assert trial['conditional_private_validation'] is trial['public_candidate_literal_validation'] is None
    assert trial['language_conditioned_recovery_gate'] == 'UNPASSED'
    assert trial['positive_fixture_hard_empty_is_control_failure'] is False
    assert terminal['terminal_exit_code'] == 0 and terminal['terminal_chunk_id'] == '56aa96'
    assert terminal['unified_session_id'] is None and terminal['public_trial_executed_once'] is True
    assert terminal['search_or_queue_or_counter_replay_at_terminal_record'] is False
    assert inference['generated_child_limit'] == 100000 and inference['cost_scale'] == 64
    assert inference['beam_width'] is inference['time_limit'] is None
    assert inference['control_exhaustive'] is False and inference['states_heuristically_discarded'] == 0
    assert inference['quantized_optimality_under_no_cap_loss'] is False
    assert inference['heap_entries_pending'] == 95605 and inference['best_g_identities'] == 100001
    scope = post['scope']
    assert scope['private_or_ninth_read'] is False and scope['UNKNOWN_UNSAT_FAILED_never_open_private_ninth'] is True
    for name in ['owner_engine_import_or_search_rerun','model_compiler_or_U_regeneration',
                 'full_heap_policy_optimality_work_or_time_reconstructed','raw_corpus_read',
                 'truth_dependent_selection_or_reranking','new_blind_calibration_fixture',
                 'historical_random_Q_gate_passed','actual_Eye_inference_or_all_nine_solution']:
        assert scope[name] is False
    assert frozen['audited_preparation'] == post['audited_preparation'] == {
        'tiny_saved_output_PASS':True,'literal_tiny_full_keys_checked':216,
        'full_model_all_arcs_and_cells_PASS':True,'saved_control_payload_reexecuted_or_parsed':False}
    assert frozen['public_topology_sha256'] == post['public_topology_sha256'] == '94f4bbbf3748d085525c003df4c6fd7d1fad91432038cc59f9eca811fa520c3c'
    accounting = trial['resource_accounting_and_capture_metadata']
    assert accounting['public_topology_progress_exact'] is True
    assert accounting['accounting_equations_and_capture_shapes_consistent'] is True
    assert accounting['full_heap_order_optimality_or_counters_independently_reconstructed'] is False
    # Exact saved equality, not independent reconstruction of attempts or heap.
    assert inference['work'] == terminal['captured_work'] == accounting['captured_work'] == EXPECTED_TRIAL_SUMMARY['captured_work']
    assert accounting['captured_heap_entries_pending'] == inference['heap_entries_pending']
    for field,expected in [('elapsed_total_seconds_captured_telemetry',5.229765299940482),
                           ('elapsed_inference_seconds_captured_telemetry',5.065705799963325)]:
        assert record[field] == trial[field] == terminal[field] == expected
    return EXPECTED_TRIAL_SUMMARY


def replay():
    # Fail closed before even archive/dependency reads while preparation is pending.
    assert ARCHIVE_SHA is not None,'ROOT REVIEW PENDING: own archive has not been built/pinned.'
    assert len(BASE_SHA) == 49 and len(FINAL_SHA) == 16 and len(NEW_NAMES) == 65
    assert_digest(ARCHIVE_SHA)
    raw = (ROOT/ARCHIVE_PATH).read_bytes()
    assert sha(raw) == ARCHIVE_SHA
    archive = json.loads(raw)
    assert archive['schema'] == 'adjacent_language_bestfirst_optional_archive_v1'
    assert archive['validation_role'] == 'byte/source/config/result-provenance validation; saved numerical proofs only'
    assert archive['dependencies'] == DEPENDENCIES
    priors = []
    for dependency in DEPENDENCIES:
        old_raw = (ROOT/dependency['path']).read_bytes()
        assert sha(old_raw) == dependency['sha256']
        prior = json.loads(old_raw)
        assert prior['frozen_member_count'] == len(prior['frozen_members']) == dependency['frozen_member_count']
        priors.append(prior)
    prior37,prior38 = priors
    assert prior37['schema'] == 'adjacent_language_optional_archive_v1'
    assert prior38['schema'] == 'adjacent_language_block_optional_archive_v1'
    assert prior38['dependency'] == DEPENDENCIES[0]
    assert archive['frozen_member_count'] == len(NEW_NAMES)
    assert list(archive['frozen_members']) == NEW_NAMES
    sets = [set(obj['frozen_members']) for obj in [archive,prior37,prior38]]
    assert not (sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
    members = {**prior37['frozen_members'],**prior38['frozen_members'],**archive['frozen_members']}
    hash_only = {}
    for obj in [prior37,prior38,archive]:
        for name,value in obj['binding_only_snapshot_hashes'].items():
            assert name not in hash_only or hash_only[name] == value
            hash_only[name] = value
    hash_only.update({dep['path']:dep['sha256'] for dep in DEPENDENCIES})
    assert hash_only[PRIVATE] == PRIVATE_SHA and hash_only[RAW] == RAW_SHA
    d = decode_members(members)
    for name,value in {**BASE_SHA,**FINAL_SHA}.items():
        pin_member(members,name,value)
    for name,value in {PUBLIC:PUBLIC_SHA,COUNTS:COUNTS_SHA,TABLE:TABLE_SHA}.items():
        pin_member(members,name,value)
    for value in d.values():
        check_saved_binding_maps(value,members,hash_only)
    proofs = {'small_S64_bound':check_small_bound(members,d),
        'full_saved_model_table':check_full_model(members,d),
        'tiny_bestfirst':check_tiny_bestfirst(members,d)}
    trial = check_trial(members,d)
    assert proofs == EXPECTED_STAGE_PROOFS
    assert archive['saved_stage_proofs'] == proofs and archive['captured_trial_summary'] == trial
    assert archive['captured_prior_BFS_summary'] == prior37['summary']
    assert archive['captured_prior_block_summary'] == prior38['summary']
    assert archive['completed_variant_trials'] == 1 and archive['independent_post_check_complete'] is True
    assert archive['private_evidence_policy'] == 'commitment_only; no private bytes embedded'
    for field in FORBIDDEN_CLAIMS:
        assert archive[field] is False
    assert archive['all_nine_Eye_messages_unsolved'] is True
    assert archive['language_conditioned_recovery_gate_passed'] == (trial['language_conditioned_recovery_gate'] == 'PASSED')
    return {'status':'PASS exact archive/source/config/result provenance; numerical proofs remain saved',
        'archive_sha256':ARCHIVE_SHA,'default_data_reads':3,
        'local_exact_byte_members':len(NEW_NAMES),'inherited_exact_byte_members':48,
        'saved_stage_proofs':proofs,'captured_trial':trial,
        'archived_owner_or_helper_imported_or_executed':False,
        'model_training_compiler_U_fixture_trie_key_or_heap_regenerated':False,
        'all_arc_cell_literal_key_or_runtime_proof_replayed':False,
        'private_raw_or_ninth_live_read':False,'all_nine_Eye_messages_unsolved':True}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
