from restrict import *

def scan(frame,count):
    t=time.perf_counter()
    f=Family(frame)
    bans={(int(m),):w for m,w in json.loads((TMP/f'{frame}_bans.json').read_text()).items()}
    keep=[p for p in valid(options(f.groups),bans) if len(p)<=count]
    print(frame,'before',len(keep),keep[:6],flush=True)
    file=TMP/f'{frame}_sets.json'
    if file.exists():
        for key,w in json.loads(file.read_text()).items():
            bans[tuple(map(int,key.split(',')))]=w
    seen=set()
    while keep:
        keep=list(valid(keep,bans))
        if not keep:break
        smaller=min(map(len,keep))
        freq=Counter()
        for p in keep:
            if len(p)!=smaller:continue
            groups=sorted(m for m in p if size(m)>1)
            for n in range(2,len(groups)+1):
                for part in itertools.combinations(groups,n):
                    if part not in seen:freq[part]+=1
        if not freq:break
        key=max(freq,key=lambda p:(-len(p),freq[p]))
        seen.add(key)
        z=f.solve(key)
        if z:bans[key]=z
        print(frame,len(keep),key,bool(z),round(time.perf_counter()-t,1),flush=True)
        file.write_text(json.dumps({','.join(map(str,p)):v for p,v in bans.items()}))
    print(frame,'remaining',len(keep),keep[:6])
if __name__=='__main__':scan(sys.argv[1],int(sys.argv[2]))
