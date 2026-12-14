"""Independent bank replay. Compare all scores exactly by integer products."""
from collections import Counter
import hashlib
import json
from math import comb, prod
import subprocess
import sys
import time

import audit665 as a


def factors(book):
    num,den = a.model(book)
    # Cube of contexts in lexical order. The dictionary values are
    # pre-incremented so no floating-point scores are needed here.
    return ({k:v+1 for k,v in num.items()},{k:v+26 for k,v in den.items()})


def raw(text,model):
    f,g = model
    r = range(len(text)-3)
    return (prod(f.get(text[j:j+4],1) for j in r),
            prod(g.get(text[j:j+3],26) for j in r))


def validate_threshold(book,n,tables,op):
    i,j = op['coord']
    cutoff = book[i][j:j+n]
    u,v = raw(cutoff,tables)
    f,g = tables
    for name,ids in [('cal',range(17,25)),('test',range(25,51))]:
        less = equal = above = 0
        for idx in ids:
            seq = book[idx]
            num = [f.get(x,1) for x in (seq[j:j+4] for j in range(len(seq)-3))]
            den = [g.get(x,26) for x in (seq[j:j+3] for j in range(len(seq)-3))]
            a1,b1 = v*prod(num[:n-3]),u*prod(den[:n-3])
            for s in range(len(seq)-n+1):
                if s:
                    a1 = a1//num[s-1]*num[s+n-4]
                    b1 = b1//den[s-1]*den[s+n-4]
                less += a1<b1
                equal += a1==b1
                above += a1>b1
        total = less+equal+above
        assert op[name]==[equal+above,total]
        if name=='cal':
            assert less<=total//20<less+equal
    return cutoff


def ci_check(k,bounds):
    # Evaluate integer binomial polynomials on either side of each endpoint.
    scale = 10**9
    for hits,p in [(k, bounds[1]),(1024-k,1-bounds[0])]:
        if hits==1024:
            assert p==1
            continue
        def sign(u):
            # Lower tail for Bin(1024,u/scale) against 1/320.
            val = sum(comb(1024,i)*u**i*(scale-u)**(1024-i) for i in range(hits+1))
            return val*320-scale**1024
        z = round(scale*p)
        assert sign(z-1)>0 and sign(z+1)<0


def check(n,book,tables):
    cpu = time.process_time()
    res = json.loads((a.OUT/f'bank{n}.json').read_text())
    bulk = (a.BULK/f'bank{n}.json').read_bytes()
    assert hashlib.sha256(bulk).hexdigest()==res['sha256']
    cutoff = validate_threshold(book,n,tables,res['operating'])
    u,v = raw(cutoff,tables)
    for name,limits in res['ci'].items():
        ci_check(res['prefixes']['1024'][name],limits)
    prefixes = {m:Counter() for m in res['prefixes']}
    far_all = Counter()
    far_bank = Counter()
    total = Counter()
    from25 = sum(len(book[i])-n+1 for i in range(25,51))
    with subprocess.Popen([a.BULK/'redraw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as pipe:
        for i,(r,s,idx,w,_,_,wx,wc,row) in enumerate(json.loads(bulk)):
            z = a.stream('bank-start',n,i).randrange(from25)
            assert z==s+sum(len(book[j])-n+1 for j in range(25,r))
            x = book[r][s:s+n]
            state = a.stream('bank-twins',n,i).getstate()[1]
            assert state[-1]==624
            pipe.stdin.write((x+' '+' '.join(map(str,state[:-1]))+'\n').encode())
            pipe.stdin.flush()
            block = pipe.stdout.read(1024*n).decode()
            assert len(block)==1024*n
            src,den = raw(x,tables)
            best,bden = 0,1
            f = Counter()
            c = Counter()
            for b in range(1,1025):
                y = block[(b-1)*n:b*n]
                num,d = raw(y,tables)
                over = num*den-d*src
                passes = num*v>=u*d
                c['same'] += y==x
                c['pass'] += passes
                c['better'] += over>0
                c['equal'] += over==0
                if (passes or over>=0) and sum(h!=k for h,k in zip(x,y))*4>=n:
                    f['pass'] += passes
                    f['at_least'] += over>=0
                    f['better'] += over>0
                if num*bden>best*d:
                    best,bden = num,d
                    top,winner = b,y
                if b in (1,16,256,1024):
                    p = prefixes[str(b)]
                    p['pass'] += c['pass']>0
                    p['better'] += c['better']>0
                    p['at_least'] += c['better']+c['equal']>0
                    p['equal'] += c['better']==0 and c['equal']>0
                    p['same'] += x==winner
                    p['changed_at_least'] += c['better']+c['equal']>c['same']
            assert idx==top and winner==''.join(a.ALPH[h] for h in bytes.fromhex(w))
            assert dict(c)==row
            assert wx==(best*den>src*bden)-(best*den<src*bden)
            assert wc==(best*v>u*bden)-(best*v<u*bden)
            total.update(c)
            far_all.update(f)
            for name in ('pass','better','at_least'):
                far_bank[name] += f[name]>0
                far_all[name] += 0
        pipe.stdin.close()
        assert pipe.wait()==0
    assert res['prefixes']==prefixes and res['pooled']==total
    obj = dict(far_banks=far_bank,far_twins=far_all,checked=i+1)
    (a.OUT/f'distance{n}.json').write_text(json.dumps(obj,sort_keys=True)+'\n')
    print(n,obj,'audit CPU',time.process_time()-cpu,flush=True)


if __name__ == '__main__':
    text = a.parse()
    model = factors(text)
    for n in map(int,sys.argv[1:]):
        check(n,text,model)
