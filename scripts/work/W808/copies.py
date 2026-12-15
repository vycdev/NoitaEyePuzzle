"""Alternative W773 P comparison, verifying copy premises on the decoded draw buffer."""
from shared import W,BASE,TMP,OUT,digest,table,dump,seed
from draw import generate
from controls import packet,scores,rank,label,scale
import subprocess,time,sys,json

def verify(src,n,lang):
    A=27 if lang=='EN' else 30
    with src.open('rb') as f:
        assert f.read(166)==b''.join(map(bytes,BASE))
        for _ in range(n):
            rows=[bytes([0])+f.read(length-1) for length in W.LENS]
            assert W.shared_prefix(rows)==W.SPRE
            assert rows[0][50]!=rows[1][50] and rows[6][32]!=rows[8][32]
            for _,p,a,q,b,m in W.ATLAS:
                assert rows[p][a:a+m]==rows[q][b:b+m] and len(rows[p][a:a+m])==m
            assert len(f.read(166+166*A))==166+166*A
        assert not f.read(1)

def run(lang):
    info={}
    data={}
    for phase,n,target in [('ref',5450,4999),('own',600,500),('fixed',600,500)]:
        tic=time.monotonic()
        name='copies'+phase
        src=TMP/(name+lang+'.bin')
        result=generate(name,n,lang,version='P')
        verify(src,n,lang)
        dst=TMP/(name+lang+'.counts')
        with src.open('rb') as f,dst.open('wb') as g:
            p=subprocess.run([TMP/'practice',str(27 if lang=='EN' else 30),str(n),
                str(target),str(int(phase=='fixed')),str(seed('copies',phase,lang))],
                stdin=f,stdout=g,stderr=subprocess.PIPE)
        if p.returncode:raise RuntimeError(p.stderr)
        cells=[[] for _ in range(8)]
        for cell,*u in packet.iter_unpack(dst.read_bytes()):
            v=scores(u)
            a=cells[cell]
            a.append(v[2*(cell%2)+(len(a)//2)%2] if phase=='ref' else max(v))
        assert all(len(a)==target for a in cells)
        data[phase]=cells
        info[phase]=dict(digest(dst),draws=result,seconds=round(time.monotonic()-tic,3),seams=list(map(int,p.stderr.split())))
        print(phase,lang,info[phase],flush=True)

    s=max(json.loads((OUT/'eyes.json').read_text())['data']['eyes']['scores'])
    detail=[]
    for j in range(8):
        d=sorted(data['ref'][j])
        a,b=[sum(rank(d,x)<=50 for x in data[k][j]) for k in ('own','fixed')]
        detail.append([label(lang,j),rank(d,s),a,b,int(a<=10 and b>=450),d[49],d[2499]])
        print(detail[-1])
    table('copies'+lang+'.tsv','law rank own fixed power cut median'.split(),detail)
    dump('copies'+lang+'.json',info)
if __name__=='__main__':run(sys.argv[1])
