"""Full 35-position placement search, independent of the W799 interval screen."""
import json
from ctypes import CDLL, c_int, c_char_p, POINTER
from data815 import ARMS,CELLS,OUT,TMP,model,packet
from search import extract, verify
from census import known,focus_cases
from everywhere import scan, supplied
from run import Timer, save, offset, counts

lib=CDLL(str(TMP/'batch.so'))
ptr=POINTER(c_int)
lib.global_scan.argtypes=[c_char_p,ptr,c_int,c_int,c_int,ptr,ptr]
lib.global_scan.restype=c_int


def batch(ct,n,alt=0):
    capacity=8192
    while True:
        buf=(c_int*(21*capacity))()
        totals=(c_int*6)()
        k=lib.global_scan(b''.join(bytes([0,*r[1:]]) for r in ct),(c_int*9)(*map(len,ct)),n,alt,
                          capacity,buf,totals)
        if k>=0:
            break
        capacity*=4
    hits={}
    for i in range(0,k*21,21):
        assert buf[i]==3
        loc=tuple(zip(buf[i+1:i+9:2],buf[i+2:i+9:2]))
        cuts=tuple(buf[i+17:i+21])
        if alt:
            loc=loc[::-1]
            cuts=cuts[::-1]
        assert loc==tuple(sorted(loc)) and loc not in hits
        hits[loc]=cuts
    return hits,list(totals)


def measure(ct,text,arm,loc,audit,extreme):
    hits,stats=batch(ct,35)
    alignments=set(map(offset,hits))
    if arm=='long':
        assert tuple(sorted(loc)) in hits
    high=len(hits)>=23 or len(alignments)>=11
    audit=audit or (high and not extreme)
    truth=[]
    longer=[]
    for where,cuts in hits.items():
        legal,_,_,actual=known(text,where,35)
        if legal:
            truth.append(where)
        if audit and where==next(iter(hits)):
            verify(extract(ct,where,35),cuts)
        if all(c+39<=len(ct[p]) for p,c in where):
            if supplied(extract(ct,where,39),-1,1,False)==3:
                longer.append(where)
    if audit:
        b,t=batch(ct,35,alt=1)
        assert stats==t and set(b)==set(hits)
        c,_=batch(ct,39,alt=1)
        assert set(longer)==set(c)
    return [*stats[-2:],len(hits),len(alignments),len(truth),len(longer),int(offset(loc) in alignments),int(audit)],high


def record(result,timer):
    results={}
    for label,out in result.items():
        p=OUT/('unselected_'+label+'.json')
        p.write_text(json.dumps(out,separators=(',',':'))+'\n')
        detail={}
        for arm,values in zip(ARMS,zip(*out)):
            cols=list(zip(*values))
            detail[arm]=dict(any=[sum(v>0 for v in column) for column in cols],
                             totals=[sum(col) for col in cols],placements=counts(cols[2]),
                             offsets=counts(cols[3]),ge23=sum(v>=23 for v in cols[2]),
                             ge11=sum(v>=11 for v in cols[3]))
        results[label]=dict(n=len(out),arms=detail,log=model.receipt(p))
    save('calibration',dict(cells=results,timing=timer.end(),arms=ARMS,
         columns=['pair35','joint35','full35','offsets35','true35','full39','same_offset','audit']))


def run():
    t=Timer()
    for name,ct,tx,info in focus_cases():
        a,s=scan(ct,35,0,False)
        b,r=batch(ct,35)
        assert {k for k,v in a.items() if v[0]==3}==set(b) and s==r[:4]
        assert r[4:]==[len(a),sum(v[0]>=2 for v in a.values())]
    result={}
    seen=set()
    for i in range(300):
        for cell in CELLS:
            label=cell[0]+str(cell[1])
            texts,loc,cuts,k,_=packet(*cell,i)
            out=[]
            for arm in ARMS:
                v,high=measure(model.encode(texts[arm],k),texts[arm],arm,loc,i<12,(label,arm) in seen)
                if high:
                    seen.add((label,arm))
                out.append(v)
            result.setdefault(label,[]).append(out)
            if i<2:
                print(label,i,out,t.end()['cpu'],flush=True)
        if (i+1)%5==0 or i<5 or t.end()['cpu']>1700:
            record(result,t)
            print(i+1,t.end(),flush=True)
            if t.end()['cpu']>1700:
                break


if __name__=='__main__':
    import resource
    resource.setrlimit(resource.RLIMIT_CPU,(1750,1755))
    run()
