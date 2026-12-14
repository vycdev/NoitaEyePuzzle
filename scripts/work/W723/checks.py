"""Cross-check regenerated compact receipts and inventory the supporting files."""
import csv
import hashlib
import json
import subprocess
from collections import Counter
from boundary import GEN,OUT,P,G,S,H,save
from verify import ph


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def rolling():
    state=read('calibration')
    check=subprocess.check_output([GEN/'rolling'],input=str(state['origin']),text=True)
    for line in check.splitlines():
        key,*data=line.split()
        assert {k:int(n) for k,n in zip(data[::2],data[1::2])}==state['nonzero'][key]
    assert len(check.splitlines())==4


def diagram():
    raw=subprocess.check_output([GEN/'diagram'],text=True)
    answers=[]
    for line in raw.splitlines():
        order,c,status,d,start,active,peak,allocated,cpu,*missing=line.split()
        missing=set(map(int,missing))
        c=int(c)
        d=int(d)
        start=int(start)
        x=S*pow(G,-start,P)%P
        left=start
        gaps=missing.copy()
        while left>0:
            steps,y=ph.swap_tape(x,c)
            hit=ph.apply(steps).index(0)
            if hit and hit not in gaps:
                k=next(i for i,(_,a) in enumerate(steps,1) if a==0)
                x=x*pow(G,k,P)%P
                left-=k
                final=False
            else:
                x=y
                left-=c
                final=bool(hit)
                if hit:
                    gaps.remove(hit)
        assert not gaps and final and x==S and left==0
        if status=='complete':
            assert d==H or d-start>=c
        answers.append(dict(order=int(order),cost=c,status=status,through=d,witness=start,
                            missing=sorted(missing),active=int(active),peak=int(peak),
                            allocated=int(allocated),cumulative_cpu=float(cpu)))
    assert len(answers)==4
    for a,b in zip(answers[:2],answers[2:]):
        if a['status']==b['status']=='complete':
            assert a['active']==b['active'] and a['witness']==b['witness']
    save('diagram',answers)


def audit():
    raw=subprocess.check_output([GEN/'audit'],text=True)
    v=json.loads(raw)
    d=read('delayed')
    assert v['tables']==d['unordered'] and v['complete_packets']==d['packets']
    assert v['panels']==sum(a['panels'] for a in d['trials'].values())
    assert v['blocked']==v['panels']-sum(a['full_panels'] for a in d['trials'].values())
    cuts=(GEN/'cuts.tsv').read_bytes()
    assert v['cuts']==len(cuts.splitlines())-1
    assert (GEN/'A.txt').read_bytes()==(GEN/'B.txt').read_bytes()
    (OUT/'cuts.tsv').write_bytes(cuts)
    save('audit',v)


def validate():
    h=read('conflicts')['hist']
    rows=list(csv.DictReader((OUT/'cliques.tsv').open(),delimiter='\t'))
    assert len(rows)==len(set(r['packet'] for r in rows))==6592
    for rule in ('cycle','fresh','partial','common'):
        assert Counter(str(bin(int(r[rule],16)).count('1')) for r in rows)==h[rule]
    assert read('replay')['trials']=={}
    assert all(not x['hits74'] and not x['hits82'] for x in read('boundary')['records'][:2])
    stats=read('types')
    follow=read('block_bounds')['remaining']
    assert sum(stats['partitions'])==21147
    assert read('weighted')['remaining']==len(follow)
    for row in (OUT/'types.txt').read_text().splitlines()[18:]:
        key,_,_,_,*closed=row.split()
        for i,k in enumerate(follow[key],5):
            assert k<=stats['partitions'][i]-int(closed[i])
    assert read('omissions')['stats']['edges']==703*read('omissions')['stats']['proved']
    names=['A.txt','B.txt','tables.txt','cuts.tsv','panels.txt','packets.txt','pool.csv',
           'shared.csv','blockweights.csv','frontier.txt']
    manifest={}
    for name in names:
        p=GEN/name
        f=hashlib.sha256()
        with p.open('rb') as stream:
            for chunk in iter(lambda:stream.read(1<<18),b''):
                f.update(chunk)
        manifest[name]=[p.stat().st_size,f.hexdigest()]
    save('manifest',dict(command='sh scripts/work/W723/run.sh',bulk_bytes_sha256=manifest))
    lengths=[p.stat().st_size for p in OUT.iterdir() if p.is_file()]
    assert max(lengths)<2**20 and sum(lengths)<5*2**20
    print('validated',len(lengths),max(lengths),sum(lengths))


if __name__=='__main__':
    rolling()
    diagram()
    audit()
    validate()
