"""Exact historical synthetic replay; only the authenticated Eye packet is hashed."""
from dnam961_common import *
import shutil, concurrent.futures, multiprocessing

LANE1 = Path('/Users/vycdev/code/NoitaEyePuzzle')
LANE3 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
BASE = LANE3/'results/a30_queue_954_20261103/generated/runtime/gate_H3'
EYE = LANE3/'results/joint_labelprop_20261102/M62D/generated/EYE_INPUT.json'
EYE_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'

def work(bounds):
    inp = read(G/'replay/INPUT.json')
    return Engine(G/'engine942.dylib',30,'H3').search(inp,*bounds)

def run():
    workers = clock('stage0_before')
    started = time.monotonic()
    pins = {}
    names = ['scripts/a30_speed942_engine.cpp','scripts/a27_speed946_engine.cpp','scripts/engrt949_enum.cpp','scripts/engrt949_model.py','scripts/naming951_common.py','scripts/naming951_engine.cpp','scripts/a30_speed942_eyenulls.py','scripts/a30_speed942_null759.cpp','scripts/a30_speed942_detect759.cpp','scripts/a30_speed942_eye.py','scripts/a30_speed942_collect.py','scripts/a30_speed942_jobcollect.py','scripts/a30q954_finalize.py','scripts/a30q954_run.py','results/naming_nonaffine_20261103/GATE951_T1_KM.md','results/naming_nonaffine_20261103/GATE_CONFIG951_T1_KM.json','results/naming_nonaffine_20261103/MENU_FREEZE.json','results/initial_deck_960_20261103/DECK_MENU.json','results/initial_deck_960_20261103/EQUIVALENCE.md','results/initial_deck_960_20261103/LAYOUT_ALIASES.json','scripts/deck960_layouts.py','results/a30_speed_20261102/PACKAGE_FREEZE_H3_R2.json','results/a27_speed_20261102/BUILD.json','results/engine_redteam_20261102/BUILD.json']
    for f in names:
        pins[f] = sha(ROOT/f)
    package = read(ROOT/'results/a30_speed_20261102/PACKAGE_FREEZE_H3_R2.json')
    for f in ['scripts/a30_speed942_engine.cpp','scripts/a30_speed942_eyenulls.py','scripts/a30_speed942_null759.cpp','scripts/a30_speed942_detect759.cpp','scripts/a30_speed942_collect.py','scripts/a30_speed942_jobcollect.py']:
        assert pins[f] == package['files'][f], ('FAILED_CONTROL','942pin',f)
    assert pins['scripts/a27_speed946_engine.cpp'] == read(ROOT/'results/a27_speed_20261102/BUILD.json')['sources']['engine']
    binaries = {
        'engine942.dylib': LANE3/'results/a30_queue_954_20261103/generated/runtime/engine.dylib',
        'engine946.dylib': LANE1/'results/a27_speed_20261102/generated/engine.dylib',
        'enum949.dylib': ROOT/'results/engine_redteam_20261102/generated/enum.dylib'}
    expected = {'engine942.dylib':read(BASE/'MANIFEST.json')['engine_dylib_sha256'], 'engine946.dylib':read(ROOT/'results/a27_speed_20261102/BUILD.json')['binaries']['engine'], 'enum949.dylib':read(ROOT/'results/engine_redteam_20261102/BUILD.json')['binaries']['enum']}
    for name,p in binaries.items():
        assert sha(p) == expected[name], ('FAILED_CONTROL','binary',name)
        pins[str(p)] = sha(p)
        shutil.copyfile(p,G/name)
    # Required Stage0 authentication: bytes are streamed into SHA only, never parsed.
    assert sha(EYE) == EYE_SHA, 'FAILED_CONTROL:933_PACKET_HASH'
    manifest, seal = read(BASE/'MANIFEST.json'), read(BASE/'ALL_OUTPUTS_SEALED.json')
    assert sha(BASE/'MANIFEST.json') == seal['manifest_sha256']
    row = next(x for x in manifest['rows'] if x['case']=='H3_P0')
    sr = next(x for x in seal['outputs'] if x['case']==row['case'])
    assert sha(BASE/row['input']) == row['input_sha256'] == sr['input_sha256']
    assert sha(BASE/sr['output']) == sr['output_sha256']
    for p in ['MANIFEST.json','ALL_OUTPUTS_SEALED.json',row['input'],sr['output'],row['answer']]:
        pins[str(BASE/p)] = sha(BASE/p)
    write(R/'PINS.json',dict(files=pins,eye_packet=dict(path=str(EYE),sha256=EYE_SHA,hash_only=True,parsed=False),naming_cell='951 T1/KM A27',replay_case='954 H3_P0 A30',null_builder='942 null904 + verbatim759 kernels',certificate_checker='942 null904 asserts + 942 eye.audit + 954 independent_coverage',source_binaries_authenticated=True))
    inp = read(BASE/row['input'])
    write(G/'replay/INPUT.json',inp)
    labels, labelstats = Engine(G/'engine942.dylib',30,'H3').labels(inp['ciphertext'])
    assert labels == inp['labels'], 'FAILED_CONTROL:LABEL_CATALOGUE'
    total = countwords(labels)
    assert total == row['total_words']
    bounds = [(i*total//workers,(i+1)*total//workers) for i in range(workers)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        outputs = list(pool.map(work,bounds))
    write(G/'replay/OUTPUTS.json',outputs)
    write(R/'REPLAY_SEAL.json',dict(output_sha256=sha(G/'replay/OUTPUTS.json'),before_historical_answer_read=True,bounds=bounds,total_words=total))
    # Only now compare to the historical sealed catalogue and answer.
    old = read(BASE/sr['output'])
    hits = [h for o in outputs for h in o['hits']]
    signature = lambda hs: sorted((tuple(k),digest(p)) for k,p in hs)
    oldhits = [[h['key']['w']+[h['key']['mul'],h['key']['off']],sum(h['plaintext'],[])] for h in old['hits']]
    assert signature(hits) == signature(oldhits), 'FAILED_CONTROL:HIT_CATALOGUE'
    assert sha(BASE/row['answer']) == row['answer_sha256']
    answer = read(BASE/row['answer'])
    independent = Independent(G/'enum949.dylib')
    for key,text in hits:
        decoded,depths = independent.decode(30,'H3',inp['ciphertext'],key)
        assert decoded == text and depths == L
        assert independent.encrypt(30,'H3',split(text),key) == inp['ciphertext']
    assert all(text==sum(answer['plaintext'],[]) for key,text in hits)
    charge('stage0_pin_and_full_catalogue_replay',time.monotonic()-started,workers)
    write(R/'REPLAY.json',dict(label='PASS',case='954 H3_P0',alphabet=30,rule='H3',tuple_catalogue_exact=True,total_words=total,label_tuples=len(labels),warmup_stats=labelstats,accepted_keys=len(hits),distinct_texts=len({digest(p)for k,p in hits}),correct_characters=1027,independent_949_reencrypt_characters=1027*len(hits),outputs_sealed_before_answer_read=True,workers=workers,production_calls=len(outputs),new_gate_credit=False))
    clock('stage0_checkpoint',label='PASS')

if __name__=='__main__':
    try:
        run()
    except BaseException as e:
        write(R/'FAILED_CONTROL.json',dict(label='FAILED_CONTROL',error=repr(e)))
        raise
