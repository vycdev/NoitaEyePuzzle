"""Feed boundary records to either independent join and audit anonymous witnesses."""
import json,sys,time,subprocess
import link as c
import borders as b


def packet(words,rows):
    seq=[str(len(rows))]+[' '.join(map(str,[len(row)]+list(row))) for row in rows]
    data=[]
    for w,l in zip(words,[4,0]):
        i=sum(map(len,w[:l]))
        data+=[' '.join(w)]+seq+[f'{i} {i+len(w[l])}']+seq
    return '\n'.join(data).encode()


def check(words,rows,v):
    p,j,m,g,q,k,n,h,cnt=v
    assert p!=q
    a,x,f=b.decode(words[0],4,rows[p],(p,j,m,g))
    t,y,u=b.decode(words[1],0,rows[q],(q,k,n,h))
    assert c.base.conflict(a+t,x+y)[0]==len(a+t)
    assert len(c.transfers((a,f),(t,u))['outside'])==cnt


def run(method):
    words=c.source();rows=c.base.eyes()
    start=time.monotonic()
    exe=[b.gen/'border_join']+(['packed'] if method=='packed' else [])
    output=subprocess.check_output(exe,input=packet(words,rows)).decode().splitlines()
    print(output,time.monotonic()-start,flush=True)
    for line in output[1:-2]:
        check(words,rows,list(map(int,line.split()[1:])))
    data=dict(local=list(map(int,output[0].split())),examples=output[1:-2],
              counts=list(map(int,output[-2].split())),leaf=int(output[-1].split()[1]),seconds=time.monotonic()-start)
    (c.OUT/f'{method}.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__': run(sys.argv[1])
