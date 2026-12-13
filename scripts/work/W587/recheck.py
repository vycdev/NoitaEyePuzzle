"""Re-evaluate trim lower bounds and directly check trim coverage and witnesses."""
from trim import *
t=perf_counter()
packet,_=eyes()
source=json.loads((OUT/'trim_search.json').read_text())
dest=OUT/'trim_verification.json'
out=json.loads(dest.read_text()) if dest.exists() and "--fresh" not in sys.argv else dict(rows={},seconds=0)
prior=out['seconds']
for cell,row in source['results'].items():
    key=sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
    if out['rows'].get(cell,{}).get('source')==key:continue
    limit,rule=cell.split('-')
    limit=int(limit)
    score,l,r=row['trim']
    assert score==l+r and score<min(WIDTHS)
    for a,b,success in [(l,r,row['witness']),(23,0,row['clock'])]:
        for i,name in enumerate(PANELS):
            if not success[name]:
                assert (a,b)==(23,0) and any(x==a and z==b and p==i for x,z,p,_ in row['exclusions'])
                continue
            y=packet[i][a:len(packet[i])-b]
            mask=sum(1<<v for v in success[name]['signs'])
            pairs=witness(y,len(y)+5,rule,mask,success[name]['finalLength'])
            assert len(set(y))-len(success[name]['signs'])-len(pairs)<=limit
    for a in range(score):
        b=score-1-a
        assert any(p>=a and q>=b for p,q,i,v in row['exclusions'])
    checks=[]
    for a,b,i,value in row['exclusions']:
        y=packet[i]
        n=check(y[a:len(y)-b],rule,limit+1)
        checks.append(n)
    passed=all(0<v<=300000000 for v in checks)
    print(cell,passed,score,perf_counter()-t,flush=True)
    out['rows'][cell]=dict(source=key,verified=passed,nodes=checks)
    out['seconds']=prior+perf_counter()-t
    dump('trim_verification.json',out)

# Preserve the original traversal including diagnostic status separately.
# Refresh the public decision table using the independently verified counts.
for cell,row in source['results'].items():
    verification=out['rows'][cell]
    assert verification['verified']
    assert len(verification['nodes'])==len(row['exclusions'])
    for item,n in zip(row['exclusions'],verification['nodes']):
        item[-1]=n
    row['verified']=True
source['recheckSeconds']=out['seconds']
dump('trim.json',source)
