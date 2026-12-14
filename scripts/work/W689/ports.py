"""W689. Run from repository root with -B after build.sh. No third-party modules."""
import csv
import ctypes as C
import itertools as it
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from random import Random
from struct import Struct

OUT = Path('results/work/W689')
GEN = Path('generated/work_W689')
ORDER = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
MOD, S = 2147483647, 234899046
DEALS = (50,80,36,76,63,34,27,77,33)
WINDOWS = [(i,True) for i in [2,9,27,0]]+[(i,False) for i in [2,9,27]]
KS = [.5,0.,1.]
lib = C.CDLL(str(GEN/'physical.dylib'))
p,i,f = C.c_char_p, C.c_int, C.c_float
lib.uniform.argtypes, lib.uniform.restype = [i], f
lib.sample82.argtypes = [p,i,f,f]
lib.emit.argtypes = [p,i,i,p,i,i,C.c_bool,f,i]
lib.image.argtypes = [p,i,p,i,i,C.c_bool,f,i,C.POINTER(C.c_ubyte)]
lib.image.restype = None


def write(name, obj):
    (OUT/name).write_text(json.dumps(obj, ensure_ascii=False, indent=1)+'\n')


def decks():
    record=json.loads(Path('results/work/W671/deck.json').read_text())
    assert (record['initial_state'],record['p'],record['multiplier'])==(S,MOD,16807)
    d=list(range(83))
    inv=d.copy()
    result={}
    s=S
    for step,j in enumerate(range(82,0,-1),1):
        s=16807*s%MOD
        q=(j*s+MOD//2)//MOD
        d[j],d[q]=d[q],d[j]
        # Independent jump from origin, rounding by comparing doubled remainder.
        z=S*pow(16807,step,MOD)%MOD
        a,b=divmod(z*j,MOD)
        r=a+(2*b>MOD)
        inv=[r if v==j else j if v==r else v for v in inv]
        assert q==r==record['j'][step-1] and s==z==record['raw_draws'][step-1]
        assert all(inv[c]==v for v,c in enumerate(d))
        if step>=9:
            assert tuple(d[74:])==DEALS==tuple(record['c0_by_id'])
            result[step]=(bytes(d),s)
    assert d==record['deck'] and s==278659395==record['state_after_shuffle']
    return result


DECK=decks()


def states(s,n):
    for _ in range(n):
        a,b=divmod(s,127773)
        z=16807*b-2836*a
        s=s*16807%MOD
        assert s==(z if z>0 else z+MOD)
        yield s


def wires():
    by={k:[] for k in ORDER}
    with open('data/derived/trigrams.csv') as file:
        for row in csv.DictReader(file):
            digits=[int(v) for v in row['digits_base5']]
            a,b,c=digits
            assert max(digits)<5 and min(digits)>=0
            v=25*a+5*b+c
            col=by[row['message']]
            assert 0<=v<83 and v==int(row['value']) and len(col)==int(row['index'])
            col.append(v)
    doc=json.loads(Path('data/derived/messages.json').read_text())['messages']
    raw=[bytes(doc[k]['values']) for k in ORDER]
    rebuilt=[bytes(by[k]) for k in ORDER]
    assert raw==rebuilt and sum(map(len,raw))==1036
    assert all(v[:3]==bytes([deal,66,5]) for v,deal in zip(raw,DEALS))
    return raw,rebuilt


def alphabet(size, first):
    a=LETTERS[:size-1]
    return ' '+a if first else a+' '


@lru_cache(None)
def prose(size):
    title={27:'english_pg5186',30:'finnish_pg7000'}[size]
    raw=Path('data/reference_texts/kalevala_'+title+'.txt').read_text()
    return re.sub('[^'+LETTERS[:size-1]+']+', ' ', raw.upper())


def frame(m,start):
    return bytes([DEALS[m],66,5][:start])


def turns(size,scaled):
    return [83*x//size if scaled else x for x in range(size)]


def encode(spec, prefix, ranks, native):
    stop,span,keep,k,size,scaled=spec
    deck,seed=DECK[stop]
    result=bytearray(prefix)
    for t,(x,s) in enumerate(zip(ranks,states(seed,len(ranks)))):
        r=turns(size,scaled)[x]
        prev=result[-1]
        body=bytes(result[len(prefix):])
        if native:
            val=lib.emit(deck,r,prev,body,t,span,keep,k,s)
        else:
            val=pyimage(deck,prev,body,span,keep,k,s,[r])[0]
        result.append(val%83)
    return bytes(result)


def physical(deck,prev,body,span,keep,k,s):
    out=(C.c_ubyte*83)()
    lib.image(deck,prev,body,len(body),span,keep,k,s,out)
    return bytes(out)


def single(x):
    return f(x).value


def draw(s):
    v=single(s*4.656612875e-10)
    assert lib.uniform(s)==v
    return v


BASE=single(1/82)


def pick(weights,u):
    total=0.
    for w in weights:
        total=single(total+w)
    if not total:
        return -2   # IEEE 0 * infinity -> NaN, no successful comparison
    factor=single(1/total)
    for j,w in enumerate(weights):
        prob=single(w*factor)
        if u<=prob:
            return j
        u=single(u-prob)
    return -1


def pyimage(deck,prev,body,span,keep,k,s,rotations=range(83)):
    # Delete once, then rotate the 82 survivors, collapsing two possible
    # origins onto one. Count occurrences by label instead of by rotated slot.
    hole=deck.index(prev)
    row=deck[:hole]+deck[hole+1:]
    history=(body if keep else body[-span:]).replace(bytes([prev]),b'')
    seen=Counter(history[-span:])
    by_label={}
    for c,count in seen.items():
        w=BASE
        for _ in range(count):
            w=single(w*k)
        by_label[c]=w
    vals=[by_label.get(c,BASE) for c in row]
    u=draw(s)
    choices=[]
    constant=pick(vals,u) if len(set(vals))==1 else None
    for r in rotations:
        j=(r-(r>hole))%82
        slot=pick(vals[j:]+vals[:j],u) if constant is None else constant
        choices.append(row[(j+max(slot,0))%82]+83*max(-slot,0))
    return bytes(choices)


def masks(matrix,size,scaled):
    # matrix[t] has a bit per *rotation* compatible with this observed label.
    bank=turns(size,scaled)
    return [sum(1<<j for j,r in enumerate(bank) if row>>r&1) for row in matrix]


def inspect(line,start,stop,span,keep,k,other,counts):
    deck,seed=DECK[stop]
    result=[]
    for t,s in enumerate(states(seed,len(line)-start)):
        end=start+t
        native=physical(deck,line[end-1],line[start:end],span,keep,k,s)
        replay=pyimage(deck,other[end-1],other[start:end],span,keep,k,s)
        assert replay==native,(end,stop,span,keep,k,native,replay)
        counts['events']+=1
        counts['tested_rotations']+=83
        counts['fallbacks']+=sum(v>=83 for v in native)
        counts['zero_sums']+=sum(v>=166 for v in native)
        result.append(sum(1<<r for r,v in enumerate(native) if v%83==line[end]))
    return result
