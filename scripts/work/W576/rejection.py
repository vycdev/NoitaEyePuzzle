"""Fresh W3 calibration audit. Keep sampled counts under generated/."""
from distribution import *
import struct

def sample(s,e,i):
    g=hashlib.sha256(f'W576|orders|{i}'.encode()).digest()
    n=131072
    args=list(struct.unpack('>8I',g))+[n,len(s),-1 if e is None else e]+list(s)
    lines=subprocess.check_output([str(TMP/'orders')],input=' '.join(map(str,args))+'\n',text=True).splitlines()
    a,b,c=lines[0].split()
    assert int(a)==n
    h=Counter()
    for line in lines[1:]:
        r,z,m=map(int,line.split())
        h[r,z]=m
    assert sum(h.values())==n
    div=math.prod(math.factorial(m) for m in Counter(zip(s,s[1:])).values())
    orders=math.prod(math.factorial(m) for m in Counter(s[:-1]).values())
    expected=support.count(s)*div/orders
    sd=math.sqrt(n*(1-expected))/expected
    return dict(n=n,tries=int(b),accept=n/int(b),expected=expected,
                deviation=(int(b)-n/expected)/sd,seconds=float(c),hist=support.histogram(h))

if __name__=='__main__':
    x,_,runs=old.load()
    draw=old.n_sampler(x,runs)
    start=time.monotonic()
    for i in range(25):
        seq=packet(x,runs) if i==24 else draw(rng('N',i))
        z=sample(seq[11],None,i)
        (TMP/f'orders{i}.json').write_text(json.dumps(z,separators=(',',':'))+'\n')
        print(i,len(z['hist']),z['deviation'],time.monotonic()-start,flush=True)
