from trial import src,rng,OUT
from audit import wire
import time,subprocess,json
def packet(m,Y,info):
    return ' '.join(map(str,[m]+[x for y in Y for x in [len(y)]+y]+info))+'\n'
def generate(m,i):
    g=rng('states'+str(m),i)
    labels=g.sample(range(83),83)
    table=g.choices(range(4),k=83*83)
    common=g.choices(range(4),k=80)
    Y=[]
    for n in src.lens:
        row=[]
        last=66
        phase=0 if m%2 else g.randrange(4)
        counts=[0 if m%2 else g.randrange(4) for _ in range(20)]
        transition=common if m<6 else g.choices(range(4),k=80)
        if m>=8:
            for j in range(20):
                v=g.sample(range(4),4)
                for k,r in enumerate(v): transition[4*j+r]=v[(k+1)%4]
        for _ in range(n):
            x=g.randrange(23)
            if x>=20:
                row.append(labels[x+60])
                continue
            r=labels[4*x+(phase if m<4 else counts[x])]
            p=(row[-1] if row else 66) if m<2 else last
            phase=table[83*p+r]
            counts[x]=transition[4*x+counts[x]]
            row.append(r)
            last=r
        Y.append(row)
    return packet(m,Y,labels[80:] if m<4 else labels[:80])
def run(data):
    return subprocess.check_output(['generated/work_W607/states'],input=data,text=True).splitlines()
if __name__=='__main__':
    tic=time.perf_counter()
    assert run(''.join(generate(m,i) for m in range(10) for i in range(1,25)))==['ok']*240
    print('plants pass',flush=True)
    stats=[list(map(int,s.split())) for s in run(packet(-1,wire()[1],[]))]
    print(stats,time.perf_counter()-tic)
    (OUT/'states.json').write_text(json.dumps(stats))
