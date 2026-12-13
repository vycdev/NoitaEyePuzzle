import time,subprocess,json
import crib as c
start=time.monotonic()
rows=c.eyes()
lines=[]
for y in rows:
    lines.append(' '.join(map(str,[len(y)]+y)))
    for m in range(3):
        for j in [-1]+list(range(8)):
            words=[w for i,w in enumerate(c.B) if i!=j]
            t=''.join(words)
            v=[t,t[::-1],''.join(words[::-1])][m]
            z=''
            for l in v: z+=l.lower() if z.endswith(l) else l
            lines.append(z)
output=subprocess.check_output(['generated/work_W615/omit_check'],input='\n'.join(lines)+'\n',text=True,timeout=710)
res={}
assert len(output.splitlines())==27
for i,line in enumerate(output.splitlines()):
    k=c.NAMES[i//3]+str(i%3)
    d,n,*bits=map(int,line.split())
    res[k]=dict(minimum=None if d==6 else d,tried=n,word=[j for j,z in enumerate(bits) if z])
res['seconds']=time.monotonic()-start
(c.OUT/'omit_check.json').write_text(json.dumps(res,indent=1)+'\n')
print(res)
