from common import *
from collections import defaultdict

def run():
    books=load_books()
    cfg=list(settings())
    rng=stream('localize')
    exe=build('localize')
    lines=[]
    parameters=[]
    alias=[]
    for lang,(b,starts,meta) in books.items():
        byprefix=defaultdict(list)
        bytext=defaultdict(list)
        for i in starts:
            byprefix[b[i:i+2]].append(i)
            bytext[b[i:i+64]].append(i)
        dup=[v for v in bytext.values() if len(v)>1]
        for tag,d,s,e,_ in cfg:lines.append([s,e,*d])
        lines.append([24])
        for j in range(24):
            tag,d,s,e,_=cfg[j%12]
            arm=j//6
            if arm==0:
                x=y=rng.choice(starts)
            elif arm==1:
                x,y=rng.choice(dup)[0],rng.choice(dup)[-1]
            elif arm==2:
                x,y=starts[-1],rng.choice(starts)
                if j%2:x,y=y,x
            else:
                while True:
                    x=rng.choice(starts)
                    y=rng.choice(byprefix[b[x:x+2]])
                    if b[x+2]!=b[y+2]:break
            key=key_for(rng,len(meta['alphabet']))
            ws=[encode(b[i:i+64],key,d,s,e,True)[0] for i in (x,y)]
            if lang=='FI' and j==0:
                decoy,alt,seed,z,_=cfg[2]
                flipped={u for u,v in zip(d,alt) if u!=v}
                copy=[encode(b[i:i+64],key,alt,seed,z,True)[0] for i in (x,y)]
                alias=[tag,decoy,len(flipped),len(flipped.intersection(ws[0]+ws[1])),ws==copy]
            parameters.append([lang,j,tag,x,y])
            lines.append([j%12,x,y,*key,*([0]*(30-len(key))),*ws[0],*ws[1]])
    if sys.argv[1:]==['alias']:
        prior=json.loads((OUT/'localize.json').read_text())
        assert prior['parameters']==parameters and prior['rows']['FI.0.2'][4]==1
        print(alias)
        save('alias',alias)
        return
    raw='\n'.join(' '.join(map(str,row)) for row in lines)+'\n'
    t=time.perf_counter()
    with (TMP/'localize.txt').open('w') as f:
        subprocess.run([exe],cwd=TMP,input=raw,text=True,stdout=f,timeout=480,check=True)
    records={}
    for line in (TMP/'localize.txt').read_text().splitlines():
        lang,tidx,c,*a=line.split()
        records[lang+'.'+tidx+'.'+c]=list(map(int,a))
    assert len(records)==576 and sum(r[0] for r in records.values())==48
    save('localize',dict(parameters=parameters,rows=records,seconds=time.perf_counter()-t))
    for same in (0,1):
        a=[r for r in records.values() if r[0]==same]
        print(same,len(a),list(map(sum,zip(*a))))
if __name__=='__main__':run()
