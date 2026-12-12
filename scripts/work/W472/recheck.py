"""Replay all follow-up draws and ranks through the ticket and list implementations."""
import time
import math
from collections import Counter
import inventory as inv
import shape
from challenge import m,seed,c,I,U,ARMS,A,V,encode
from verify import read

audit=c.CDLL('generated/work_W472/recheck.dylib')
audit.audit_deal.argtypes=[U,c.c_char_p,c.c_char_p,c.POINTER(I),I,c.c_void_p]
audit.audit_N.argtypes=[U,c.c_char_p,I,c.POINTER(I)]
totals=Counter()


def check(phase,i,src,top,mode,log):
    g=m.stream(phase+'source',i)
    ranks=m.stream(phase+'pools',i)
    for trial in range(4096):
        result=m.plants.draw(g,src,top)
        if isinstance(result,str):
            log[result]+=1
            continue
        meta,cyclic=result
        def case(name,base,key,f,panel,seedName):
            if f is None:
                return base
            buf=c.create_string_buffer(1027)
            repeats=audit.audit_deal(seed(phase+seedName+str(trial),i),base,encode(key),(I*5)(*f),panel,buf)
            if repeats<0:
                log[name+'replace']+=1
                return None
            log[name+'restart']+=repeats
            return buf.raw
        data={}
        if mode=='inv':
            for law in inv.LABELS:
                for k,arms in [(2,'AV'),(0,'D')]:
                    key,base=meta['keys'][k],cyclic[k]
                    if law=='proportional':
                        key,base=inv.allocate(key,base,ranks)
                    for scope in inv.SCOPES:
                        for a in arms:
                            name=law+scope+a
                            data[name]=case(name,bytes(sum(base,[])),key,V if a=='V' else A,
                                            scope=='panel',name+'draw')
        else:
            for a,f in ARMS.items():
                k=0 if 'D' in a else 2
                data[a]=case(a,bytes(sum(cyclic[k],[])),meta['keys'][k],f,False,a)
                if data[a] is None:
                    break
        if None not in data.values():
            return data
    raise RuntimeError()


def recount(buf,z):
    def score(i,start):
        return sum((5-k)*buf[i*20+z+k+start] for k in range(5))
    vals=[(score(i,0),score(i,5)) for i in range(100)]
    sides=[sum(t)-100*t[0] for t in zip(*vals)]
    rank=sum(sum(t)<=sum(vals[0]) for t in vals)
    observed=[buf[z+k]+buf[z+5+k] for k in range(5)]
    means=[sum(buf[z+k+20::20])+sum(buf[z+5+k+20::20]) for k in range(5)]
    return [sum(sides),rank,min(sides)],observed+means


def run_group(phase,mode,src,info):
    saved=read(phase)
    rows=saved['counts' if mode=='shape' else 'rows']
    log=Counter()
    peak=0
    stats={}
    for i,rec in enumerate(rows):
        arms=check(phase,i,src,info['top'],mode,log)
        assert arms.keys()==rec.keys()
        for name,raw in arms.items():
            totals[mode+'Packets']+=1
            for prefix in ([0,24] if mode=='specific' else [0]):
                buf=(I*2000)()
                seedName=phase+'N'+name+(str(prefix) if mode=='specific' else '')
                tries=audit.audit_N(seed(seedName,i),raw,prefix,buf)
                assert tries>0
                peak=max(tries,peak)
                totals[mode+'Nulls']+=99
                v,counts=recount(buf,0)
                if mode=='specific':
                    if prefix:
                        assert v==rec[name][2]
                    else:
                        assert v==rec[name][0] and recount(buf,10)[0]==rec[name][1]
                        t=stats.setdefault(name,Counter())
                        excess=[counts[j+5]-99*counts[j] for j in range(5)]
                        t['nonmonotone']+=any(x<y for x,y in zip(excess,excess[1:]))
                        t['sig']+=v[1]<=5
                        for j in range(5):
                            t['lag'+str(j+2)]+=excess[j]
                            t['obs'+str(j+2)]+=counts[j]
                elif mode=='shape':
                    assert counts==rec[name]
                else:
                    other=v[0]-5*(counts[5]-99*counts[0])
                    rate=sum(raw.count(k)*(raw.count(k)-1) for k in range(83))/(1027*1026)
                    assert [v[0],other,v[1],v[2],round(1e7*rate)]==rec[name]
    if mode=='specific':
        for name,s in stats.items():
            for k,val in s.items():
                assert saved['summary']['main'][name][k]==val
        for index,label in enumerate(['main','pairs','suffix']):
            for arm,values in saved['summary'][label].items():
                a=[t[arm][index] for t in rows]
                assert sum(x>inv.BARS[phase[-2:]]['full'] for x,_,_ in a)==values['hits']
                assert sum(x>7829 and y<=5 and h>0 for x,y,h in a)==values['joint']
    assert log==saved.get('rejections',saved.get('reject'))
    assert peak==saved.get('peak',saved.get('maxTries'))


def inv_check(lang):
    model=read('inventory')[lang]
    fresh=read('inv'+lang+'fresh')['rows']
    train=read('inv'+lang+'train')['rows']
    for name,r in model.items():
        bars=[max(sorted((x[name+a][j] for x in train),reverse=True)[6] for a in 'AD') for j in range(2)]
        assert bars==r['bars']
        for a in 'ADV':
            z=[t[name+a] for t in fresh]
            assert r[a]['calibrated']==[sum(x[j]>bars[j] for x in z) for j in range(2)]
            assert r[a]['primary']==sum(x[0]>inv.BARS[lang]['full'] for x in z)
            assert r[a]['joint']==sum(x[0]>7829 and x[2]<=5 and x[3]>0 for x in z)


def run():
    start=time.perf_counter()
    for lang in ['EN','FI']:
        info,src=m.plants.source(lang)
        for tag in ['specific'+lang,'inv'+lang+'train','inv'+lang+'fresh']:
            run_group(tag,'inv' if tag.startswith('inv') else 'specific',src,info)
            print(tag,totals,time.perf_counter()-start,flush=True)
        inv_check(lang)
        for j in range(3):
            tag='shape'+lang+str(j)
            lo,hi=read(tag)['wordRange']
            run_group(tag,'shape',src[lo:hi],info)
            print(tag,totals,time.perf_counter()-start,flush=True)
        fit,cal,validate=[read('shape'+lang+str(i))['counts'] for i in range(3)]
        assert shape.evaluate(cal,validate,shape.rates(fit))['hits']==read('shape'+lang)['hits']
    m.save('recheck',totals)


if __name__=='__main__':
    run()
