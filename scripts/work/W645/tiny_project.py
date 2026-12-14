"""Enumerate all full cuts of short tapes and audit remaining-room tests."""
from margins import *
from random import Random


def main():
    before=time.monotonic()
    checks=0
    feasible=0
    for i in range(96):
        rnd=Random(int.from_bytes(hashlib.sha256(f'W645|projection|{i}'.encode()).digest(),'big'))
        words=['A'+''.join(rnd.choices('AEITK',k=3))+'E' for _ in range(2)]
        layout=Layout(words)
        groups=runs([(w,1) for w in words])
        m=min(6,len(layout.v))
        y=[0]
        for _ in range(m-1):
            y.append((y[-1]+rnd.randint(1,3))%4)
        h=m-1-i%2
        expected=set()
        actual=set()
        eligible=set()
        for mask in range(256):
            ends=[0]+[k for j,k in enumerate([1,2,3,4,6,7,8,9]) if (mask>>j)&1]+[5,10]
            ends.sort()
            parts=[layout.text[l:r] for l,r in zip(ends,ends[1:])]
            stripped=[re.findall('['+V+']+',w) for w in parts]
            if any(len(g)!=1 for g in stripped):
                continue
            nuc=[g[0] for g in stripped]
            for p in range(len(nuc)-m+1):
                widths=''.join(str(len(s)) for s in nuc[p:p+h])
                start=sum(map(len,nuc[:p]))
                key=(start,widths)
                if any(y[j]==y[k] and nuc[p+j]!=nuc[p+k] for j in range(h) for k in range(j)):
                    continue
                expected.add(key)
                for flag in (0,1):
                    tokens=[(parts[p],flag)]
                    for w in parts[p+1:p+h]:
                        tokens.append((w,int(tokens[-1]==(w,0))))
                    if code(tokens)==code(y[:h]):
                        eligible.add(key)
        with (TMP/'small').open('w') as f:
            print('-1 -1',file=f)
            write(f,[groups],[y])
        for reverse in (0,1):
            with (TMP/'small').open() as f:
                out=subprocess.run([TMP/'project_checked','0',str(h),str(reverse)],stdin=f,capture_output=True,check=True)
            actual={(int(s),w) for _,s,w in (x.split() for x in out.stdout.decode().splitlines())}
            assert actual==expected,(i,words,groups,h,y,reverse,actual,expected)
        for s,w in expected:
            sizes=list(map(int,w))
            ok=(s,w) in eligible
            assert bool(solve(y[:h],layout.domains(s,sizes),Count()))==ok
            assert other(layout,y[:h],s,sizes,Count())==ok
            checks+=1
            feasible+=ok
    print(checks,feasible,time.monotonic()-before)

if __name__=='__main__':
    main()
