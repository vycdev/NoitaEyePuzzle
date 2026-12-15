"""Generate in memory-limited blocks. Run EN and FI independently, one CPU per command."""
from shared import BASE,TMP,OUT,rng,seed,table,dump,digest
from draw import draw
from controls import scores,rank,label,scale
import sys,struct,io,time,subprocess,json,hashlib
from statistics import median,mean

block=2000
record=struct.Struct('<BBB144H')
def produce(lang,phase,target,cap):
    start=time.monotonic()
    path=TMP/('matched'+lang+phase+'.counts')
    status=[0]*16
    edits=misses=retries=0
    h=hashlib.sha256()
    with path.open('wb') as out:
        for i in range(0,cap,block):
            b=io.BytesIO()
            b.write(b''.join(map(bytes,BASE)))
            b.write((' '.join(map(str,status))+'\n').encode())
            for j in range(i,i+block):
                x,y=draw(b,rng('match',phase,lang,j),lang)
                misses+=x;retries+=y
            h.update(b.getvalue())
            p=subprocess.run([TMP/'matched',str(27 if lang=='EN' else 30),str(block),str(target),
                str(int(phase=='fixed')),str(seed('match',phase,lang,i,'pi')),
                str(seed('match',phase,lang,i,'edit'))],input=b.getvalue(),stdout=out,stderr=subprocess.PIPE)
            if p.returncode:raise RuntimeError(p.stderr)
            *status,e=map(int,p.stderr.split())
            edits+=e
            assert len(status)==16
            n=i+block
            if i==0 or n%20000==0 or min(status[::2])==target:
                print(lang,phase,n,status[::2],round(time.monotonic()-start,3),flush=True)
            if min(status[::2])==target:break
    return dict(digest(path),seconds=round(time.monotonic()-start,3),proposals=n,edits=edits,
        misses=misses,retries=retries,accepted=status[::2],legal=status[1::2],input_blocks=h.hexdigest())

def assess(lang,info):
    observed=max(json.loads((OUT/'eyes.json').read_text())['data']['eyes']['scores'])
    data={}
    for phase,n in [('ref',4999),('own',500),('fixed',500)]:
        path=TMP/('matched'+lang+phase+'.counts')
        data[phase]=[[[] for _ in range(8)] for _ in range(2)]
        for cell,keep,idx,*v in record.iter_unpack(path.read_bytes()):
            g=sum(v[2:36:6])
            assert idx==len(data[phase][1][cell])%4
            s=scores(v)
            val=(g,s[2*(cell%2)+idx//2],max(s))
            if keep:data[phase][0][cell].append(val)
            if g==45:data[phase][1][cell].append(val)
        assert [len(a) for a in data[phase][0]]==[n]*8
        assert [len(a) for a in data[phase][1]]==info[phase]['accepted']
    rows=[]
    for c in range(8):
        for conditioned in (0,1):
            ref,own,fixed=[data[k][conditioned][c] for k in ('ref','own','fixed')]
            if (len(ref),len(own),len(fixed))!=(4999,500,500):
                rows.append([label(lang,c),conditioned,'UNKNOWN'])
                continue
            for column in (1,2):
                r=sorted(x[column] for x in ref)
                a,b=[sum(rank(r,x[2])<=50 for x in sample) for sample in (own,fixed)]
                rows.append([label(lang,c),conditioned,'split' if column==1 else 'max',rank(r,observed),a,b,
                    int(a<=10 and b>=450),round(mean(x[0] for x in ref),4),round(mean(x[0] for x in fixed),4),
                    r[49],r[2499]])
    table('matched'+lang+'.tsv','law conditioned reference rank own fixed power meanG fixedG cut median'.split(),rows)

def run(lang):
    info={}
    for phase,n,cap in [('ref',4999,220000),('own',500,30000),('fixed',500,60000)]:
        info[phase]=produce(lang,phase,n,cap)
        dump('matched'+lang+'.json',info)
    assess(lang,info)

if __name__=='__main__':run(sys.argv[1])
