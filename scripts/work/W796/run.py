"""One menu maximum per draw for each of the two tests. No key search."""
from fractions import Fraction
import hashlib
import json
import struct
import subprocess
import sys
import time
import core as c

N = 1999
FIELDS = ['cell','num','den','Hge','Htie','H99','Sge','Stie','S99','hit']
class Screen:
    def __init__(self):
        self.p = subprocess.Popen([str(c.TMP/'screen')], stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.p.stdin.write(b''.join(map(bytes,c.MOVES)))

    def run(self,tag,rows,bases,n=N,deep=False):
        self.p.stdin.write(struct.pack('<iQQB',n,c.seed(tag,'head'),c.seed(tag,'triple'),deep))
        self.p.stdin.write(b''.join(bytes(r[:51]) for r in rows) + b''.join(map(bytes,bases)))
        self.p.stdin.flush()
        stream = self.p.stdout.readline
        raw = list(map(int,stream().split()))
        assert len(raw)==72
        den = raw[1:4:2]
        assert raw[1::2] == den*18
        obs = raw[::2]
        # Multiply all rates by den[0]*den[1]. Use exact integer comparisons.
        scale = den[::-1]*18
        scaled = [a*b for a,b in zip(obs,scale)]
        arms = []
        for _ in range(2):
            maxima = [[],[]]
            per = [0]*36
            dig = hashlib.sha256()
            for _ in range(n):
                line = stream()
                dig.update(line)
                v = list(map(int,line.split()))
                assert len(v)==36
                for i,x in enumerate(v):
                    per[i] += x>=obs[i]
                for h,(start,end) in enumerate(((0,24),(24,36))):
                    maxima[h].append(max(max(v[start:end:2])*den[1], max(v[start+1:end:2])*den[0]))
            arms.append(dict(per=per,maxima=maxima,digest=dig.hexdigest()))
        z = int(stream())
        return dict(tag=tag,n=n,den=den,counts=obs,scaled=scaled,arms=arms,zero=z)

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def brief(o,h=0,cell=None):
    a,b = (0,24) if h==0 else (24,36)
    s = o['scaled']
    if cell is None:
        cell = max(range(a,b),key=s.__getitem__)
    den = o['den'][cell%2]
    fields = [cell,o['counts'][cell],den]
    hit = True
    assert o['n']==N
    for arm in o['arms']:
        v = arm['maxima'][h]
        cutoff = sorted(v)[1979]
        ge = sum(x>=s[cell] for x in v)
        assert (ge<=19)==(s[cell]>cutoff)
        hit &= ge<=19
        fields.extend((ge,v.count(s[cell]),cutoff))
    return fields+[int(hit)]


def power(sc):
    rows = []
    start = time.monotonic()
    for params in c.cases():
        tag,lang,act,cell,u = params
        packet,active,retries = c.packet(*params)
        o = sc.run(tag,packet,c.BASE)
        primary,control,given = brief(o),brief(o,1),brief(o,0,cell)
        rank = 1+sum(x>o['scaled'][cell] for x in o['scaled'][:24])
        rows.append([tag,lang,act,active,retries,o['zero'],*o['den']]+primary+control+
                    [cell,given[1],rank,given[3],given[6],given[-1]]+[a['digest'] for a in o['arms']])
        if len(rows)%50==0 or len(rows)==5:
            print(len(rows),tag,round(time.monotonic()-start,3),flush=True)
    c.m.table('power.tsv',['tag','lang','act','active','retries','zero','den1','den3']+FIELDS+
              ['fixed_'+x for x in FIELDS]+['given','given_num','rank','given_Hge','given_Sge',
              'given_hit','Hsha','Ssha'],rows)


def main(step):
    tic = time.monotonic()
    assert c.checks()['files']==json.loads((c.OUT/'checks.json').read_text())['files']
    sc = Screen()
    if step=='power':
        power(sc)
    elif step=='batch':
        data = []
        for tag,rows,bases in c.batch():
            o = sc.run(tag,rows,bases)
            data.append([tag,o['zero'],*o['den']]+brief(o)+brief(o,1))
        c.m.table('batch.tsv',['tag','zero','den1','den3']+FIELDS+['fixed_'+x for x in FIELDS],data)
    elif step=='eyes':
        for name,n in [('batch',16),('power',1300),('forks',288)]:
            assert len((c.OUT/(name+'.tsv')).read_text().splitlines())==n+1
        o = sc.run('eyes',c.W.EYES,c.BASE,deep=True)
        o.update(labels=c.LABELS,signed=brief(o),constant=brief(o,1))
        print(o['signed'],o['constant'],o['zero'])
        c.m.dump('eyes.json',o)
    else:
        raise ValueError(step)
    sc.close()
    print(step,round(time.monotonic()-tic,3))


if __name__=='__main__':
    main(sys.argv[1])
