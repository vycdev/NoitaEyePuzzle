"""Read-only planted grading of16 already complete saved N9 catalogues.

This is independent of the discovery pilot: it never starts a solver.
"""
from core738 import *
from fractions import Fraction
S732=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/root_tie_scale_audit_20261030')
def main():
    clock('offline_saved_content_before');source=json.loads((S732/'PILOT_ROWS.json').read_text())
    chosen=[r for r in source['rows'] if r['k']==1 and r['complete']][:16];assert len(chosen)==16;rows=[];pins=[]
    for old in chosen:
        tag=int(old['id']);base=S732/f'generated/packets/{tag}'
        paths=[Path(str(base)+suffix) for suffix in ('.input.json','.answer.json','.catalogue.json')]
        for p in paths:pins.append(dict(path=str(p),sha256=digest(p),bytes=p.stat().st_size))
        packet,answer,cat=[json.loads(p.read_text()) for p in paths];assert cat['complete']
        truth=canon(x for b in answer['plaintext'] for x in b);classes=[]
        for i,r in enumerate(cat['rows']):
            if Fraction(r['A_weight'])<=0:continue
            d,_=alignment(truth,r['plaintext'],3);text=split(r['plaintext'],packet['params']['lengths'])
            assert legal(r['key']) and physical(r['key'],text)==packet['ciphertext']
            classes.append(dict(index=i,changed=d,G=(len(truth)-d)/len(truth),useful=50*d<=len(truth)))
        assert any(c['changed']==0 for c in classes)
        rows.append(dict(tag=tag,complete=True,positive_classes=len(classes),useful_classes=sum(c['useful'] for c in classes),class_G=classes,
            saved_native_seconds=cat['stats']['seconds'],saved_inclusive_seconds=old['runtime'],first_class_timestamp_available=False))
    save('OFFLINE_SAVED_CONTENT.json',dict(status='PASS',catalogues=16,classes=sum(r['positive_classes'] for r in rows),
        useful_classes=sum(r['useful_classes'] for r in rows),rows=rows,input_pins=pins,
        qualification='Source-positive exact complete saved catalogues. Original enumerator did not record first-class timestamps; no first/exhaustion cost ratio inferred from total times.',checkpoint=clock('offline_saved_content_checkpoint')))
    print('OFFLINE SAVED CONTENT PASS',len(rows),'catalogues',sum(r['useful_classes'] for r in rows),'/',sum(r['positive_classes'] for r in rows),'useful classes',flush=True)
if __name__=='__main__':main()
