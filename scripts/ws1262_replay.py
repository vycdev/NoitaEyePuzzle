"""Replay owned public puzzle receipts; restore missing frozen code from Git."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
import hashlib,json,subprocess,shutil
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/ws1262'; R=ROOT/'results/widthspec_1262_20261110'
def read(p):return json.loads(p.read_text())
def sig(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
protocol=read(R/'PROTOCOL.json')
revision=protocol.get('base_git') or read(R/'PROVENANCE.json')['base_git']
for p in protocol['implementation_pins']:
    target=ROOT/p['path']; original=('results/retspec_1248_20261110/PROTOCOL.json' if target.name=='PROTOCOL1248.json' else 'scripts/'+target.name)
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(subprocess.check_output(['git','show',revision+':'+original]))
    assert sig(target)==p
# No historic runtime imports or writes; public source bytes must match exactly.
sys.path.insert(0,str(ROOT/'scripts'))
from ws1262_common import *
clock('reference_restore_before')
checks=[]
for p in protocol['source_pins']:
    assert pin(ROOT/p['path'])==p
for lang,p in zip(SOURCES,protocol['pilot_reference_pins']):
    refpath=reference_path(lang)
    if not refpath.exists() or '--rebuild-reference' in sys.argv:
        # Rebuild only this public reference in owned storage. Extract pure1248
        # definitions; never execute its runtime or write its historical paths.
        old=dict(globals());old['KINDS']=['C0','C0nd','depth40','bottom82','rot_swap1','rot_swap2','support5','support10','cycle83','cycle83nd','fixed_dest40','fixed_dest82']
        defs('rs1248_common.py',['encode','key','packet'],old)
        arrays={};names=list(metrics([[0]*n for n in L]))
        assert set(names)==set(KEPT)
        for phase,count in (('train',512),('test',4096)):
            arrays[phase]=np.array([[m[k] for k in names] for m,*_ in (old['packet']('C0nd',lang,i,phase) for i in range(count))])
        refpath=G/'reference'/f'{lang}_C0nd.npz';refpath.parent.mkdir(parents=True,exist_ok=True)
        np.savez_compressed(refpath,train=arrays['train'],test=arrays['test'],metrics=np.array(names))
    actual=pin(refpath)
    assert actual['bytes']==p['bytes'] and actual['sha256']==p['sha256']
clock('reference_restore_checkpoint')
dump('REFERENCE_RESTORE',dict(reference_pins_exact=True,owned_mirrors=[pin(p) for p in sorted((G/'reference').glob('*.npz'))],
    regeneration='--restore-only --rebuild-reference rebuilds both public1248 C0nd arrays from original seeds,512 training+4096 calibration per language, and requires exact historical byte hashes. These are historical reference replays, not a new width main study.'))
if '--restore-only' in sys.argv:
    print('RESTORE PASS: frozen public code and reference inputs available')
    raise SystemExit(0)
rows=read(G/'pilot.json')
for kind in KINDS:
    for lang in SOURCES:
        old=next(r for r in rows if r['kind']==kind and r['lang']==lang and r['index']==0)
        m,meta,pt,q,U,ct=packet(kind,lang,0,'pilot')
        assert m==old['metrics'] and meta=={k:v for k,v in old.items() if k not in ('kind','lang','index','metrics')}
        assert decode(ct,U,q)==pt
        assert physical_returns(pt,inverse(q),U)==ct
        slow=independent(ct)
        for k,v in m.items():assert math.isclose(v,slow[k],rel_tol=0,abs_tol=1e-10)
        checks.append(dict(kind=kind,lang=lang,index=0,pass_=True))
    # Array pins ensure pilot scores can be rebuilt against the same references.
power=[]
for lang in SOURCES:
    ref=np.load(reference_path(lang));names=ref['metrics'].tolist();ix=[names.index(k) for k in ACTIVE]
    for kind in KINDS:
        pts=array([r for r in rows if r['lang']==lang and r['kind']==kind]);p,*_=maxstat(ref['train'][:,ix],ref['test'][:,ix],pts)
        stored=next(r for r in read(R/'PILOT.json')['rows'] if r['lang']==lang and r['kind']==kind)
        assert np.minimum(1,FACTOR*p).tolist()==stored['p_adjusted']
        power.append(dict(kind=kind,lang=lang,rejections=stored['rejected']))
dump('REPLAY',dict(seed_vector_physical_and_independent_counter_packets=len(checks),checks=checks,power_recomputed_exactly=True,source_and_reference_pins_exact=True,all_passed=True))
print('REPLAY PASS',len(checks),'packets; all pilot adjusted p values exact')
