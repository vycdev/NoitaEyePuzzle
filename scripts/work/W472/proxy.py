"""Measure whether a conditional-product comparison diagnoses actual online draws."""
from challenge import m,seed,c,lib,I,U
from verify import read
import time,hashlib


def run():
    start=time.perf_counter()
    lib.siblings.argtypes=[U,c.c_char_p,c.c_char_p,I,I,I,c.POINTER(I)]
    B=999
    for lang in ['EN','FI']:
        meta,src=m.plants.source(lang)
        records=read('test'+lang)
        data=[]
        for i,t in enumerate(records):
            packets,r=m.triple(src,meta['top'],'test'+lang,i)
            assert r['starts']==t['starts']
            case={}
            for arm,packet in packets.items():
                raw=bytes(sum(packet,[]))
                assert hashlib.sha256(raw).hexdigest()==t[arm]['sha']
                for view in ['full','masked']:
                    mask=bytes(int(j<24 or (view=='masked' and x)) for row in m.MASK for j,x in enumerate(row))
                    for law in 'UR':
                        name=arm+view+law
                        buf=(I*(3*B))()
                        obs=lib.siblings(seed('proxy'+lang+name,i),raw,mask,int(law=='R'),8192,B,buf)
                        assert obs==sum(x*y for x,y in zip(t[arm][view]['obs'],[0,4,3,2,1]*2))
                        vals=buf[::3]
                        rank=1+sum(x<=obs if law=='U' else x>=obs for x in vals)
                        case[name]=[rank,obs,sum(vals),min(buf[1::3])]
            data.append(case)
            if (i+1)%4==0:
                print(lang,i+1,time.perf_counter()-start,flush=True)
        counts={k:sum(t[k][0]<=50 for t in data) for k in data[0]}
        print(lang,counts,flush=True)
        m.save('proxy'+lang,dict(rows=data,hits=counts))


if __name__=='__main__':
    run()
