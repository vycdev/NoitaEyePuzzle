"""Check compact outputs and inventory the W733-only local build and timings."""
import hashlib
import json
from pathlib import Path

temp=Path('generated/work_W733')
out=Path('results/work/W733')
names='A B audit controls delays exception forks prefixC prefixD projectionA projectionB randomheads renewC renewD rescue reuse reuse_null scatterA scatterB'.split()

def describe(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def run():
    report={k:json.loads((out/(k+'.json')).read_bytes()) for k in names}
    files={p.name:describe(p) for p in sorted(temp.iterdir()) if p.is_file()}
    c=report['prefixC']
    if 'reused_complete_log' in c:
        assert c['reused_complete_log']==files['prefixC_64_0.log']['sha256']
    for label in ('projectionA','projectionB','prefixC','prefixD'):
        r=report[label]
        suffix='cpp_cpu' if label.startswith('projection') else 'cpu_cpp'
        assert sum(t[suffix] for t in r['runs'])<=r['child_cpu_s']+.01
    assert report['audit']['prefix']=={'CD':80676}
    assert report['reuse']['totals']['original_supported']==0
    for which in 'CD':
        assert report['rescue'][which]['status']==[[0,0]]*8
    null=report['reuse_null']
    assert null['rows'][0]==[1,7,4] and null['denom']==len(null['rows'])
    assert null['ranks']==[sum(row[j]>=v for row in null['rows']) for j,v in enumerate(null['rows'][0])]
    assert null['native_cpu_s']+null['cpu_s']+sum(null['oracle_cpu'])<1500
    assert null['denom']==100
    record={'reproduce':'notes/work/WORK_W733.md, What was run. Timed logs and cap coverage can change on rerun.',
            'generated':files,'code':{p.name:describe(p) for p in sorted(Path(__file__).parent.iterdir())
                                    if p.suffix in ('.py','.cpp','.hpp')},
            'receipts':{k+'.json':describe(out/(k+'.json')) for k in names}}
    file=out/'manifest.json'
    file.write_text(json.dumps(record,indent=1)+'\n')
    sizes=[v['bytes'] for v in record['receipts'].values()]+[file.stat().st_size]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':run()
