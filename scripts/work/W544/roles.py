import json
import subprocess
import time
from screen import eyes, verse, VOW, V, brute, OUT, BULK, write
from replay import parse, encode


def tests():
    controls = json.loads((OUT/'controls.json').read_text())
    for arm,rows in controls.items():
        runs = verse(arm[:2])
        for r,i,n,*_ in rows:
            t = brute(runs[r-1],i,arm[-1])[:n]
            bits = [int(x==V) for x in t]
            y = [list(dict.fromkeys(t)).index(x) for x in t]
            # Make one ordinary symbol carry the prefix label, avoiding adjacent doubles.
            k = next(k for k in range(1,n-1) if not any(bits[k-1:k+2]))
            for expected in [0,1]:
                if expected:
                    y[k] = y[bits.index(1)]
                assert all(a!=b for a,b in zip([66]+y,y))
                assert any(bits[a]!=bits[b] and y[a]==y[b] for a in range(n)
                           for b in range(a))==bool(expected)
                yield ' '.join(map(str,[n,expected]+bits+y))


def run():
    data = ['48',*tests()]
    assert len(data)==49
    ys = eyes()
    data.extend(' '.join(map(str,[len(y)]+y)) for y in ys)
    for lang in ['EN','FI']:
        for tags,seq in zip(parse(lang),verse(lang)):
            assert seq==[4*ord(c)+j for c,j in tags]
            data.append(' '.join(map(str,[len(seq)]+[2*ord(c)+int(c in VOW) for c,j in tags])))
    out = subprocess.check_output([BULK/'roles'],input='\n'.join(data)+'\n',text=True)
    lines = iter(out.splitlines())
    results = {}
    for arm in ['ENV','ENC','FIV','FIC']:
        d = {'longest_free':int(next(lines)),'panels':[]}
        tags = list(parse(arm[:2]))
        for y in ys:
            a = list(map(int,next(lines).split()))
            valid,short,cut,lo,hi,err,fit,r,i = a
            assert valid+short+cut==sum(map(len,tags)) and lo>max(y.count(x) for x in y)
            t = encode(tags[r-1][i:i+135],arm[-1])[:len(y)]
            assert len(t)==len(y) and t[-1]!='V'
            assert err==sum(min(sum((x==g and (z=='V')==b) for x,z in zip(y,t))
                                for b in (True,False)) for g in set(y))
            d['panels'].append(a)
        results[arm]=d
        print(arm,d)
    assert next(lines,None) is None
    write('roles',results)


if __name__=='__main__':
    tic = time.perf_counter()
    run()
    print(time.perf_counter()-tic)
