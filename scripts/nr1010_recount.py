"""Saved-output audit; no puzzle search is launched by this recount."""
import importlib.util
from collections import Counter
from nr1010_common import *
from nr1010_replay import old_input

def physical():
    p=ROOT/'scripts/a30fn993_physical.py'
    spec=importlib.util.spec_from_file_location('nr1010_original_physical',p)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def run():
    clock('STAGE4_RECOUNT_BEGIN');phys=physical();nchars=0;nkeys=0
    tree=read(OUT/'TREE_RECOUNT1010.json');assert tree['complete'] and len(tree['cells'])==90
    assert all(r['verdict']=='AGREES' and r['distinct_total']==r['original_distinct_total'] for r in tree['cells'])
    coordinate_witnesses=0
    for cell in tree['cells']:
        new=read(GEN/f"tree_{cell['cell']}.json")['menu'];old=read(hist(1002,f"cell_{cell['cell']}.json"))
        for x,y in zip(new,old):
            assert x['lines']==y['lines'] and x['runos']==y['runos'] and x['tier']==y['tier']
            coordinate_witnesses+=1
    assert len(tree['arms1004'])==4 and all(r['real_set_order_equal'] for r in tree['arms1004'])
    source=read(OUT/'SOURCE_AUDIT1010.json');assert source['pass'] and len(source['cells'])==90
    extra=read(OUT/'EXTRA_MENUS1010.json');assert extra['pass'] and len(extra['rows'])==3
    actions=read(OUT/'ACTION_AUDIT1010.json');assert actions['pass'] and actions['total_action_cells']==3874689
    tasks=read(OUT/'REPLAY_FREEZE1010.json')['calls'];replay=read(OUT/'CONSUMER_REPLAY1010.json')['calls']
    for task,row in zip(tasks,replay):
        assert sha(task['path'])==task['input_sha256'];assert sha(row['output_path'])==row['output_sha256']
        out=read(row['output_path']);C,crib,A=old_input(task['path'])
        assert row['verdict'] in ('REPLAY_AGREES','UNRESOLVED_CAP')
        if task['truth']:
            assert row['selected_exact_match'] and row['original_complete_witness_matches']
            selected=min(out['witnesses'],key=lambda w:(w['word'],w['q']))
            assert phys.encrypt('M61_A4',selected['word'],selected['q'],selected['text'],A)==C
            assert phys.decode('M61_A4',selected['word'],selected['q'],C,A)==selected['text']
            nchars+=sum(map(len,selected['text']));nkeys+=1
        else:assert out['status']=='EMPTY' and out['keywords']==A*A and not out['witnesses']
    for i in range(4):
        p=read(GEN/f'control_plant_{i}.json');r=read(GEN/f'control_output_{i}.json')
        selected=min(r['witnesses'],key=lambda w:(w['word'],w['q']));A=p['A']
        assert phys.encrypt('M61_A4',selected['word'],selected['q'],selected['text'],A)==p['C']
        nchars+=sum(map(len,selected['text']));nkeys+=1
    eye=read(OUT/'EYE_REPLAY1010.json');calls=read(GEN/'eye_calls.json');assert sha(GEN/'eye_calls.json')==eye['records_file_sha256']
    assert len(calls)==7500 and eye['keys']==eye['caps']==0
    assert Counter(r['kind'] for r in calls)=={'EYE':1500,'NULL':6000}
    for r in calls:
        assert sha(r['output_path'])==r['output_sha256'];o=read(r['output_path'])
        assert o['status']=='EMPTY' and not o['witnesses'] and o['keywords']==r['A']**2
    certs=read(OUT/'EYE_NULL_CERTS1010.json')['rows'];assert len(certs)==8
    assert all(c['label']=='NULL_CERTIFIED' and all(c['checks'].values()) for c in certs)
    sample=read(GEN/'eye_samples.json');freeze=read(OUT/'EYE_SAMPLE_FREEZE1010.json')
    assert sha(GEN/'eye_samples.json')==freeze['sample_file_sha256']
    parent=read(GEN/'EYE_INPUT.json')['ciphertext'];comparisons=[]
    spec=importlib.util.spec_from_file_location('nr1010_saved_null_certificate',GEN/'nr1010_null_builder.py')
    nullmodule=importlib.util.module_from_spec(spec);spec.loader.exec_module(nullmodule)
    hits=nullmodule.independent_blocks(parent)
    for cert in certs:
        null=read(GEN/f"null_A{cert['A']}_{cert['i']}.json")['ciphertext']
        assert cert['blocks']==hits and cert['parent_sha256']==digest(parent) and cert['null_sha256']==digest(null)
        repeated=nullmodule.certificate(parent,null,cert['permutation'],hits)
        assert repeated['label']=='NULL_CERTIFIED' and all(repeated['checks'].values())
    oldcalls={}
    for arm in ['KAL_FI_R2_A30','KANTELETAR_R2_A30']:
        oldcalls[(1004,arm)]={r['index']:r for r in read(hist(1004,f'EYE_{arm}_logical.json')) if r['phase']=='EYE' and r['kind']=='real'}
    oldcalls[(1002,'A27')]={r['index']:r for r in read(hist(1002,'EYE_A27_calls.json')) if r['phase']=='EYE' and r['kind']=='real'}
    for s in sample:
        r=oldcalls[(s['step'],s['arm'])][s['index']]
        assert r['exhaustive'] and r['hits']==0
        name=r['rungs'][0] if s['step']==1004 else r['name']
        path=hist(s['step'],f'inputs/{name}.in');C,crib,A=old_input(path)
        chars='abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
        assert C==parent and crib==[[chars.index(c) for c in p] for p in s['prefixes']]
        comparisons.append({'step':s['step'],'arm':s['arm'],'index':s['index'],'name':name,
           'original_input_sha256':sha(path),'original_empty':True,'verdict':'REPLAY_AGREES'})
    write(GEN/'eye_original_comparison.json',comparisons)
    missing=read(hist(1004,'EYE_KAL_FI_R1_A27_logical.json'));assert missing==[]
    write(OUT/'STAGE3_CHECKPOINT1010.json',{'new_admissions':0,'new_menu':None,'new_menu_eye_calls':0,
       'second_sample_eligible_population':0,'second_sample_requested':1500,'status':'NO_ELIGIBLE_HISTORICAL_RANKS',
       'named_blocker':'1004 EYE_KAL_FI_R1_A27_logical.json is an empty list; the published arm made zero parent Eye calls.',
       'population_file_sha256':sha(hist(1004,'EYE_KAL_FI_R1_A27_logical.json')),'no_1009_access':True,'no_submitted_job':True})
    pins=read(OUT/'PINS1010.json');pinchecks=[]
    for path,record in pins['files'].items():
        if record['exists']:
            assert sha(path)==record['sha256'],path;pinchecks.append(path)
    assert read(OUT/'EYE_ACCESS1010.json')['sha256']==pins['packet_metadata_only']['sha256']
    controls={'tree':read(OUT/'CONTROLS1010_TREE.json'),'consumer':read(OUT/'CONTROLS1010_CONSUMER.json')}
    assert all(r['pass'] for r in controls.values());write(OUT/'CONTROLS1010.json',controls)
    result={'pass':True,'tree_cells':90,'raw_source_cells':90,'canonical_position_witnesses':coordinate_witnesses,'A4_menus1004':4,'additional_menus':3,
       'synthetic_calls':len(tasks),'synthetic_selected_keys':nkeys,'physical_reencryption_characters':nchars,
       'replay_verdicts':dict(Counter(r['verdict'] for r in replay)),'all20_historical_complete_witnesses_identical':True,
       'eye_replay_agrees':len(comparisons),'eye_calls':1500,'null_calls':6000,'eye_keys':0,'eye_caps':0,
       'historical_pins_unchanged':len(pinchecks),'eye_original_comparison_sha256':sha(GEN/'eye_original_comparison.json'),
       'nulls_certified':8,'action_cells_identical':3874689,'source_extraction_verified':True,
       'second_sample_blocker':'No completed1004R1/A27parent calls; zero eligible ranks.',
       'scope':'Finite implementation checks, selected-witness recovery, and completed-menu replay. Two positive censuses remain unresolved; no family exclusion or fresh recovery gate.'}
    write(OUT/'RECOUNT1010.json',result);clock('STAGE4_RECOUNT_PASS',**result)

if __name__=='__main__':run()
