from branch import OUT,wire,solve,product,ABC,S,emit,rng,json,time
tic=time.perf_counter()
allz=[emit(t,'AC') for t in product(ABC+S,repeat=3)]
for i in range(1,13):
    y=rng('short',i).choices(range(83),k=3)
    m=max(sum(r==w for r,w in zip(y,z)) for z in allz)
    for t in [m,m+1]:
        assert solve(y,'A',t,[0]*3,'soft')[0]==(t==m)
print('controls pass',flush=True)
d=json.loads((OUT/'rotor.json').read_text())['A'][2]
y=wire()[1][2]
v,info,cert=solve(y,'A',len(y)-43,d['prices'],'soft')
print(v,info,time.perf_counter()-tic)
(OUT/'soft.json').write_text(json.dumps(dict(cost=None if v is None else 43 if v else 44,info=info,proof=cert)))
