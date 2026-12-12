"""Reproduce synthetic generation and all primary decisions independently."""
import main as m
import audit
from collections import Counter
import json
import hashlib
import time


def read(key):
    return json.loads((m.OUT/(key+'.json')).read_text())


def replicate(words,pat,top,src,phase,i):
    g = m.stream(phase+'source',i)
    u = {a:m.stream(phase+a,i) for a in 'ADV'}
    reject = Counter()
    while True:
        attempt = m.plants.draw(g,src,top)
        if isinstance(attempt,str):
            reject[attempt] += 1
            continue
        meta,cyclic = attempt
        packets = {}
        for a,k in zip('ADV',[2,0,2]):
            def repl(t):
                return t[1].upper() if k==0 and t[1] in top else t[0]
            key = meta['keys'][k]
            assert sorted(sum(key.values(),[]))==list(range(83))
            lines = [''.join(pat.sub(repl,w) for w in words[j:j+n])[:n]
                     for j,n in zip(meta['offsets'],m.plants.L)]
            initial = [0]*83
            for c,n in Counter(''.join(lines)).items():
                q,r = divmod(n,len(key[c]))
                for h,x in enumerate(key[c]):
                    initial[x] = q+(h<r)
            assert min(initial)>0 and initial==[sum(p.count(x) for p in cyclic[k]) for x in range(83)]
            for _ in range(256):
                inv = initial[:]
                rows = []
                for line in lines:
                    mem = [66]
                    for c in line:
                        tickets = []
                        for x in key[c]:
                            if x!=mem[0]:
                                f = 3*mem.index(x) if a=='V' and x in mem[:6] else 20
                                tickets.extend([x]*(inv[x]*f))
                        if not tickets:
                            break
                        sign = u[a].choice(tickets)
                        inv[sign] -= 1
                        mem.insert(0,sign)
                    if len(mem)<=len(line):
                        break
                    rows.append(mem[-2::-1])
                if sum(inv)==0:
                    packets[a] = rows
                    break
                reject[a+'Restart'] += 1
            if a not in packets:
                reject[a+'Replace'] += 1
                break
        if len(packets)==3:
            return packets,reject,meta['offsets']


def verify(rows,record,random,allowed,B=99,fix=0):
    assert hashlib.sha256(b''.join(map(bytes,rows))).hexdigest()==record['sha']
    values = []
    tries = []
    for i in range(B+1):
        hits = [[0]*10,[0]*10]
        for j,row in enumerate(rows):
            r = row[fix:]
            if i:
                for t in range(1,100001):
                    for k in range(len(r)-1,0,-1):
                        z = random.randrange(k+1)
                        r[z],r[k] = r[k],r[z]
                    if r[0]!=66 and all(a!=b for a,b in zip(r,r[1:])):
                        break
                tries.append(t)
            p = row[:fix]+r
            for d in range(2,7):
                pos = d-2+5*(j>3)
                for l in range(24,len(p)-d):
                    if p[l]==p[l+d] and p[l] not in p[l+1:l+d]:
                        hits[0][pos]+=1
                        if allowed[j][l,d]:
                            hits[1][pos]+=1
        values.append(hits)
    assert record['log']==dict(tries=sum(tries),max=max(tries))
    for k,label in enumerate(['full','masked']):
        scores = [[sum((5-h)*v[k][b+h] for h in range(5)) for b in (0,5)] for v in values]
        halves = [sum(z)-(B+1)*z[0] for z in zip(*scores)]
        assert record[label]==dict(obs=values[0][k],null=list(map(sum,zip(*(v[k] for v in values[1:])))),
                                   S=sum(halves),halves=halves,
                                   rank=sum(sum(t)<=sum(scores[0]) for t in scores))


def run():
    start = time.perf_counter()
    lengths,free,*_ = audit.layout()
    assert lengths==m.plants.L
    allow = [{(l,d): set(range(l,l+d+1))<=set(f) for l in range(24,n) for d in range(2,7)}
             for n,f in zip(lengths,free)]
    bars = read('thresholds')
    report = {}
    ok = True
    for lang in ['EN','FI']:
        meta,src = m.plants.source(lang)
        words,pat = audit.read(lang,meta)
        for stage in ['train','test']:
            phase = stage+lang
            data = read(phase)
            assert len(data)==32
            for i,r in enumerate(data):
                packets,reasons,starts = replicate(words,pat,meta['top'],src,phase,i)
                assert reasons==r['reject'] and starts==r['starts']
                for a,p in packets.items():
                    verify(p,r[a],m.stream(phase+'N'+a,i),allow)
            rejections = sum((Counter(r['reject']) for r in data),Counter())
            report[phase] = dict(reject=rejections,maxTries=max(r[a]['log']['max'] for r in data for a in 'ADV'))
            for v in ('full','masked'):
                cut = bars[lang][v]
                if stage=='train':
                    assert cut==max(sorted([r[a][v]['S'] for r in data],reverse=True)[1] for a in 'AD')
                out = {}
                for a in 'ADV':
                    z = [r[a][v] for r in data]
                    observed,expected = [[sum(t[key][j]+t[key][j+5] for t in z) for j in range(5)]
                                         for key in ['obs','null']]
                    out[a] = dict(obs=observed,null99=expected,hits=sum(t['S']>cut for t in z),
                                  joint=sum(t['S']>max(b[v] for b in bars.values()) and
                                            t['rank']<=5 and min(t['halves'])>0 for t in z))
                report[phase][v] = out
                if stage=='test' and v=='full':
                    ok &= out['V']['hits']>=24 and max(out[a]['hits'] for a in 'AD')<=3
            print(phase,report[phase],time.perf_counter()-start,flush=True)
    if ok:
        verify(m.eye(),read('eye'),m.stream('eyeN',0),allow,999,1)
    report['eligible'] = ok
    m.save('verified',report)
    print(time.perf_counter()-start)


if __name__=='__main__':
    run()
