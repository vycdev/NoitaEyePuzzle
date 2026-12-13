from draws import *
import certificate
import time

def main():
    start=time.process_time()
    books,counts,replay=sources()
    spec=read(OUT/'witnesses.json')
    bulk=(BULK/'witnesses.bin').read_bytes()
    assert digest(bulk)==spec['sha256']
    info={}
    for t,(i,j,n) in enumerate(spec['keys'][:32],1):
        p=(t-1)*1018
        rows=[]
        for m in LENGTHS:
            rows.append(bulk[p:p+m-1])
            p+=m-1
        alts=[]
        for k in (i,j):
            key=[*running.PAIRS[k],0]
            text=[[0]+running.restore(r,key[:2]) for r in rows]
            alts.append(dict(key=key,plain=text))
        w=emit(alts[0]['plain'],alts[0]['key'])
        assert w==emit(alts[1]['plain'],alts[1]['key'])
        out=running.solve(w,running.tables_for(counts))
        audit.verify(w,out,replay)
        if out['offer']:
            alt=max(alts,key=lambda c:hamming(out['offer']['text'],c['plain']))
            result=certificate.certify([w],[out],[alt],books)[0]
            assert result['verified'] and result['exact_agreement']
            assert len(result['residuals'])>20
            info=dict(offered=out['offer']['key'],other=alt['key'],errors=len(result['residuals']))
            break
    print(t,info)
    write(OUT/'far.json',dict(cpu=time.process_time()-start,trials=t,info=info))

if __name__=='__main__':
    main()
