from bound import *
import bound

def one(b):
    lang=b['name'][:2]
    band=next(s for s in DEVELOPMENT if s.start==int(b['name'][2:4]))
    book=books[lang]
    records=[]
    pairs=sorted(set(tuple(r['keys']) for r in b['records'] if r['total']>=-2000))
    data=f'{int(lang=="FI")} {len(band)}\n'
    data+=''.join(str(k)+' '+''.join(chr(65+x) for x in book[k])+'\n' for k in band)
    data+=''.join(' '.join(map(str,p))+'\n' for p in pairs)
    res=subprocess.run([BULK/'shared',logs],input=data,text=True,capture_output=True,check=True)
    lines=res.stdout.splitlines()
    assert len(lines)==2*len(pairs)
    for idx,line in enumerate(lines):
        item=pairs[idx//2]
        model,h,v,total,*rest=map(int,line.split())
        model=['EN','FI'][model]
        if not any(r['keys']==list(item) and r['model']==model and r['total']>=-2000 for r in b['records']):
            continue
        key=[*item[:2],h]
        rival=[*item[2:],v]
        plain=[]
        windows=[]
        pts=[]
        for n in LENGTHS:
            value,k,i=rest[:3]
            del rest[:3]
            x=list(book[k][i:i+n])
            plain.append(x)
            windows.append([k,i,i+n])
            assert x[0]==h
            wire=audit.forward([x],key)
            y=audit.invert(wire,rival)
            assert emit([x],key)==wire==emit(y,rival)
            gap=score(y[0],model)-score(x,lang)
            assert abs(gap-value/1e6)<.00014
            pts.append(value)
        assert sum(pts)==total
        wire=emit(plain,key)
        disjoint=all(k!=l or a>=d or c>=e for (k,a,e),(l,c,d) in itertools.combinations(windows,2))
        rec=dict(name=b['name'],key=key,rival=rival,total=total,model=model,windows=windows,
                 supported=samples.full(wire),disjoint=disjoint)
        if total>=-2000 and disjoint and samples.full(wire):
            out=running.solve(wire,bound.tables)
            audit.verify(wire,out,bound.check)
            rec.update(winners=out['winners'],errors=out['offer'] and hamming(plain,out['offer']['text']))
        records.append(rec)
        print(b['name'],item,total,disjoint,flush=True)
    return records

if __name__=='__main__':
    start=time.process_time()
    books,counts,bound.check=sources()
    bound.tables=running.tables_for(counts)
    logs=bound.build()
    records=[r for b in read(OUT/'bound.json')['records'] for r in one(b)]
    write(OUT/'shared.json',dict(records=records,cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
