"""Independent checks of supplied packet measurements and sealed row streams."""
from collections import Counter
from fractions import Fraction
import hashlib,json,math
from measures import OPEN

def lag_oracle(S):
    out=[0]*64;op=[0]*64
    for i,a in enumerate(S):
        for b in S[i+1:]:
            stop=min(len(a),len(b));mismatch=next((j for j in range(stop) if a[j]!=b[j]),stop)
            if not 0<mismatch<stop:continue
            for j in range(mismatch+1,min(stop,mismatch+65)):
                t=j-mismatch-1;op[t]+=1;out[t]+=a[j]==b[j]
    return out,op

def scalar_oracle(S,H):
    restricted=[set() for _ in S]
    for h in H:
        restricted[h['i']].update(range(h['start'],h['end']))
        restricted[h['j']].update(range(h['other_start'],h['other_end']))
    def chi(data,k):
        c=Counter(data);n=len(data);return Fraction(k*sum(v*v for v in c.values())-n*n,n) if n else None
    raw=[];body=[];other=[];bp=[];rp=[];ec=Counter();wc=Counter();groups=[]
    for i,s in enumerate(S):
        group=[]
        for p,v in enumerate(s):
            raw.append(v)
            if p>=OPEN[i]:
                body.append(v);group.append(v);(ec if i%2==0 else wc)[v]+=1
                if p not in restricted[i]:other.append(v)
                if p+1<len(s):
                    bp.append((v,s[p+1]))
                    if p not in restricted[i] and p+1 not in restricted[i]:rp.append((v,s[p+1]))
        groups.append(group)
    n=len(body);inter=Fraction(0)
    for i,a in enumerate(groups):
        for b in groups[i+1:]:
            x=Counter(a);y=Counter(b)
            inter+=2*sum((Fraction(x[v])-Fraction(len(a),83))*(Fraction(y[v])-Fraction(len(b),83)) for v in range(83))
    def ranks(counter):
        vals=[counter[x] for x in range(83)];return [sum(q<v for q in vals)+(sum(q==v for q in vals)-1)/2 for v in vals]
    e,w=ranks(ec),ranks(wc);mean=41
    denominator=math.sqrt(sum((v-mean)**2 for v in e)*sum((v-mean)**2 for v in w))
    rho=sum((x-mean)*(y-mean) for x,y in zip(e,w))/denominator if denominator else None
    return {'flatness':chi(raw,83),'b':chi(body,83),'bc':chi(other,83),'T_b':chi(bp,83*82),'T_bc':chi(rp,83*82),'EW_b':rho,'C6':inter*83/n if n else None,'doubles':sum(s[k]==s[k+1] for s in S for k in range(len(s)-1))}

def check(packet,H,measurement):
    x=scalar_oracle(packet['S'],H)
    for k,v in x.items():
        a=measurement[k]
        if v is None:assert a is None,k
        elif k=='EW_b':assert abs(a-v)<1e-12,(k,a,v)
        else:assert a==v,(k,a,v)
    count,op=lag_oracle(packet['S']);assert count==measurement['lag_counts'] and op==measurement['opportunities']

def dump(rows,path):
    digest=hashlib.sha256();seen=set()
    with open(path,'w') as f:
        for r in rows:
            k=(r['trial'],r['id'],r['control']);assert k not in seen;seen.add(k)
            line=json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n';f.write(line);digest.update(line.encode())
        f.write(json.dumps({'footer':{'rows':len(rows),'sha256':digest.hexdigest()}},sort_keys=True)+'\n')
def load(path,expected):
    h=hashlib.sha256();rows=[];seen=set()
    with open(path) as f:
        for line in f:
            x=json.loads(line)
            if 'footer' in x:
                assert x['footer']['rows']==len(rows) and x['footer']['sha256']==h.hexdigest()
                assert not f.read();break
            h.update(line.encode());k=(x['trial'],x['id'],x['control']);assert k not in seen;seen.add(k);rows.append(x)
        else:raise AssertionError('missing footer')
    assert seen==expected
    return rows
