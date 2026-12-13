"""Find maximum distance at gate accuracy over all matched trails."""
from draws import *
import subprocess
from collections import Counter


def main():
    cases=generate(samples.audit_books(),'development',False)
    requests=[]
    data=[]
    for i,c in enumerate(cases):
        for a,b in running.PAIRS:
            key=a,b,c['key'][2]
            prefix=[r[:25] for r in c['wire']]
            ranks=running.ranks(prefix)
            x=audit.invert(prefix,key)
            assert x==[[key[-1]]+running.restore(t,(a,b)) for t in ranks]
            if hamming(x,[r[:25] for r in c['plain']])>20: continue
            requests.append((i,key))
            for u,w in zip(c['plain'],c['wire']):
                data.append(' '.join(map(str,[a,b,len(u),*u,*w])))
    lines=iter(subprocess.check_output([BULK/'euler'],input='\n'.join(data),text=True).splitlines())
    results=[]
    for i,key in requests:
        panels=[]
        states={0:(0,[])}
        capped=False
        for u,w in zip(cases[i]['plain'],cases[i]['wire']):
            n,m=map(int,next(lines).split())
            if max(n,m)>30000000:
                capped=True
                panels.append(dict(nodes=[n,m],cap=True))
                continue
            assert n==m
            curve=[]
            grow={}
            for cost in range(21):
                d,*row=map(int,next(lines).split())
                curve.append(d)
                if d<0: continue
                assert Counter(zip(row,row[1:]))==Counter(zip(w,w[1:]))
                assert row[:25]==w[:25] and row[-1]==w[-1]
                plain=audit.invert([row],key)
                assert emit(plain,key)==[row] and hamming(plain,[u])==cost
                assert hamming([row],[w])==d
                for c,(dist,trail) in states.items():
                    if c+cost<=20:
                        grow[c+cost]=max(grow.get(c+cost,(-1,[])),(dist+d,trail+[row]))
            panels.append(dict(nodes=[n,m],curve=curve))
            states=grow
        ans=dict(case=i,key=key,panels=panels,capped=capped)
        if not capped:
            maximum,witness=max(states.values(),default=(-1,[]))
            ans.update(maximum=maximum,curve={str(k):d for k,(d,t) in states.items()})
            if witness:
                packet_shape(witness)
                assert hamming(witness,cases[i]['wire'])==maximum
                assert hamming(audit.invert(witness,key),cases[i]['plain'])<=20
                ans['witness']=witness
        print(i,key,capped,ans.get('maximum'),sum(p['nodes'][0] for p in panels))
        results.append(ans)
    cpu=float(next(lines).split()[1])
    write(OUT/'euler.json',dict(cpu=cpu,results=results))


if __name__=='__main__':
    main()
