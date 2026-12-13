from bound import *
import bound,shared

def one(prior):
    name=prior['name']
    lang=name[:2]
    band=next(s for s in DEVELOPMENT if s.start==int(name[2:4]))
    book=books[lang]
    data=f'{int(lang=="FI")} {len(band)}\n'
    data+=''.join(str(k)+' '+''.join(chr(65+x) for x in book[k])+'\n' for k in band)
    res=subprocess.run([BULK/'relative',logs],input=data,text=True,capture_output=True,check=True)
    records=[]
    agreed=0
    for line in res.stdout.splitlines():
        w,d,m,h,total,*points=map(int,line.split())
        model=['EN','FI'][m]
        a=max(1,1-d)
        item=[w,a,w,a+d]
        data=[]
        for tight in [False,True]:
            pts=[]
            for n in LENGTHS:
                value,k,i=points[:3]
                del points[:3]
                x=list(book[k][i:i+n])
                key=[w,a,x[0]]
                alt=[w,a+d,0]
                wire=audit.forward([x],key)
                y=audit.invert(wire,alt)
                assert emit([x],key)==wire==emit(y,alt)
                gap=score(y[0][1:],model)-score(x,lang)
                if tight:
                    assert x[0]==h
                    gap+=max(score([v]+y[0][1:4],model) for v in range(29))
                assert abs(gap-value/1e6)<.00014
                pts.append([value,k,i])
            data.append(pts)
        assert not points and sum(p[0] for p in data[1])==total
        for r in prior['records']:
            u,aa,v,b=r['keys']
            if w==u==v and b-aa==d and r['model']==model:
                agreed+=1
                assert [p[0] for p in r['points']]==[p[0] for p in data[0]]
        records.append(dict(keys=item,model=model,h=h,total=total,loose=data[0],tight=data[1]))
    assert len(records)==224
    assert agreed==sum(s['keys'][0]==s['keys'][2] for s in prior['records'])
    subset=[r for r in records if (r['keys'][3]-r['keys'][1])%r['keys'][0]]
    print(name,agreed,max(r['total'] for r in subset),sum(r['total']>=-2000 for r in subset),flush=True)
    recs=shared.one(dict(name=name,records=subset))
    return dict(name=name,records=records,agreed=agreed,final=recs)

if __name__=='__main__':
    start=time.process_time()
    books,counts,bound.check=sources()
    bound.tables=running.tables_for(counts)
    shared.books=books
    logs=BULK/'logs'
    shared.logs=logs
    records=[one(b) for b in read(OUT/'bound.json')['records']]
    write(OUT/'relative.json',dict(records=records,cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
