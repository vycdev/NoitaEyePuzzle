from depth import inputs,planted,OUT,time,json,check_output
from screen import KEY
assert all(a[:14]==b[:14]=='biome_impl/sno' for a,b,_ in KEY)
start=time.monotonic()
rows=inputs()[1]
# Relabel the same 30 source symbols consistently at each equal byte.
plain=planted(11)
plant=[]
for row in plain:
    out=[]
    for j in range(10):
        for d,x in enumerate(row[j::10]):
            out.append((x%30+ord(KEY[j][0][d]))%83)
    plant.append(out)
s=' '.join(str(v) for packet in [rows,plant] for row in packet for v in [len(row),*row])
result=[list(map(int,line.split())) for line in check_output(['generated/work_W650/independent'],input=s,text=True).splitlines()]
assert result[-1][2]<=30 and result[-1][-1]==911250
obj=dict(costs=result,seconds=time.monotonic()-start)
print(obj)
(OUT/'independent.json').write_text(json.dumps(obj)+'\n')
