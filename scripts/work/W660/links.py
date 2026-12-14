from source import *
from anchor import common
import subprocess
B=Path('generated/work_W660')

def run():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    pat=encode(lines)
    X=physical()[0]
    data=[]
    for row in X:data.extend([len(row),*row])
    for arm,ps in arms.items():
        data.append(len(ps))
        for i,j in ps:
            a,b=pat[i][0],pat[j][0]
            e=[(m,r,ord(a[m])) for m,r in common(lines[i][0],lines[j][0]) if a[m]==b[r]]
            data.extend([i,j,len(''.join(pat[i])),len(''.join(pat[j])),len(e)])
            for link in e:data.extend(link)
    raw=subprocess.check_output([B/'links'],input=' '.join(map(str,data)).encode())
    out={arm:dict(align=Counter(),hist=Counter(),qual=[]) for arm in arms}
    for line in raw.splitlines():
        c,z,*args=line.split()
        info=out[ARMS[int(z)]]
        if c==b'W':info['qual'].append(list(map(int,args)))
        else:
            k,n,v=map(int,args)
            if n:info['align'][k]=n
            if v:info['hist'][k]=v
    for a,d in out.items():print(a,d['align'],d['hist'],len(d['qual']))
    out['seconds']=time.perf_counter()-t0
    save('links',out)
if __name__=='__main__':run()
