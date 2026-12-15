"""Seven-panel second-pass caps, preserving earlier timing and outcomes."""
from omit import *

if __name__=='__main__':
    I.prepare()
    original=json.loads((OUT/'omissions.json').read_text())
    report=dict(practice=[],cases=[])
    with process('weighted') as proc:
        cat,_=catalogue(proc)
        for cid,e,passed,nodes in original['practice'][1]:
            if passed:continue
            c,wires,js,word,first,d,U,V=verse(cid,e,'independent','omit')
            replay(c,wires,I.traces(c,wires)[0],first,U,V,js)
            w=rng('subset',cid,e).sample(wires,7)
            report['practice'].append(submit(proc,c,w,4,cat[30].index(c.C),10,10))
        w,_=public()
        samples={name:(v,d) for name,v,d in packets(w)}
        for part in ('null','eyes'):
            for name,cid,removed,hist in original[part]['cases']:
                if hist and hist[-1][0]!='unknown':continue
                wires,decks=samples[name]
                c=I.cell(cid,decks)
                subset=[w for j,w in enumerate(wires) if j not in removed]
                z=submit(proc,c,subset,4,cat[30].index(c.C),4,4)
                report['cases'].append([name,cid,removed,z])
    print(report)
    save('finish_omit',report)
