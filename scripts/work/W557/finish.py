"""Cross-check totals, convert whitespace tables to TSV, pin ignored data."""
import hashlib,json
from prepare557 import D,O,lens
from grade import holm
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for buf in iter(lambda:f.read(1<<20),b''):h.update(buf)
    return dict(bytes=p.stat().st_size,sha256=h.hexdigest())
def main():
    files='alias attempts bounds distinct exception extra free gaps hist hits island_null islands null pairs power prefix resolve sample scan slots vowels words'.split()
    def read(name):
        return [list(map(int,x.split())) for x in (O/(name+'.tsv')).read_text().splitlines()[1:]]
    counts=[450747-50*(n-1) for n in lens]
    scan=read('scan')
    assert [r[2] for r in scan]==2*counts and all(r[-1]==r[-2]==0 and r[3]>r[5] for r in scan)
    assert (D/'conflicts').stat().st_size==4*sum(counts)
    assert len(read('distinct'))==1000
    assert len(read('words'))==27 and all(r[-1]==0 for r in read('words'))
    t=read('null');u=read('island_null')
    assert len(t)==len(u)==1000 and not any(sum(r[1:5]) for r in t)
    tails=[sum(r[i]>=t[0][i] for r in t) for i in range(1,5)]+[sum(bool(r[i]) for r in u) for i in (1,2)]
    cases=read('free')
    assert len(cases)==838 and sum(r[5] for r in cases[:36])==0
    assert sum(r[5] for r in cases[36:])==3 and all(not any(r[-3:]) for r in read('resolve'))
    assert len(read('gaps'))==450
    assert len(read('power'))==len(read('attempts'))==48
    assert (D/'powerN').stat().st_size==48*999*sum(lens)
    total=2*sum(counts)
    results=dict(placements=total,with_controls=1999*total,
        tails_per_1000=tails,holm_per_1000=holm(tails),
        all_lengths=2*sum((n-l+1)*(450747-50*(l-1)) for n in lens for l in range(1,n+1)),
        length22=2*sum((n-21)*(450747-50*21) for n in lens),
        atlas=sum(r[4] for r in cases[:36]),all25=sum(r[4] for r in cases[36:]),
        proposals=sum(r[2] for r in read('attempts')),power_total=48*1999*total)
    print(results)
    (O/'totals.json').write_text(json.dumps(results,indent=2)+'\n')
    for name in files:
        p=O/(name+'.tsv')
        lines=p.read_text().splitlines()
        if name=='hits':
            if not lines:lines=['mode runo_index start n N1 T']
            assert len(lines)==1
        assert lines and all(len(line.split())==len(lines[0].split()) for line in lines),name
        p.write_text(''.join('\t'.join(line.split())+'\n' for line in lines))
    bulk='atlas book classes conflicts plants tokens wire power seeds powerN Tcounts Tfound Ncounts Nfound'.split()
    pins={str(D/p):digest(D/p) for p in bulk}
    (O/'manifest.json').write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
    sizes=[(O/(name+'.tsv')).stat().st_size for name in files]+[(O/(s+'.json')).stat().st_size for s in ('manifest','book','totals')]
    print('result bytes',max(sizes),sum(sizes))
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
if __name__=='__main__':main()
