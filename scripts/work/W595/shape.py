from profiles import *
d=read_json(BULK/'profiles.json')
left=[(i,p) for i,(p,w,f,u) in enumerate(d['records']) if not w]
start=time.monotonic()
raw=''.join(' '.join(map(str,p))+'\n' for i,p in left)
lines=subprocess.check_output([BULK/'shape',BULK/'arm1',BULK/'shared.bin'],input=raw.encode()).decode().splitlines()
assert len(left)==len(lines)
details=[]
for (i,p),line in zip(left,lines):
    ok,n,*codes=map(int,line.split())
    print(p,ok,n)
    details.append([p,ok,n])
    if ok==1:
        w=[sorted(labels(c)) for c in codes]
        assert sorted(map(len,w))==lengths(p)
        verify(csv_bodies(),w,True)
        d['records'][i][1]=w
        d['totals']['shared']+=1
print(d['totals'])
d['rerun']=details
d['shape_seconds']=time.monotonic()-start
save('shapes',d)
