"""Continue exactly the seven previously ranked, unpiloted puzzle designs."""
from pd1143_source import *
import pd1143_admission as adm

def prepare():
    clock('stage1_deferred_prepare_before')
    adm.prepare_metrics()
    for b in [11,84]:
        (G/f'books/TRAIN{b}.txt').write_bytes((ROOT/f'generated/m96_1141/books/TRAIN{b}.txt').read_bytes())
    prior=read(ROOT/'results/marathon96_1141_20261106/KILL_TABLE1141.json')
    names=[d['id'] for d in DESIGNS]
    assert names==['NODE_RETURN','XYLEM_BRANCH','XYLEM_INTERLEAVE','XYLEM_RECOVER','EXINE_DIVISOR','EXINE_APERTURE','EXINE_RETURN']
    assert all(n in prior['admitted'] and n not in prior['selected'] for n in names)
    rows=[]
    for d in DESIGNS:
        cases=[]
        for i,b in enumerate([11,84]):
            seed=1143200500+i;key=key_draw(d,seed)
            pt,prov=source(d,key,(G/f'books/TRAIN{b}.txt').read_text()[:25000],seed)
            assert pt is not None
            ct=encode(d,key,pt);ms=adm.measures(ct)
            p=G/f'answers/development_{d["id"]}_{i}.json'
            write(p,dict(design=d,key=key,seed=seed,plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,checks=adm.invariant_checks(ms)))
            cases.append(dict(case=i,artifact=pin(p),metrics=ms,checks=adm.invariant_checks(ms)))
        rows.append(dict(id=d['id'],period=d['period'],verdict='PRIOR_ADMISSION_UNCHANGED',cases=cases))
    write(R/'KILL_TABLE1143.json',dict(rows=rows,selected=names,admitted=names,prior=pin(ROOT/'results/marathon96_1141_20261106/KILL_TABLE1141.json'),ranking='Exactly prior catalogue rank order; unchanged seven banks/schedules; no refill or revised admission. Fresh development controls are diagnostic only.'))
    write(R/'PROPOSALS1143.json',dict(designs=DESIGNS,training_books=[pin(G/f'books/TRAIN{b}.txt') for b in [11,84]],deferred_unchanged=True))
    clock('stage1_deferred_prepared',designs=len(DESIGNS))
    checkpoint('stage1 unchanged seven deferred designs and fresh software controls')

if __name__=='__main__':prepare()
