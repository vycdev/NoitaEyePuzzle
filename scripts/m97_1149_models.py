"""Literal diverse puzzle encoders; no target data or source scoring."""
from m97_1149_common import *
from functools import lru_cache
@lru_cache(None)
def chart(b,n=83):
    if not b:return tuple(range(n))
    e=next(x for x in range(2*b+1,4*n) if math.gcd(x,n-1)==1)
    z=tuple((pow((x+3*b)%n,e,n)+b*b)%n for x in range(n));assert len(set(z))==n
    return z
@lru_cache(None)
def corpus():return (G/'books/TRAIN11.txt').read_text()
@lru_cache(None)
def lexicon(model):
    if model=='N_WORD':
        seq=re.findall('[a-z]+ ',corpus());freq=collections.Counter(x for x in seq if len(x)>1)
    else:freq=collections.Counter(corpus()[i:i+2] for i in range(len(corpus())-1))
    return tuple(ABC)+tuple(sorted(freq,key=lambda x:(-freq[x],x))[:56])
def tokenize(model,text):
    lex=lexicon(model);by=sorted(range(27,83),key=lambda j:(-len(lex[j]),j));out=[];t=0
    while t<len(text):
        j=next((j for j in by if text.startswith(lex[j],t)),ABC.index(text[t]));out.append(j);t+=len(lex[j])
    return out
@lru_cache(maxsize=64)
def _ca_stream(model,state,H=136):
    out=[]
    if model=='CA_LINEAR':
        z=list(state)
        for _ in range(H):out.append(z[0]);z=[(z[(j-1)%83]+2*z[j]+3*z[(j+1)%83])%83 for j in range(83)]
    elif model=='CA_REV':
        old,z=list(state[:41]),list(state[41:])
        for _ in range(H):
            out.append(z[0]);old,z=z,[(old[j]+z[(j-1)%41]+z[j]*z[j]+3*z[(j+1)%41])%83 for j in range(41)]
    else:
        z=list(state)
        for _ in range(H):
            out.append(sum(z[j]<<(6-j) for j in range(7))%83)
            z=[(30>>(4*z[(j-1)%83]+2*z[j]+z[(j+1)%83]))&1 for j in range(83)]
    return tuple(out)
def ca_stream(model,state,H=136):return _ca_stream(model,tuple(state),H)
@lru_cache(None)
def book_tape():
    vals=[]
    for word in corpus().split():
        h=0
        for c in word:h=(27*h+ABC.index(c)+1)%83
        vals.append(h)
    return vals
@lru_cache(maxsize=16)
def addresses(offset):
    text=corpus();classes=[[] for _ in range(27)];places=[]
    for j in range(len(text)):
        a=ABC.index(text[(offset+j)%len(text)])
        if len(classes[a])<(4 if a<2 else 3):classes[a].append(j);places.append((j,a))
        if len(places)==83:break
    assert len(places)==83
    order={p:j for j,(p,a) in enumerate(sorted(places))}
    return [[order[p] for p in c] for c in classes]
def draw(model,seed):
    rng=random.Random(seed);key={}
    if model.startswith(('H_','N_','T_')) or model in ('B_RUNNING','D_DIFFERENCE'):
        key['sigma']=list(range(83));rng.shuffle(key['sigma'])
    if model=='H_IID':key['tape']=[rng.randrange(12) for _ in range(1027)]
    if model=='T_POLY':key['coefficients']=[rng.randrange(1,83),rng.randrange(83),rng.randrange(83)]
    if model in ('F2','F3','F_WIDE'):
        m=6889 if model=='F_WIDE' else 83;r=3 if model=='F3' else 2
        key['tables']=[[rng.randrange(m) for _ in range(m)] for _ in range(r)]
    if model.startswith('CA_'):
        key['state']=[rng.randrange(2 if model=='CA_RULE30' else 83) for _ in range(82 if model=='CA_REV' else 83)]
    if model=='B_RUNNING':
        M=len(book_tape());key['offset']=rng.randrange(M);key['stride']=rng.choice([u for u in range(1,M) if math.gcd(u,M)==1])
    if model=='B_ADDRESS':key.update(offset=rng.randrange(len(corpus())),u=rng.randrange(1,83),v=rng.randrange(83))
    return key
def encode(model,key,pt,partial=False):
    out=[];off=0;stream=ca_stream(model,key['state']) if model.startswith('CA_') else None
    if model=='B_RUNNING':
        tape=book_tape();stream=[tape[(key['offset']+t*key['stride'])%len(tape)] for t in range(136)]
    sizes=[4,4]+[3]*25;offsets=list(itertools.accumulate([0]+sizes))[:-1]
    bank=addresses(key['offset']) if model=='B_ADDRESS' else None
    for b,row in enumerate(pt):
        off=sum(L[:b])
        raw=[];counters=[0]*27;prev=0
        if model.startswith('F'):
            k=4 if model=='F_WIDE' else 2;m=6889 if k==4 else 83
            for t in range(0,len(row)//k*k,k):
                x,y=(83*row[t]+row[t+1],83*row[t+2]+row[t+3]) if k==4 else row[t:t+2]
                for f in key['tables']:x,y=y,(x+f[y])%m
                raw += [x//83,x%83,y//83,y%83] if k==4 else [x,y]
            if not partial or len(row)==L[b]:raw+=row[len(row)//k*k:]
        else:
            for t,a in enumerate(row):
                if model.startswith('H_'):
                    r=key['tape'][off+t]%sizes[a] if model=='H_IID' else counters[a]
                    z=offsets[a]+r;counters[a]=(r+1+(prev if model=='H_CONTEXT' else 0))%sizes[a]
                elif model.startswith('N_'):z=a
                elif model.startswith('T_'):
                    h=t if model=='T_LINEAR' else sum(c*pow(t,j+1,83) for j,c in enumerate(key['coefficients']))
                    z=(a+h)%83
                elif stream is not None:z=(a+stream[t])%83
                elif model=='B_ADDRESS':
                    z=(key['u']*bank[a][counters[a]]+key['v'])%83;counters[a]=(counters[a]+1)%sizes[a]
                else:
                    assert model=='D_DIFFERENCE';z=(a-prev)%83
                raw.append(z);prev=a
        rr=[]
        for t,z in enumerate(raw):
            if model!='D_DIFFERENCE' and t>=49:z=chart(b)[z]
            rr.append(key['sigma'][z] if 'sigma' in key else z)
        out.append(rr);off+=len(row)
    return out

def inverse(model,key,ct):
    """Independent supplied-key inverse, used only for physical controls."""
    inv={y:x for x,y in enumerate(key.get('sigma',range(83)))};ans=[];off=0
    streams=ca_stream(model,key['state']) if model.startswith('CA_') else None
    if model=='B_RUNNING':
        tape=book_tape();streams=[tape[(key['offset']+t*key['stride'])%len(tape)] for t in range(136)]
    sizes=[4,4]+[3]*25;offsets=list(itertools.accumulate([0]+sizes))[:-1]
    bank=addresses(key['offset']) if model=='B_ADDRESS' else [[o+i for i in range(s)] for o,s in zip(offsets,sizes)]
    for b,row in enumerate(ct):
        off=sum(L[:b])
        iv={y:x for x,y in enumerate(chart(b))};raw=[iv[inv[g]] if t>=49 and model!='D_DIFFERENCE' else inv[g] for t,g in enumerate(row)];p=[];counts=[0]*27;prev=0
        if model.startswith('F'):
            k=4 if model=='F_WIDE' else 2;m=6889 if k==4 else 83
            for t in range(0,len(row)//k*k,k):
                left,right=(83*raw[t]+raw[t+1],83*raw[t+2]+raw[t+3]) if k==4 else raw[t:t+2]
                for f in reversed(key['tables']):left,right=(right-f[left])%m,left
                p += [left//83,left%83,right//83,right%83] if k==4 else [left,right]
            p+=raw[len(row)//k*k:]
        else:
            for t,z in enumerate(raw):
                if model.startswith('H_') or model=='B_ADDRESS':
                    if model=='B_ADDRESS':z=(pow(key['u'],-1,83)*(z-key['v']))%83
                    a=next(j for j,bb in enumerate(bank) if z in bb);r=bank[a].index(z)
                    expected=key['tape'][off+t]%sizes[a] if model=='H_IID' else counts[a]
                    assert r==expected
                    counts[a]=(r+1+(prev if model=='H_CONTEXT' else 0))%sizes[a]
                elif model.startswith('N_'):a=z
                elif model.startswith('T_'):
                    h=t if model=='T_LINEAR' else sum(c*pow(t,j+1,83) for j,c in enumerate(key['coefficients']));a=(z-h)%83
                elif streams is not None:a=(z-streams[t])%83
                else:a=(z+prev)%83
                p.append(a);prev=a
        assert all(0<=a<(83 if model.startswith('N_') else 27) for a in p);ans.append(p);off+=len(row)
    return ans
