"""No Eye inputs. Plant, replay and reject incompatible pairs before screening."""
from common import *

engines=[Engine(s) for s in ('clauses','domains')]
single=np.array([0],np.int32)
counts={}


def add(tag,n=1):
    counts[tag]=counts.get(tag,0)+n


def oracle(e,n):
    # Enumerate *all* tapes. Direct restricted-growth pattern equality.
    x=e[::4]
    target=tuple(map(x.index,x))
    a,b=e[2::4],e[3::4]
    clocks=e[1::4]
    valid=0
    for tape in it.product(range(2),repeat=n):
        z=bytes((a,b)[tape[t]][i] for i,t in enumerate(clocks))
        valid+=tuple(map(z.index,z))==target
    add('tapes',1<<n)
    add('small_yes' if valid else 'small_no')
    for eng in engines:
        assert (eng.decide(e,n) is not None)==bool(valid)
    return valid


def check(c,pair,m,wires,positive,fixed_expected,late=None):
    tab=[tables(c,w) for w in wires]
    fixed=ROWS[c.name][1]
    prev=None
    for eng in engines:
        both=b''
        for x,w,T in zip(pair,wires,tab,strict=True):
            e=events(eng.name,x,m,T[eng.j])
            q=eng.scan(x,single,m,T[eng.j],fixed)[0]
            assert q[1]==64
            if fixed_expected:
                assert q[0]==64
            assert evaluate(e[:4*int(q[0])],fixed) is not None
            if q[0]<64:
                assert evaluate(e[:4*(int(q[0])+1)],fixed) is None
            sol=eng.decide(e,64)
            assert sol is not None
            replay(c,[w],[x],m,e,sol)
            both+=e
        if prev is None:
            prev=both
        assert both==prev
        sol=eng.decide(both,64)
        assert (sol is not None)==positive
        if positive:
            replay(c,wires,pair,m,both,sol)
            if fixed_expected:
                replay(c,wires,pair,m,both,fixed)
        if late:
            short=both[:4*late]+both[256:256+4*late]
            assert eng.decide(short,late) is not None
    for i in [0,1]:
        oracle(prev[256*i:256*i+32],8)
    oracle(prev[:32]+prev[256:288],8)


def plants():
    data=books()
    for lang,(text,idx,classes) in data.items():
        for arm in ('fixed','free'):
            r=rng('plant:'+lang+':'+arm)
            for i,c in enumerate(CELLS):
                m=classes[(i+(3 if arm=='free' else 0))%9]
                cols=r.sample(range(82),len(m))
                pair=[text[j:j+64] for j in (r.choice(idx),r.choice(idx))]
                tape=ROWS[c.name][1] if arm=='fixed' else bytes(r.randrange(2) for _ in range(64))
                wires=[physical(c,c.frame(p),x,m,cols,tape) for p,x in zip((0,6),pair)]
                check(c,pair,m,wires,True,arm=='fixed')
                add(lang+'_'+arm)
                # Same supplied text, common columns and individually feasible
                # switches. Force conflicting choices at clock 63 only.
                flipped=tape[:-1]+bytes([1-tape[-1]])
                alt=physical(c,c.frame(6),pair[0],m,cols,flipped)
                if alt[-1]==wires[0][-1]:
                    add('last_row_tie')
                else:
                    check(c,[pair[0]]*2,m,[wires[0],alt],False,False,63)
                    add('impossible_last')
                # Both fixed sides legal. Distinct first letters in one column.
                y=bytes((v+1)%len(m) for v in pair[0])
                newcols=cols[-1:]+cols[:-1]
                wx=physical(c,c.frame(0),pair[0],m,cols,ROWS[c.name][1])
                wy=physical(c,c.frame(6),y,m,newcols,ROWS[c.name][1])
                check(c,[pair[0],y],m,[wx,wy],False,True)
                add('impossible_column')
                # Directly compare first-failure boundaries on corrupted data.
                for j in range(40):
                    k=r.randrange(1,64)
                    w=bytearray(wires[0])
                    a=c.start+k
                    w[a]=r.choice([z for z in range(83) if z not in w[a-1:a+2]])
                    T=tables(c,w)
                    for eng in engines:
                        f,u=map(int,eng.scan(pair[0],single,m,T[eng.j],ROWS[c.name][1])[0])
                        e=events(eng.name,pair[0],m,T[eng.j])
                        assert u>=k
                        assert evaluate(e[:4*f],ROWS[c.name][1]) is not None
                        if f<64:
                            assert evaluate(e[:4*(f+1)],ROWS[c.name][1]) is None
                        assert eng.decide(e[:4*u],u) is not None
                        if u<64:
                            assert eng.decide(e[:4*(u+1)],u+1) is None
                        if not eng.j:
                            ref=f,u
                        assert (f,u)==ref
                    add('mutations')


def short():
    # A clock where the same character forces k=1, and its converse at
    # another letter on that same clock.
    assert oracle(bytes([0,0,1,2,0,0,3,2]),1)==1
    assert oracle(bytes([0,0,1,2,0,0,3,2,1,0,4,5,1,0,4,6]),1)==0
    # Three letters share only two possible columns.
    assert oracle(bytes([0,0,1,2,1,1,1,2,2,2,1,2]),3)==0
    r=rng('short')
    for n in range(1,11):
        for j in range(96):
            m=r.randint(2,7)
            k=[r.randrange(2) for _ in range(n)]
            data=bytearray()
            for s in range(1+j%2):
                for t in range(n):
                    x=r.randrange(m)
                    z=[r.randrange(m),r.randrange(m)]
                    if j%4<2:
                        z[k[t]]=x
                    data.extend([x,t,*z])
            oracle(bytes(data),n)


if __name__=='__main__':
    short()
    plants()
    print(counts)
    save('controls',dict(counts=counts,cpu_s=time.process_time()))
