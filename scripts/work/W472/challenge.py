"""Fresh specificity experiment and accelerated N."""
import ctypes as c
from collections import Counter
import json
import time
import main as m

lib = c.CDLL('generated/work_W472/fast.dylib')
I = c.c_int
U = c.c_ulonglong
lib.deal.argtypes = [U,c.c_char_p,c.c_char_p,c.POINTER(I),c.c_void_p]
lib.simulate.argtypes = [U,c.c_char_p,I,I,c.POINTER(I)]
A = [20]*5
V = [3,6,9,12,15]
ARMS = dict(A=A,D=A,V=V,DV=V,L2=[3]+A[1:],H2=[0]+A[1:],F=[9]*5,CA=None,CD=None)
BARS = json.loads((m.OUT/'thresholds.json').read_text())


def encode(key):
    return bytes({x:i for i,pool in enumerate(key.values()) for x in pool}[k] for k in range(83))


def split(raw):
    rows = []
    for n in m.plants.L:
        rows.append(list(raw[:n]))
        raw = raw[n:]
    assert not raw
    return rows


def seed(arm,i):
    return m.stream(arm,i).getrandbits(64)


def packet(src,top,phase,i,reject,arms=ARMS):
    rng = m.stream(phase+'source',i)
    for trial in range(4096):
        result = m.plants.draw(rng,src,top)
        if isinstance(result,str):
            reject[result] += 1
            continue
        meta,cyclic = result
        data = {}
        for a,f in arms.items():
            k = 0 if 'D' in a else 2
            base = bytes(sum(cyclic[k],[]))
            parent = encode(meta['keys'][k])
            if f is None:
                raw = base
            else:
                buf = c.create_string_buffer(1027)
                tries = lib.deal(seed(phase+a+str(trial),i),parent,base,(I*5)(*f),buf)
                if not tries:
                    reject[a+'replace']+=1
                    break
                reject[a+'restart']+=tries-1
                raw = buf.raw
            assert Counter(raw)==Counter(base) and all(parent[x]==parent[y] for x,y in zip(raw,base))
            assert all(m.legal([66]+r) for r in split(raw))
            data[a] = (raw,parent,base)
        if len(data)==len(arms):
            return data
    raise RuntimeError('source cap')


def table(raw,rs,fixed,B=99):
    buf = (I*(20*(B+1)))()
    peak = lib.simulate(rs,raw,fixed,B,buf)
    assert peak>0
    assert buf[:10]==m.replay(split(raw))[:10]
    return buf,peak


def calc(buf,z=0,B=99):
    obs = [buf[z+h]+buf[z+h+5] for h in range(5)]
    dif = [sum(buf[z+h+20::20])-B*buf[z+h] for h in range(10)]
    halves = [sum(w*d for w,d in zip(m.W,dif[k:])) for k in (0,5)]
    val = [sum(w*x for w,x in zip(m.W*2,buf[t:t+10])) for t in range(z,len(buf),20)]
    rank = sum(x<=val[0] for x in val)
    assert sum(halves)==sum(val[1:])-B*val[0]
    return halves,rank,[a+b for a,b in zip(dif,dif[5:])],obs


def run():
    start = time.perf_counter()
    for lang in m.plants.BOOK:
        meta,src = m.plants.source(lang)
        phase = 'specific'+lang
        reject = Counter()
        out = {k:{a:Counter() for a in ARMS} for k in ['main','pairs','suffix']}
        peak = 0
        scores = []
        for i in range(256):
            data = packet(src,meta['top'],phase,i,reject)
            item = {}
            for a,(raw,parent,base) in data.items():
                item[a]=[]
                for fixed in [0,24]:
                    buf,tries = table(raw,seed(phase+'N'+a+str(fixed),i),fixed)
                    peak = max(peak,tries)
                    for view,z in ([('main',0),('pairs',10)] if fixed==0 else [('suffix',0)]):
                        halves,rank,dif,obs = calc(buf,z)
                        item[a].append([sum(halves),rank,min(halves)])
                        t = out[view][a]
                        t['hits'] += sum(halves)>BARS[lang]['full']
                        t['sig'] += rank<=5
                        t['joint'] += (sum(halves)>max(v['full'] for v in BARS.values())
                                       and min(halves)>0 and rank<=5)
                        t['nonmonotone'] += dif!=sorted(dif,reverse=True)
                        for j in range(5):
                            t['lag'+str(j+2)] += dif[j]
                            t['obs'+str(j+2)] += obs[j]
            scores.append(item)
            if (i+1)%64==0:
                print(lang,i+1,time.perf_counter()-start,flush=True)
        for k,r in out.items():
            print(lang,k,[(a,t['hits'],t['joint']) for a,t in r.items()],flush=True)
        m.save(phase,dict(summary=out,maxTries=peak,rejections=reject,rows=scores))
    print(time.perf_counter()-start)


if __name__=='__main__':
    run()
