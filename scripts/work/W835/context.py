from main import *

def run():
    exe=build('context')
    books=load_books()
    panels,_=eyes()
    packets_all=[('eye',None,None)]
    for kind,n in [('label',83),('head',74)]:
        rng=stream(kind)
        for i in range(199):
            order=list(range(n))
            rng.shuffle(order)
            packets_all.append((kind+str(i),bytes(order) if n==83 else None,order if n==74 else None))
    assert list(packets())==packets_all[:9]+packets_all[200:208]
    data=''
    for lang,(_,starts,_) in books.items():
        rows=[]
        for rep,lab,head in packets_all:
            rows.extend(task('.'.join([rep,lang,tag]),d,s,e,wires)
                        for tag,d,s,e,wires in settings(panels,lab,head))
        data+=batch(lang,starts,rows)
    t=time.perf_counter()
    with (TMP/'context.txt').open('w') as f,(TMP/'context.log').open('w') as g:
        subprocess.run([exe],cwd=TMP,input=data,stdout=f,stderr=g,text=True,timeout=1220,check=True)
    full=json.loads((OUT/'full.json').read_text())['rows']
    byrep={}
    visits=joins=0
    peak=0
    for line in (TMP/'context.txt').read_text().splitlines():
        tag,*a=line.split()
        x,y,m,n,p,q,r,v,j=map(int,a)
        visits+=v
        joins+=j
        peak=max(v,peak)
        rep=tag.split('.')[0]
        if rep=='eye':
            s=full[tag]['levels'][0]['local']
            assert [x,y]==[l['starts'] for l in s]
            assert m==s[0]['last'] and min(n,20)==s[1]['last']
        rec=byrep.setdefault(rep,[0]*8)
        rec[0]+=x;rec[1]+=y
        rec[2]=max(rec[2],m);rec[3]=max(rec[3],n)
        rec[4]+=p;rec[5]+=q;rec[6]+=r;rec[7]+=1
    assert len(byrep)==399 and all(v[7]==24 for v in byrep.values())
    save('context',dict(seconds=time.perf_counter()-t,visits=visits,joins=joins,peak=peak,rows=byrep))
    print(len(byrep),time.perf_counter()-t)

if __name__=='__main__':run()
