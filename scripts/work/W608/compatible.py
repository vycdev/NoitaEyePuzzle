"""Disjoint-window check of score bounds. Costs are losses from independent maxima."""
from bound import *
import bound,bisect
from collections import defaultdict

def optimum(rows,budget,reverse):
    # For each subset store decreasing costs as end positions increase.
    schedule=defaultdict(list)
    schedule[0]=[(-1000000000,0,())]
    items=[]
    for k,i,j,cost,val in rows:
        a=k*1000000+i
        b=a+LENGTHS[j]
        if reverse:a,b=-b,-a
        items.append((b,a,1<<j,cost,(j,k,i,val)))
    for b,a,bit,cost,item in sorted(items):
        for mask in list(schedule):
            if bit&mask:continue
            entries=schedule[mask]
            ix=bisect.bisect_right(entries,(a,10**12))-1
            if ix<0: continue
            _,prev,path=entries[ix]
            value=prev+cost
            if value>budget: continue
            dest=schedule[mask|bit]
            if not dest or dest[-1][1]>value:
                dest.append((b,value,path+(item,)))
    if 511 in schedule:
        return schedule[511][-1][1:]
    return None,None

def solve(rec):
    lang=rec['name'][:2]
    band=next(s for s in DEVELOPMENT if s.start==int(rec['name'][2:4]))
    book=books[lang]
    w,a,h=rec['key']
    v,b,h2=rec['rival']
    assert v==w
    model=rec['model']
    data=f'{int(lang=="FI")} {len(band)}\n'
    data+=''.join(str(k)+' '+''.join(chr(65+x) for x in book[k])+'\n' for k in band)
    data+=f'{w} {a} {v} {b} {int(model=="FI")}\n'
    res=subprocess.run([BULK/'compatible',BULK/'logs'],input=data,text=True,capture_output=True,check=True)
    ans=dict(name=rec['name'],w=w,delta=b-a,model=model,cap=False)
    lines=res.stdout.splitlines()
    if lines[-1]=='CAP':
        return dict(ans,cap=True)
    assert lines.pop()==f"MAX {rec['total']}"
    groups=defaultdict(list)
    for line in lines:
        h,u,total,*item=map(int,line.split())
        groups[h,u,total].append(item)
    reports=[]
    for (h,u,total),rows in groups.items():
        inp=str(len(rows))+'\n'+''.join(f'{k} {i} {j} {v}\n' for k,i,j,v,_ in rows)
        worker.stdin.write(inp)
        worker.stdin.flush()
        minimum=int(worker.stdout.readline())
        if len(rows)>500 and minimum>total+2000:continue
        cost,path=optimum(rows,total+2000,False)
        assert cost==(minimum if minimum<=total+2000 else None)
        assert cost==optimum(rows,total+2000,True)[0]
        if cost==None:continue
        windows=[]
        plain=[]
        for j,k,i,val in sorted(path):
            n=LENGTHS[j]
            windows.append([k,i,i+n])
            x=list(book[k][i:i+n])
            plain.append(x)
            wire=audit.forward([x],[w,a,h])
            y=audit.invert(wire,[w,b,u])[0]
            assert abs(score(y,model)-score(x,lang)-val/1e6)<.00014
        assert sum(t[-1] for t in path)==total-cost
        samples.check_source(dict(plain=plain,windows=windows,key=[w,a,h],band=band),book,lang)
        valid=[]
        for z in range(1,9):
            if z+b-a in range(1,9) and samples.full(emit(plain,[w,z,h])):valid.append(z)
        reports.append(dict(h=h,u=u,total=total-cost,windows=windows,valid=valid))
    reports.sort(key=lambda r:r['total'],reverse=True)
    for r in reports:
        if not r['valid']:continue
        k=[w,r['valid'][0],r['h']]
        plain=[list(book[j][i:e]) for j,i,e in r['windows']]
        wire=emit(plain,k)
        out=running.solve(wire,bound.tables)
        audit.verify(wire,out,bound.check)
        r.update(key=k,winners=out['winners'],errors=out['offer'] and hamming(plain,out['offer']['text']))
        break
    print(rec['name'],w,b-a,len(lines),len(groups),len(reports),flush=True)
    return dict(ans,intervals=len(lines),head_pairs=len(groups),survive=len(reports),
                top=reports[:1],tested=[r for r in reports if 'key' in r])

if __name__=='__main__':
    start=time.process_time()
    books,counts,bound.check=sources()
    bound.tables=running.tables_for(counts)
    items={}
    allrows=read(OUT/'shared.json')['records']+sum([r['final'] for r in read(OUT/'relative.json')['records']],[])
    for r in allrows:
        if r['total']>=-2000:
            tag=r['name'],r['key'][0],r['rival'][1]-r['key'][1],r['model']
            assert items.setdefault(tag,r)['total']==r['total']
    worker=subprocess.Popen([BULK/'prune'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    records=[solve(r) for r in items.values()]
    worker.stdin.close()
    assert worker.wait()==0
    write(OUT/'compatible.json',dict(records=records,cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
