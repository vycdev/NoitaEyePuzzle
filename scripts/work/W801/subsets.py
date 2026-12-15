"""Follow-up 7, bounds for all panel subsets."""
from decision import *
import subprocess
import resource

def check(proc,rows,cell):
    si,f,r,d = cell
    h = max(map(len,rows))
    pos = tables(si)[1-d][:h]
    proc.stdin.write(str(h)+' '+' '.join(map(str,it.chain(*pos)))+' '+c.pack(rows)+'\n')
    proc.stdin.flush()
    reject,*bounds = map(int,proc.stdout.readline().split())
    assert len(bounds)==511
    return reject,bounds

def run():
    t = time.monotonic()
    rand = rng('subset')
    with subprocess.Popen([str(GEN/'subsets')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        controls = Counter()
        for lang,(alpha,txt) in enumerate(sources()):
            for j in range(24):
                cell = settings[(24*lang+j)%36]
                si,f,r,d = cell
                order = tables(si)[d]
                book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
                rows = []
                skip = {x for x in alpha if rand.getrandbits(1)}
                for L in lengths:
                    k = rand.randrange(len(txt)-L+1)
                    rows.append(spell(txt[k:k+L+1-f],book,order,skip))
                prefix,bs = check(proc,rows,cell)
                assert prefix>max(map(len,rows)) and max(bs)<=len(alpha)
                controls['plants']+=1
                controls['subsets']+=len(bs)
        data = {}
        for name,group in it.groupby(cases(),lambda v:v[0]):
            allbounds = []
            prefixes = {}
            minima = {}
            for _,cell,B,msgs,rows in group:
                assert rows
                prefix,bs = check(proc,rows,cell)
                prefixes[label(cell)]=prefix
                allbounds.append(bs)
                minima[label(cell)] = [min(x for m,x in enumerate(bs,1) if pop(m)==i) for i in range(1,10)]
            bysize = {}
            for i in range(1,10):
                selected = [min(v) for m,v in enumerate(zip(*allbounds),1) if pop(m)==i]
                bysize[i] = dict(minimum=min(selected),maximum=max(selected),n=len(selected),
                                 reject={a:sum(x>a for x in selected) for a in widths})
            data[name]=dict(prefix=prefixes,minima=minima,summary=bysize)
            print(name,min(prefixes.values()),max(prefixes.values()),[v['minimum'] for v in bysize.values()],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    save('subsets',dict(data=data,controls=controls,wall=time.monotonic()-t,child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,cpu=time.process_time()))
if __name__=='__main__':run()
