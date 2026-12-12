"""Cross-check counts, predicate boundaries and task-specific artifact limits."""
import csv,json,hashlib
from collections import Counter
from inputs import OUT,WORK,T,packets

def read(name):return json.loads((OUT/(name+'.json')).read_text())
def rows(name):return list(map(json.loads,(OUT/(name+'.jsonl')).read_text().splitlines()))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    report={}
    info=read('inputs')
    pilot=packets.read(T+'PILOT.json')
    old={r['label']:r for r in pilot['rows']}
    panel=rows('panel')
    assert len(panel)==48 and all(x['status']=='UNKNOWN' for x in panel)
    for r in panel:
        label,arm=r['label'].rsplit('_',1)
        if arm=='joint':
            h=old[f"pilot_T2_{label}_{info[label]['index']:02}"]
            assert h['sha256']==info[label]['sha256']
            for field in ('variables','constraints'):
                if field in h: assert r[field]==h[field]
    report['primary_cpu_samples']=sum(x['cpu_sample'] for x in panel)
    report['primary_wall_sum']=sum(x['wall'] for x in panel)
    cert=read('replay')
    assert len(cert['supplied'])==8 and len(cert['local'])==24
    report['true_positions']=sum(x[0] for x in cert['supplied'].values())
    report['local_positions']=sum(cert['local'].values())
    for name in ['dev','dev2','split','joint']:
        x=rows(name)
        assert len(x)==dict(dev=12,dev2=6,joint=24,split=24)[name]
        ids={r['label']+str(r['split']) for r in x if r['status']=='SAT'}
        assert ids==set(cert['runs'][name])
        report[name]=dict(sat=sorted(ids),cpu=sum(r['cpu'] for r in x),
                          evaluations=sum(r['calls'] for r in x))
    toy=read('toys')
    hy=read('hybrid')
    for r in list(csv.reader((OUT/'hybrid_interrupted.tsv').open(),delimiter='\t'))[1:]:
        k='toy_'+r[0]+'_T2_alternate'
        assert list(map(int,r[1:]))==toy[k]['reset_counts']+[hy[k][a]['signatures'] for a in ('readers','moves')]
    gr=Counter()
    for k,row in hy.items():
        if k.endswith('true'):
            assert all(x['signatures'] for x in row.values())
            continue
        if toy[k]['split']['status']=='UNSAT': gr['split_unsat']+=1
        elif toy[k]['joint']['status']=='SAT': gr['joint_sat']+=1
        else:
            gr['+'.join(a for a,r in row.items() if not r['signatures']) or 'only_both']+=1
    report['legal_toys']=gr
    checks=[v for case in hy.values() for r in case.values() for v in [r]+([r['reverse']] if 'reverse' in r else [])]
    report['hybrid_cp']=Counter(r['status'] for r in checks)
    report['hybrid_cp_cpu']=sum(r['cpu'] for r in checks)
    report['hashes']={str(p):digest(p) for p in [WORK/'jobs.json',*sorted((WORK/'reconstructed_books').glob('*.html'))]}
    print(json.dumps(report,indent=1))
    (OUT/'summary.json').write_text(json.dumps(report,indent=1)+'\n')
    sizes=[p.stat().st_size for p in OUT.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(max(sizes),sum(sizes))
if __name__=='__main__':main()
