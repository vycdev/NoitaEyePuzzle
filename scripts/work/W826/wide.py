"""Follow-up 6. Four-bit lookup development with generated ranks only."""
import subprocess
from collections import Counter
import sys
from model import GEN, split, save, prepare, rng, sd, base
from controls import plant
from lookup import call, valid


def simulated(cid,law):
    c,js,m,a,u,v,b = plant(cid,tag='wide',depth=4)
    r = rng('wide',cid,law)
    f = [r.randrange(c.A) for _ in range(16)]
    ys = []
    per = {():a}
    for s in js:
        h = 0
        y = []
        for t,x in enumerate(s):
            if law=='random':
                row = per.setdefault(tuple(s[:t]),r.randrange(c.A))
            else:
                row = (c.tape[t]+f[h])%c.A if t else a
            y.append(c.F[row][x])
            h = (h*2+b[x])%16
        ys.append(y)
    w = [sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
    ranks,rec = split(c,w)
    assert ranks==ys and rec['status']=='pass'
    return c,ys,f


def dev(proc):
    rows = []
    for cid in range(48):
        c,ys,f = simulated(cid,'positive')
        assert valid(c,ys,f)
        for side in (0,1):
            assert call(proc,c,ys,16,side,f=f)[0]==1
    print('positive 48',flush=True)
    for cid in (4,13,22,31,36,47):
        c,ys,_ = simulated(cid,'random')
        pair = [call(proc,c,[s[:41-c.frame] for s in ys],16,side,seconds=4)
                for side in (0,1)]
        print(cid,pair,flush=True)
        rows.append([cid,*pair])
    save('wide_dev',dict(positive=48,random=rows))


if __name__=='__main__':
    prepare()
    with subprocess.Popen([GEN/'wide'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        dev(proc)
        proc.stdin.close()
        assert proc.wait()==0
