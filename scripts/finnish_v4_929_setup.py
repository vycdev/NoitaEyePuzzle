"""Pin historical inputs, adapt owned dependency copies, replay 64 old C rows."""
from finnish_v4_929_common import *
import shutil, importlib
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finnish_gate_a30_20261102/generated')
def main():
    checkpoint('stage0_before')
    pins={}
    names=['results/finnish_gate_a30_20261102/'+n for n in ['CALIBRATION.json','BOOKS_V32.json','DESIGN_V32.md','PINS.json']]
    names += ['results/small_key_longjob2_20261102/'+n for n in ['GATE.md','GATE_FREEZE.json','READABILITY_V31_A30.md','READABILITY_V31_A30_FREEZE.json','engine918.py','native918.py','search918.cpp']]
    names += ['results/small_key_longjob_20261102/READABILITY_V3.md','scripts/small_key_gate_longjob.py','results/small_key_solver_20261102/independent898.py','results/small_key_solver_20261102/checker898.py','AGENTS.md']
    names += [str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('finnish_gate925_*.py')]
    for n in names:pins[n]=sha(ROOT/n)
    assert pins['results/small_key_longjob2_20261102/GATE.md'].startswith('73055a07')
    assert pins['results/small_key_longjob_20261102/READABILITY_V3.md']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    books=read(ROOT/'results/finnish_gate_a30_20261102/BOOKS_V32.json')
    for b in TBOOKS+POOL+[11295,13140,10492,13173]+HBOOKS[:3]:
        for n in [f'pg{b}.txt',f'text{b}.txt',f'seq{b}.npy']:
            p=SRC/'books'/n;q=O/n;shutil.copyfile(p,q);pins[str(p)]=sha(p);assert sha(q)==sha(p)
    for n in ['lm30.npy','lex30.json']:
        p=SRC/'books'/n;shutil.copyfile(p,O/n);pins[str(p)]=sha(p)
    for n in ['OPENINGS.json','source759.dylib']:
        p=SRC/n;shutil.copyfile(p,G/n);pins[str(p)]=sha(p)
    pins[str(SRC/'calibration.jsonl')]=sha(SRC/'calibration.jsonl')
    # Algorithm-preserving task-local copies; historical scripts are never edited.
    for name in ['common','filler','source','readability','salad','adversaries','rule']:
        s=(ROOT/f'scripts/finnish_gate925_{name}.py').read_text()
        s=s.replace('finnish_gate925_', 'finnish_v4_929_legacy_')
        if name=='common':
            s=s.replace("ROOT/'results/finnish_gate_a30_20261102'", "ROOT/'results/finnish_readability_v4_20261102'")
            s=s.replace('2026-11-02T17:57:20+00:00','2026-11-02T19:01:07+00:00')
        (ROOT/f'scripts/finnish_v4_929_legacy_{name}.py').write_text(s)
    write(R/'PINS.json',dict(start_utc=START.isoformat(),files=pins,source_clone=str(SRC),excluded_finnish_books=sorted(set(read(ROOT/'results/finnish_gate_a30_20261102/PINS.json')['excluded_finnish_books'])|set(POOL)|set(HBOOKS[:3])),eye_reads=0,private_reads=0))
    pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    folds=[]
    for p in pending:
        body=p.read_text();folds.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
        with (ROOT/'notes/IDEAS.md').open('a') as out:out.write('\n\n## Folded lane handoff — '+p.stem+'\n\n'+body+'\n')
        p.unlink()
    write(R/'LEDGER_FOLD.json',dict(at_start=folds,folded=len(folds),labels_and_limits_preserved=True,initial_empty=not folds,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    t=time.monotonic();old=importlib.import_module('finnish_v4_929_legacy_rule')
    rows=[json.loads(x) for x in (SRC/'calibration.jsonl').open()]
    rule=read(ROOT/'results/finnish_gate_a30_20261102/CALIBRATION.json')['closest']['rule']
    floor=old.BASE30['ngram_floor']
    def reasons(f):
        return [k for k,v in [('ngram',f['score']<floor),('repeat',f['repeat_trigram_fraction']>rule['repeat_ceiling']),('ascending',f['ascending_pair_fraction']>rule['ascending_ceiling']),('numeric',f['numeric_fraction']>rule['numeric_cap']),('word_cost',f['unigram_cost']+2*f['oov_chars']>rule['word_ceiling']),('order',old.score31(f,rule)<rule['order_floor'])] if v]
    rejects=[r for r in rows if r['kind']=='NATURAL' and r['features']['score']<floor]
    selected=rejects.copy()
    for kind in KINDS[1:6]:selected.extend([r for r in rows if r['kind']==kind][:10])
    selected.extend([r for r in rows if r['kind']=='NATURAL' and r not in rejects][:64-len(selected)])
    assert len(selected)==64 and len(rejects)==12
    def flatten(f,p=''):
        if isinstance(f,dict):return {kk:vv for k,v in f.items() for kk,vv in flatten(v,p+'/'+k).items()}
        return {p:float(f)}
    rr=[];maxerr=0
    for row in selected:
        f=old.features31(row['plaintext']);a=flatten(f);b=flatten(row['features']);assert a.keys()==b.keys()
        err=max(abs(a[k]-b[k]) for k in a);maxerr=max(maxerr,err)
        assert err<1e-7 and reasons(f)==reasons(row['features'])
        rr.append(dict(kind=row['kind'],book=row.get('book'),index=row['index'],seed=row['seed'],accepted=not reasons(f),reasons=reasons(f),maximum_feature_difference=err))
    totals=collections.Counter((r['book'],'ngram') for r in rejects)
    write(R/'REPLAY.json',dict(label='PASS',replayed=64,all_12_fixed_fourgram_rejections_included=True,fourgram_rejections={str(b):n for (b,_),n in totals.items()},maximum_feature_difference=maxerr,rows=rr,source_sha256=sha(SRC/'calibration.jsonl')))
    charge('stage0_replay',time.monotonic()-t);checkpoint('stage0_complete',replayed=64,folded=len(folds),maximum_feature_difference=maxerr)
if __name__=='__main__':main()
