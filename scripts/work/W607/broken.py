from edits import solve,OUT,wire,json,time
tic=time.perf_counter()
F=json.loads((OUT/'rare.json').read_text())['fronts']
H=json.loads((OUT/'edits.json').read_text())['broken']
Y=wire()[1]
res=[]
for j in range(10):
    v=solve([(83 if j<9 else -83,Y,[H[i] if j==i or j==9 else F[i] for i in range(9)])])[0]
    print(j,v,flush=True)
    res.append(v)
(OUT/'broken.json').write_text(json.dumps(res))
print(time.perf_counter()-tic)
