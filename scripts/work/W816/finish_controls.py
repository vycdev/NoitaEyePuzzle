"""Repeat the missing control batches, preserving the first receipts."""
from phases import *
from digits import controls as clock_controls

if __name__=='__main__':
    I.prepare()
    report={}
    with process('weighted') as proc:
        cat,_=catalogue(proc)
        report['weighted']=clock_controls(proc,cat)
        print(report['weighted'])
    with process('phases') as proc:
        cat,_=catalogue(proc)
        w,_=public()
        old=json.loads((OUT/'phases.json').read_text())
        report['phases']=[]
        for name,wires,decks in packets(w):
            if name=='eyes':continue
            for z in old['null']['packets'][name]:
                if z['unknown'] or z['count']<z['requested']:
                    c=L.Cell(z['cid'],decks)
                    s=submit(proc,c,wires,6,cat[c.A].index(c.C),5,1)
                    print(name,s)
                    assert s['count']==s['requested'] and not s['unknown']
                    report['phases'].append([name,s])
    save('finish_controls',report)
