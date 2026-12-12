from replay import *

def wire(s,r):
    names=sorted(set(s))
    key=dict(zip(names,r.sample(range(83),len(names))))
    return bytes(key[x] for x in s)

def test(fn,words,mode,g):
    row=[(w,i) for i,w in enumerate(words)]
    s,cuts,_=tape(row,mode)
    assert len(s)==37 and cuts[0]==0 and cuts[28]==2
    counts,hits=tally(fn,[encode(words)],g,True)[mode]
    assert (counts,[list(z) for z in hits])==recount([row],mode,g)
    return counts,chart(s,g)

def run(fn,r):
    root='ABCDEFGHI'
    bridge='JKLMNOPQRJKLMNOPQRJ'
    for k in (5,6,9):
        final=list(root)
        for i,j in enumerate(([1,3,6,8] if k==5 else [1,3,6] if k==6 else [])):
            final[j]='STUV'[i]
        words=[root,bridge,''.join(final)]
        g=wire(''.join(words),r)
        for mode in (0,1):
            c,status=test(fn,words,mode,g)
            assert status==(True,k>=6,True,k>=6,None)
            assert c[2]==c[7]==c[8]==(k>=6) and c[10]==(k==9)
            if k==6:
                broken=bytearray(g)
                broken[28+3]=g[28+1]
                b,status=test(fn,words,mode,bytes(broken))
                assert b[7]==1 and b[8]==0 and status[-1]==31
            if k==9:
                b,status=test(fn,[root,bridge,'ABCDXFGHI'],mode,g)
                assert b[2]==0 and status[-1]==32
    # A and AA share their letter but must be different source tokens.
    word='ABCDAAFGHI'
    words=[word,bridge,word]
    s=tape([(w,i) for i,w in enumerate(words)],1)[0]
    g=wire(s,r)
    assert g[0]!=g[4] and test(fn,words,1,g)[0][10]==1
    damaged='ABCDAAAFGHI'
    d,status=test(fn,[word,bridge,damaged],1,g)
    assert d[2]==0 and status[-1]==32

if __name__=='__main__':
    start=time.monotonic()
    fn=native()
    for i in range(32): run(fn,rng('stress',i))
    save('controls.json',dict(renamings=32,comparisons=32*12,seconds=time.monotonic()-start))
