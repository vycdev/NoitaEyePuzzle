"""Independent scalar replay. Integers only, including the floating operations.
A unit of 2**-83 suffices for the stored binary64 constant and all products.
No implementation code from the public sources is executed.
"""

MOD = (1 << 31)-1
UNIT = 1 << 83
# The source decimal is 4656612875 / 10**19. Its exponent is -31.
q, rem = divmod(4656612875*UNIT,10**19)
SCALE = q+int(2*rem>10**19 or (2*rem==10**19 and q%2))
assert SCALE.bit_length()==53


def rn(x, bits):
    shift=x.bit_length()-bits
    if shift<=0:
        return x
    truncated=x>>shift
    residue=x-(truncated<<shift)
    half=1<<(shift-1)
    return (truncated+int(residue>half or residue==half and truncated%2))<<shift


def normalize(n, halve=False, floatarg=False):
    if floatarg:
        n=rn(n,24)
    if halve and n>=MOD:
        n//=2
    return n


def advance(s):
    # Mersenne reduction with the zero residue represented by MOD.
    y=(s<<14)+(s<<8)+(s<<7)+(s<<5)+(s<<2)+(s<<1)+s
    r=(y&MOD)+(y>>31)
    return r-MOD if r>MOD else r


def reverse(s):
    # Solve for k such that (s+k*p)/16807 is integral.
    k=(-s*pow(MOD,-1,16807))%16807
    return (s+k*MOD)//16807


def unit(s):
    return rn(s*SCALE,53)


def pick(s,i,kind):
    if kind=='exact':
        return (2*s*i+MOD)//(2*MOD)
    if kind=='floor':
        return s*(i+1)//MOD
    if kind=='T':
        return rn(unit(s)*(i+1),53)>>83
    if kind=='R':
        return rn(rn(unit(s)*i,53)+(UNIT>>1),53)>>83
    if kind=='F':
        return (rn(rn(unit(s),24)*i,24)+(UNIT>>1))>>83
    if kind in ('Math','MathFloor','Rndm'):
        v=rn(unit(s),24)
        if kind!='Rndm':
            # 0.9999999f rounds to 1-2**-23.
            v=rn(v-(v>>23),24)
        if kind=='MathFloor':
            return ((i+1)*v)>>83
        return rn(i*v+(UNIT>>1),53)>>83
    raise ValueError(kind)


def pop(s,n,count,kind):
    # Simulate pick by value then erase by first equal label as VectorRemove does.
    active=list(range(n))
    out=[]
    draws=[]
    for _ in range(count):
        s=advance(s)
        j=pick(s,len(active)-1,kind)
        card=active[j]
        ix=active.index(card)
        active[ix]=active[-1]
        active.pop()
        out.append(card)
        draws.append((s,j))
    return s,active+out[::-1],draws


def more(s,i,kind):
    values=[]
    for _ in range(10):
        s=advance(s)
        values.append((s,unit(s),pick(s,i,kind)))
    return values


def fast_by_pop(arg,n,count,xor):
    # Only the low 31 bits can affect output. Use two 16-bit limbs.
    lower=(arg^xor)%65536
    upper=(arg//65536)%32768
    pool=list(range(n))
    out=[]
    draws=[]
    for _ in range(count):
        carry,lower=divmod(214013*lower+2531011,65536)
        upper=(214013*upper+carry)%32768
        j=upper%len(pool)
        draws.append((upper,j))
        out.append(pool[j])
        pool[j]=pool[-1]
        pool.pop()
    return pool+out[::-1],draws
