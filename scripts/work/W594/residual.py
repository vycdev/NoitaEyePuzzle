"""Pre-freeze check of nontrivial alternatives and independent rational scores."""
from draws import *
import certificate
import time

def main():
    start=time.process_time()
    books,counts,replay=sources()
    parents=[]
    wires=[]
    results=[]
    for c,receipt in zip(generate(books,'development',False),read(OUT/'development.json')['cases']):
        a,b,h=c['key']
        other=(h+1)%29
        alt=dict(key=[a,b,other],plain=[[other]+r[1:] for r in c['plain']])
        assert emit(alt['plain'],alt['key'])==c['wire']
        parents.extend([alt,None,None])
        wires.extend([c['wire']]+[r['wire'] for r in c['twins']])
        results.extend(receipt['results'])
    z=read(OUT/'align.json')['rows']
    tables=running.tables_for(counts)
    alts=[]
    for a,b in [(13,1),(13,3)]:
        key=[a,b,0]
        text=[[0]+running.restore(row,(a,b)) for row in z]
        alts.append(dict(key=key,plain=text))
    w=emit(alts[0]['plain'],alts[0]['key'])
    assert w==emit(alts[1]['plain'],alts[1]['key'])
    out=running.solve(w,tables)
    audit.verify(w,out,replay)
    if out['offer']:
        alt=max(alts,key=lambda c:hamming(out['offer']['text'],c['plain']))
        parents.append(alt)
        wires.append(w)
        results.append(out)
    info=certificate.certify(wires,results,parents,books)
    errors=[len(t['residuals']) for t in info]
    assert errors[:12]==[9,0,0]*4
    for t in info[:12:3]:
        assert [r[:2] for r in t['residuals']]==[[i,0] for i in range(9)]
    assert not out['offer'] or errors[-1]>20
    print(errors,[i for i,t in enumerate(info) if not t['exact_agreement']],time.process_time()-start)
    write(OUT/'residual.json',dict(cpu=time.process_time()-start,errors=errors,
          rational=[t['exact_agreement'] for t in info],cross_winners=out['winners']))

if __name__=='__main__':
    main()
