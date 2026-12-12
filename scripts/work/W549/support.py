"""Universal repertoire certificates. All selection is Boolean, no key output."""
import subprocess
import itertools
from collections import Counter
import time
from native import compile_helper
import trial
import audit

P = [trial.HEAD,trial.HEAD+'0123456789.,!?;:-\'"()/',trial.HEAD+'0123456789.,!?;:-\'"()/abcdefghijklmno']
assert list(map(len,P))==[30,52,67]
CLS = bytes(sum(c not in p for p in P) for c in trial.ABC)
K = 10000
B = 6889+83
ALL = (1<<K)-1


def compile_support():
    return compile_helper('support')


def signed_index(f,amount):
    if amount>=0 or f=='C':
        return amount%K
    return int(''.join(str(-int(c)%10) for c in str(-amount).zfill(4)))


def images(binary,f,maps):
    data = subprocess.check_output([str(binary),f,''.join(str(x) for x in CLS)])
    assert len(data)==K*B
    for label,table in maps.items():
        if label[0]!=f or label[-1]!='N':
            continue
        key = signed_index(f,-int(label[1:-1]))
        start = key*B
        for src,plain in table.items():
            col = 83*src[0]+src[1] if len(src)==2 else 6889+src[0]
            assert data[start+col]==max(CLS[x] for x in plain)
    return data


def columns(data,level):
    # A byte per key is faster to transpose using slicing. Pack bits by
    # taking every eighth key and adding disjoint shifted bytes.
    tr = bytes(int(x<=level) for x in range(256))
    def mask(x):
        v = data[x::B].translate(tr)
        return sum(int.from_bytes(v[j::8],'little')<<j for j in range(8))
    return [mask(x) for x in range(B)]


def blocks(seq):
    return ([6889+x for x in seq],
            [83*x+y for x,y in zip(seq,seq[1:])],
            [83*y+x for x,y in zip(seq,seq[1:])])


def costs(cols,limit=ALL):
    # Binary parallel counters. Each bit position follows one translation.
    bits = []
    for mask in cols:
        carry = limit ^ (mask&limit)
        for j,x in enumerate(bits):
            if not carry:
                break
            bits[j] = x^carry
            carry &= x
        if carry:
            bits.append(carry)
    return bits


def hist(bits):
    # Split by binary digit and retain only multiplicities.
    nodes = {0:ALL}
    for j,b in enumerate(bits):
        nextnodes = {}
        for v,m in nodes.items():
            if m&b:
                nextnodes[v+(1<<j)] = m&b
            if m&~b:
                nextnodes[v] = m&~b
        nodes = nextnodes
    return {i:bin(x).count('1') for i,x in sorted(nodes.items())}


def paths(single,pair,whole=ALL):
    # State j holds all translations permitting <=j misses up to this site.
    two,one = [],[whole]
    for i,ok in enumerate(single):
        row = []
        for j in range(len(one)+1):
            v = one[j-1] if j else 0
            if j<len(one):
                v |= one[j]&ok
            if i:
                v |= two[min(j,len(two)-1)] & pair[i-1]
                if j:
                    v |= two[min(j-1,len(two)-1)]
            row.append(v)
            if v==whole:
                break
        assert row[-1]==whole
        two,one = one,row
    return one


def path_hist(masks):
    prev,out = 0,{}
    for i,mask in enumerate(masks):
        assert prev&mask==prev
        if mask!=prev:
            out[i]=bin(prev^mask).count('1')
        prev=mask
    return out


def pooled(rows):
    # Sum panel minima at fixed translation with a binary counter.
    return hist(costs(mask for row in rows for mask in row[:-1]))


def scalar(single,pair):
    d = [0]*(len(single)+1)
    for i in reversed(range(len(single))):
        d[i]=d[i+1]+(not single[i])
        if i<len(pair):
            d[i]=min(d[i],d[i+2]+(not pair[i]))
    return d[0]


def exhaustive(s,p):
    if len(s)<2:
        return int(bool(s) and not s[0])
    return min((not s[0])+exhaustive(s[1:],p[1:]),(not p[0])+exhaustive(s[2:],p[2:]))


def tiny():
    count=0
    for n in range(1,8):
        for bits in itertools.product((0,1),repeat=2*n-1):
            s,p=bits[:n],bits[n:]
            assert exhaustive(s,p)==scalar(s,p)==paths(s,p,1).index(1)
            count+=1
    return count


def controls(data,f):
    # Positive corpus witnesses at known translations, also reverse from
    # their supplied ciphertext without exposing translations from real data.
    count = 0
    for seq in trial.verse():
        for k in (0,5555,4649,9194,1234,9876):
            for n in (128,129):
                for rev in (0,1):
                    sample = seq[:n]
                    pair = []
                    for i in range(0,n-1,2):
                        a,b = sample[i:i+2]
                        v = audit.direct(83*b+a if rev else 83*a+b,k,f=='D',6889)[0]
                        pair.extend(divmod(v,83)[::-1] if rev else divmod(v,83))
                    if n%2:
                        pair.append(audit.direct(sample[-1],k,f=='D',83)[0])
                    s,a,b = blocks(pair)
                    cols = (b if rev else a)[::2]+(s[-1:] if n%2 else [])
                    assert all(data[k*B+x]==0 for x in cols)
                    count+=1
    return count


def study(c,packet,printed):
    histograms = {name:[] for name in ('N','R','either','tile')}
    allcols = {name:[] for name in ('N','R','either')}
    frontier,free = [],[]
    for s,a,b in packet:
        single = [c[x] for x in s]
        normal,reverse = [[c[x] for x in t] for t in (a,b)]
        both = [x|y for x,y in zip(normal,reverse)]
        for label,t in zip(allcols,(normal,reverse,both)):
            row=t[::2]+(single[-1:] if len(s)%2 else [])
            allcols[label].extend(row)
            histograms[label].append(hist(costs(row)))
        dp=paths(single,both)
        frontier.append(dp)
        histograms['tile'].append(path_hist(dp))
        free.append(([bool(x&printed) for x in single],[bool(x&printed) for x in both]))
    for label,t in allcols.items():
        histograms[label].append(hist(costs(t)))
    histograms['tile'].append(pooled(frontier))
    for rows in histograms.values():
        assert all(sum(h.values())==K for h in rows)
    return histograms,free


def replay(data,packet,level,distributions):
    # Independent scalar route. Distance histogram from the opposite end.
    tally = [[Counter() for _ in range(10)] for _ in range(4)]
    for start in range(0,len(data),B):
        v = data[start:start+B]
        summed = [0]*4
        for j,(s,a,b) in enumerate(packet):
            first = [v[x]<=level for x in a]
            last = [v[x]<=level for x in b]
            anypair = [x or y for x,y in zip(first,last)]
            units = [v[x]<=level for x in s]
            counts = [t[0::2].count(False)+(len(s)%2 and not units[-1]) for t in (first,last,anypair)]
            counts.append(scalar(units,anypair))
            for i,n in enumerate(counts):
                tally[i][j][n]+=1
                summed[i]+=n
        for i,n in enumerate(summed):
            tally[i][-1][n]+=1
    assert tally==list(distributions.values())


def main():
    start = time.perf_counter()
    binary = compile_support()
    maps,_ = audit.transforms()
    result = dict(tiny=tiny(),plants={},floors={},printed={})
    packet = [blocks(row[2:]) for row in audit.carriers()]
    free = {}
    for family in 'DC':
        data = images(binary,family,maps)
        result['plants'][family]=controls(data,family)
        assert max(data)==3
        printed = sum(1<<x for x in {signed_index(family,t) for t in [5555,-5555,4649,-4649,9194,-9194]})
        for l,p in enumerate(P):
            label=family+str(len(p))
            c = columns(data,l)
            distributions,free[label] = study(c,packet,printed)
            replay(data,packet,l,distributions)
            floors={k:[min(h) for h in rows] for k,rows in distributions.items()}
            result['floors'][label]=floors
            trial.save(trial.OUT/(label+'.json'),distributions)
            print(label,floors,flush=True)
        for l in (-1,3):
            c=[ALL if l==3 else 0]*B
            test,_=study(c,packet,printed)
            want = [0 if l==3 else (len(s)+1)//2 for s,_,_ in packet]
            assert all(row==[{n:K} for n in want+[sum(want)]] for row in test.values())
    for p in P:
        d,c = [free[f+str(len(p))] for f in 'DC']
        joined=[tuple([u or v for u,v in zip(x,y)] for x,y in zip(a,b)) for a,b in zip(d,c)]
        for f,group in zip(('D','C','DC'),(d,c,joined)):
            answer=[scalar(s,t) for s,t in group]
            assert answer==[paths(s,t,1).index(1) for s,t in group]
            result['printed'][f+str(len(p))]=answer
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'support.json',result)
    print(result['printed'],result['seconds'])


if __name__=='__main__':
    main()
