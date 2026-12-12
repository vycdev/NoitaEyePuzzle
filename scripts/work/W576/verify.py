"""Cross-receipt and artifact checks. Regenerate bulk with rejection.py."""
import json,hashlib,math
from pathlib import Path
from statistics import fmean

out=Path('results/work/W576')
tmp=Path('generated/work_W576')
def read(name):
    return json.loads((out/(name+'.json')).read_text())

def main():
    c=read('controls')
    q=read('eye')
    a=read('exact')['eye']
    checks=read('uncertainty')['checks']
    files=[]
    bulk_present=(tmp/'orders0.json').is_file()
    if not bulk_present:
        assert len(read('bulk')['files'])==25
        print("Checking compact receipts only. Regenerate bulk for count hashes.")
    for i in range(25) if bulk_present else ():
        path=tmp/f'orders{i}.json'
        raw=path.read_bytes()
        z=json.loads(raw)
        hist=z.pop('hist')
        assert all(z[k]==v for k,v in checks[i].items() if k!='seconds')
        assert sum(m for _,_,m in hist)==z['n']
        files.append(dict(file=path.name,size=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                    counts_sha256=hashlib.sha256(json.dumps(hist,separators=(',',':')).encode()).hexdigest()))
    assert math.prod(q['sizes'])==a['total']==q['support']
    assert [sum(t) for t in zip(*q['local'])]==a['rc']==q['rc']
    assert len(c['runs'])==len(q['local'])==19
    assert a['p']==a['ge']/a['total'] and not q['call'] and q['p']==.584
    for family in ('sparse','hub'):
        for arm in ('pos','neg'):
            rows=c[family+arm]
            n=sum(t['call'] for t in rows)
            print(family,arm,n)
            assert len(rows)==24 and (n>=18 if arm=='pos' else n<=2)
            assert all(sum(a[2] for a in t['hist'])==199 and t['seen']==199 for t in rows)
        assert [x['support'] for x in c[family+'neg']]==[x['support'] for x in c[family+'pos']]
    assert read('audit')['wilson']['maps']==c['checks']['valid']
    assert read('audit')['replay']['decisions']==97
    assert len(read('sparse_bounds')['rows'])==len(read('local')['sparse'])==24
    assert len(read('shape')['graphs'])==25 and read('backwards')['summary']['top']==[160,131]
    for name,n,k in [('transfer',1024,6),('graphtransfer',1536,7)]:
        data=read(name)
        assert data['n']==n==len(data['rows'])
        assert all(len(row)==k and all(-1e-10<=v<=1+1e-10 for v in row) for row in data['rows'])
        for col,stat in zip(zip(*data['rows']),data['rates']):
            assert abs(fmean(col)-stat[0])<1e-12
        if name=='graphtransfer':
            for j in (0,1,2,3,4,5,6):
                values=[fmean(row[j] for row in data['rows'][i::24]) for i in range(24)]
                print(j,min(values),max(values),fmean(values))
    if bulk_present:(out/'bulk.json').write_text(json.dumps(dict(path=str(tmp),files=files),indent=1)+'\n')
    names=("audit backwards bulk controls exact eye finite graphtransfer hub_exact local "
           "selection policy shape smaller sparse_bounds transfer uncertainty w3_0 w3_1").split()
    sizes=[(out/(name+'.json')).stat().st_size for name in names]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':main()
