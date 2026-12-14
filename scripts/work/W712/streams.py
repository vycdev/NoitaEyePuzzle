"""Model the public integer and float calls. Check every evaluation independently."""
import struct
from deal import C,A,P,ref,schrage,pick


def f(x):
    return struct.unpack('=f',struct.pack('=f',x))[0]


def signed_round(x):
    return -ref.rn(-x,24) if x<0 else ref.rn(x,24)


def fp(x,a,b):
    # Source operations with a store to binary32 after each step.
    a,b=f(a),f(b)
    result=f(a+f(f(b-a)*f(x*C)))
    # Independent fixed point 2^-83. All binary32 operands here are exact in this scale.
    low,high=int(a*ref.UNIT),int(b*ref.UNIT)
    scale=ref.rn(ref.unit(x),24)
    span=signed_round(high-low)
    prod=signed_round(span*scale)
    assert prod%ref.UNIT==0
    check=signed_round(low+prod//ref.UNIT)
    assert result==check/ref.UNIT
    return result


class PM:
    def __init__(self,seed):
        self.initial=seed
        self.s=seed
        self.n=0
        self.trace=[]

    def step(self):
        self.n+=1
        self.s=schrage(self.s)
        assert self.s==self.initial*pow(A,self.n,P)%P
        return self.s

    def integer(self,a,b,law='T'):
        x=self.step()
        j=pick(x,b-a+1,law)
        assert j==ref.pick(x,b-a,law) and 0<=j<=b-a
        self.trace.append([x,a,b,a+j])
        return a+j

    def real(self,a,b):
        x=self.step()
        v=fp(x,a,b)
        self.trace.append([x,f(a),f(b),v])
        return v

    def marker(self):
        check=self.s
        more=[]
        for i in range(1,11):
            check=ref.advance(check%P)
            assert check==self.initial*pow(A,self.n+i,P)%P
            more.append(check)
        return [self.n,self.s,more]


class CRT:
    def __init__(self,seed):
        self.s=seed%(1<<32)
        self.lo=self.s%65536
        self.hi=self.s//65536
        self.n=0
        self.trace=[]

    def step(self):
        self.n+=1
        self.s=(self.s*214013+2531011)&0xffffffff
        # Independently advance via 16-bit limbs.
        carry,self.lo=divmod(self.lo*214013+2531011,65536)
        self.hi=(self.hi*214013+carry)%65536
        assert self.s==self.hi*65536+self.lo
        return self.hi%32768

    def index(self,width,reject):
        while True:
            x=self.step()
            j=x%width
            ok=not reject or x<(32768//width)*width
            assert j==x-int(x/width)*width
            assert ok==(not reject or (x-j)+width<=32768)
            self.trace.append([self.s,x,width,j if ok else None])
            if ok:
                return j

    def marker(self):
        twin=CRT(self.s)
        states=[]
        for _ in range(10):
            twin.step()
            states.append(twin.s)
        return [self.n,self.s,states]


def setup(pm,back=False):
    a=pm.integer(90,120)
    b=pm.integer(150,1040) if back else pm.integer(10,240)
    return [60*a,b]
