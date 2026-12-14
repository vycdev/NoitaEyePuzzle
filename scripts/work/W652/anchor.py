from edit import *
start=time.monotonic()
xs=paths()
pool=[(D/(k+'.pool')).read_text().splitlines()[1:] for k in names]
loc=json.loads((O/'distance.json').read_text())['locations']
assert len(loc)==75
anchors=[]
for pair in loc:
    t=[z for p,k in pair for z in triples(xs[p],pool[p][k]) if z[0]!='?']
    complete(t,0)
    anchors.append(t)
def job(x,entries,pts):
    rows=[' '.join(map(str,[len(x)-1,len(entries),len(pts),*x]))]
    for pt in pts:
        rows.append(str(len(pt)))
        rows.extend(f'{ord(c)-63} {u} {v}' for c,u,v in pt)
    return '\n'.join(rows+entries)+'\n'
def run(s):
    out=subprocess.check_output([str(D/'anchor')],input=s,text=True)
    return list(map(int,out.split()))
assert run(job([1,2],['A','B','?'],[[('A',1,2)],[('A',1,3)],[('B',3,2)]]))==[3,2,2]
report={}
for p in (4,5,6):
    entries=pool[p]+(D/(names[p]+'.two')).read_text().splitlines()[1:]
    counts=run(job(xs[p],entries,anchors))
    assert len(counts)==75
    report[names[p]]=dict(menu=len(entries),counts=counts)
    print(names[p],len(entries),sum(counts),flush=True)
report['seconds']=time.monotonic()-start
(O/'anchor.json').write_text(json.dumps(report)+'\n')
