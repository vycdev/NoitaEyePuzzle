"""Conditional independent nine-body puzzle replay and frozen A27 v3 scoring."""
from m69r1064_audit import *
import ast
import collections
import math
import shutil

SCORER=G/'a27v3'

def prepare():
    clock('conditional_scorer_prepare_before')
    pins=read(ROOT/'results/a27_speed_20261102/MODEL_PINS.json')
    rows=[]
    for name in ['text11.txt','text84.txt','lm27.npy','CALIBRATION.json']:
        rel=Path('results/a27_speed_20261102/generated')/('books' if name!='CALIBRATION.json' else '')/name
        source=Path('/Users/vycdev/code/NoitaEyePuzzle')/rel
        assert sha(source)==pins[name], ('FROZEN_A27_V3_PIN',str(source))
        dest=SCORER/'generated'/('books' if name!='CALIBRATION.json' else '')/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        assert not dest.exists(), 'NO_OVERWRITE'
        shutil.copyfile(source,dest)
        rows.append(dict(source=str(source),path=str(dest.relative_to(ROOT)),
                         bytes=dest.stat().st_size,sha256=sha(dest)))
    source=ROOT/'results/a27_speed_20261102/READABILITY_FREEZE.json'
    shutil.copyfile(source,SCORER/'READABILITY_FREEZE.json')
    assert sha(ROOT/'results/a27_speed_20261102/READABILITY_V3.md')==pins['READABILITY_V3.md']
    write(R/'HIT_PROTOCOL1064.json',dict(status='READY',files=rows,
        rule_sha256=sha(source),model_pins_sha256=sha(ROOT/'results/a27_speed_20261102/MODEL_PINS.json'),
        independent_scorer_sha256=sha(ROOT/'scripts/a27_speed946_v3collect.py'),
        path_only_scorer_adaptation="results/a27_speed_20261102 -> results/m69run_1064_20261105/generated/a27v3",
        run_only_after_key=True,no_new_scoring_or_eye_query=True,
        physical_rule='Independent m69c_989_reference codec, exact full seed tables, all nine bodies reset independently and reencrypt all1027 characters.',
        tier2='Stop both sweeps at first key-containing chunk, seal output before decoding, retain verbatim text and frozen v3 features, report candidate without solved claim; no further Eye fit without Tier2 prediction/review protocol.'))
    clock('conditional_scorer_prepare_checkpoint',status='READY',assets=4)

def score(packet):
    meta=read(R/'HIT_PROTOCOL1064.json')
    for row in meta['files']:
        assert sha(ROOT/row['path'])==row['sha256']
    source=ROOT/'scripts/a27_speed946_v3collect.py'
    assert sha(source)==meta['independent_scorer_sha256']
    tree=ast.parse(source.read_text())
    nodes=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef))]
    count=0
    for n in ast.walk(ast.Module(body=nodes,type_ignores=[])):
        if isinstance(n,ast.Constant) and n.value=='results/a27_speed_20261102':
            n.value='results/m69run_1064_20261105/generated/a27v3'
            count+=1
    assert count==1
    ns=dict(collections=collections,math=math,read=read,L=[98,102,117,101,136,123,118,119,113])
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),
                 'frozen_v3_path_only','exec'),ns)
    model=ns['Readability'](ROOT)
    features=model.features(packet)
    return dict(features=features,accepts_frozen_v3=model.accepts(features),
                acceptance_is_not_solution=True)

def grade_hits(name,hits,checkpoint=clock,destination=None):
    checkpoint('key_review_before',id=name,keys=len(hits))
    import m69c_989_reference as V
    environment()
    proposal=next(x['proposal'] for x in read(R/'PINS1064.json')['rows'] if x['row']['id']==name)
    ct=read(OLD/'generated/EYE_INPUT.json')['ciphertext']
    rows=[]
    for seed in hits:
        pt=V.codec(proposal['j'],seed,ct,True)
        assert pt is not None and sum(map(len,pt))==1027
        assert V.codec(proposal['j'],seed,pt)==ct
        rows.append(dict(seed=seed,independent_all_nine_reencrypt=True,
                         text=[''.join(V.ABC[v] for v in b) for b in pt],
                         frozen_a27_v3=score(pt),solved=False))
    write(destination or G/f'HIT1064_{name}.json',dict(status='TIER2_CANDIDATE',rows=rows,solved=False))
    checkpoint('key_review_checkpoint',id=name,keys=len(hits),status='TIER2_CANDIDATE')
    return rows

if __name__=='__main__':
    prepare()
