"""Post-seal physical replay and separate soft-table diagnostics; no fits."""
from tl1276_common import *

def physical(texts,T,q):
    inverse=[0]*83
    for glyph,card in enumerate(q):inverse[card]=glyph
    out=[]
    for text in texts:
        deck=list(range(83));row=[]
        for letter in text:
            row.append(inverse[deck[3*letter]])
            deck=[deck[(old+1)%83] for old in T[letter]]
        out.append(row)
    return out

def main():
    clock('post_seal_audit')
    assert (R/'GRADE_pilot.json').exists(), 'ONLY_AFTER_BOTH_PILOTS_SEALED_AND_GRADED'
    for row in read(R/'FREEZE.json')['code']:assert pin(ROOT/row['path'])==row
    h=setup_modules(1)
    import numpy as np
    for name in ('kc1152_models.py','tc2_1165_models.py','rj1224_models.py','rx1254_soft.py','rx1254_pilot.py'):
        assert (ROOT/'scripts'/name).read_bytes()==(G/'frozen'/name).read_bytes()
    ns=h.__dict__.copy();h.defs('scripts/rx1254_pilot.py',{'queried'},ns)
    cases={c['tag']:c for c in read(R/'INPUTS.json')['cases']}
    checked=0;prefix_characters=0;certificates=0;raw=[]
    for group in ('qualification','pilot'):
        seal=read(R/('SEAL_'+group+'.json'))
        for call in seal['rows']:
            c=cases[call['tag']];p=read(ROOT/c['input']['path'])
            for key in ('input','output','log'):assert pin(ROOT/call[key]['path'])==call[key]
            regenerated,answer=h.plant(c['language'],c['seed'],c['k'],600,'T',c['role'])
            serialized=(json.dumps(regenerated,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
            assert hashlib.sha256(serialized).hexdigest()==c['original_input']['sha256']
            queries=ns['queried'](regenerated,answer);curve=[]
            for state in call['states']:
                files={Path(row['path']).name:row for row in state['files']}
                for row in files.values():assert pin(ROOT/row['path'])==row
                base=c['tag']+'.json';lp=files.get(base+'.layers.json')
                if lp:
                    for layer in read(ROOT/lp['path'])['layers']:
                        if not layer.get('complete'):continue
                        k=layer['model'];depth=layer['depth']
                        assert sorted(k['q'])==list(range(83)) and h.model.legal(k['T'],83,27,2)
                        for j,row in p['fixed_actions'].items():assert k['T'][int(j)]==row
                        pt=[row[:depth] for row in p['crib']]
                        assert physical(pt,k['T'],k['q'])==[row[:depth] for row in p['ciphertext']]
                        checked+=1;prefix_characters+=sum(map(len,pt))
                qf=files.get(base+'.soft_names.npy');pf=files.get(base+'.soft_marginals.npy')
                if qf and pf:
                    Q=np.load(ROOT/qf['path']);P=np.load(ROOT/pf['path']);moved=0;correct=0
                    for j,rows in queries.items():
                        for r in rows:
                            if answer['T'][j][r]!=r:
                                moved+=1;correct+=int(np.argmax(P[j,r])==answer['T'][j][r])
                    curve.append(dict(budget_point=state['budget_point'],names_top1=int((Q.argmax(axis=1)==np.asarray(answer['q'])).sum()),moved_top1=correct,moved_rows=moved))
            out=read(ROOT/call['output']['path'])
            for key in out['keys']:
                h.model.verify(p,key);assert physical(key['plaintext'],key['T'],key['q'])==p['ciphertext'];certificates+=1
            sp=G/'outputs'/(c['tag']+'.json.soft.json')
            meta=out.get('soft') or (read(sp) if sp.exists() else {})
            lp=G/'outputs'/(c['tag']+'.json.layers.json')
            layer_file=read(lp) if lp.exists() else {}
            anatomy=dict(completed=[e['depth'] for e in layer_file.get('layers',[]) if e.get('complete')],
                         attempted=layer_file.get('layers',[{}])[-1].get('depth'),
                         retractions=len(layer_file.get('released',[])))
            raw.append(dict(tag=c['tag'],soft_curve=curve,soft_seconds=meta.get('seconds'),soft_iterations=meta.get('iterations'),layers=anatomy,status=out['status']))
    events=[json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launched={(e['tag'],e['pid']) for e in events if e['event']=='launch'}
    reaped={(e['tag'],e['pid']) for e in events if e['event']=='reap'}
    assert len(launched)==3 and launched==reaped
    assert all((G/'outputs'/(tag+'.log')).stat().st_size<=1024**2 for tag,pid in launched)
    dump('REPLAY',dict(utc=utc(),status='PASS',full_certificates=certificates,
                       prefix_model_checks=checked,prefix_characters=prefix_characters,
                       launched_children=len(launched),reaped_children=len(reaped),
                       pins_and_seals=True,retained_answer_files_read=False,
                       raw_soft_diagnostics_not_used_to_change_gate=raw))
    files=[]
    for dirname in ('frozen','inputs','outputs','snapshots'):
        for p in sorted((G/dirname).rglob('*')):
            if p.is_file():files.append(pin(p))
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,bytes=sum(r['bytes'] for r in files),
        dependencies='Python3.12, numpy, scipy, python-sat/Glucose4; inherited pinned model helpers.',
        regenerate='Use a clean owned generated/tl1276 directory; run the absolute venv Python with -B scripts/tl1276_run.py prepare, batch qualification, grade qualification, batch pilot, grade pilot; then -B scripts/tl1276_audit.py. Original source catalogues and public body pins are in the1266 receipts. Timed fits may vary; original seals stay immutable.'))
    print('PASS',checked,'prefix models;',certificates,'full certificates;',len(reaped),'children reaped',flush=True)

if __name__=='__main__':main()
