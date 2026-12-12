"""Audit controls, packet integrity, first mismatches and joint multiplicity."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,hashlib,json,time
from screen import OUT,NAMES
from period import D,load_packets

def read(name):return json.loads((OUT/(name+'.json')).read_text())

def main():
    start=time.perf_counter()
    ss=read('screen')
    csv_rows=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']):
                csv_rows[r['message']].append((int(r['row_pair']),int(r['digits_base5'],5)))
    alphabet=sorted({v for row in csv_rows.values() for _,v in row})
    packets=list(csv_rows.values())
    heads=[alphabet.index(row[0][1]) for row in packets]
    source=[[alphabet.index(v) for j,v in row[1:]] for row in packets]
    assert len(set(heads))==1 and alphabet[heads[0]]==66 and sum(map(len,source))==1018
    for k,ps in enumerate(load_packets()):
        if not k:assert ps==source
        for i,p in enumerate(ps):
            assert all(a!=b for a,b in zip([heads[i]]+p,p))
            assert sorted(p)==sorted(source[i])
            if k>999:
                pairs=[j for j,v in packets[i][1:]]
                assert sorted(zip(pairs,p))==sorted(zip(pairs,source[i]))
    assert k==1998
    # Previous positions rather than first occurrences. Check actual witness
    # order by enumerating the earlier members at the differing clock.
    words={'A':'NOITA ON TÄYNNÄ SALAISUUKSIA','B':'ONKO KAIKKI SALAISUUDET JO PALJASTETTU'}
    def tokens(w,t):
        letters=[]
        for i,c in enumerate(w):
            if c==' ':continue
            if t=='I':u='initial' if i==0 or w[i-1]==' ' else 'other'
            else:u='start' if not letters else ('vowel' if letters[-1][0] in 'AEIOUYÄÖ' else 'consonant')
            letters.append(c+u)
        return letters
    def prev(x):
        last={}
        a=[]
        for i,c in enumerate(x):
            a.append(last.get(c,-1))
            last[c]=i
        return a
    def first(x,y):
        for j,(a,b) in enumerate(zip(prev(x),prev(y))):
            if a!=b:return [next(i for i in range(j) if (x[i]==x[j])!=(y[i]==y[j])),j]
    checked=Counter()
    for r in ss['rows']:
        a,b=[tokens(words[c],r['tag']) for c in r['order']]
        idx=NAMES.index(r['panel'])
        p=source[idx]
        stop=ss['ends'][idx][r['end']]-1
        if stop<len(a)+len(b):
            assert r['status']=='overlap'
            continue
        left=p[:len(a)]
        right=p[stop-len(b):stop]
        assert first(a,left)==r['left_fail']
        assert first(b,right)==r['right_fail']
        assert first(a+b,left+right)==r['joint_fail']
        checked[r['end']]+=1
    scores=[list(map(int,l.split())) for l in (D/'check.txt').read_text().splitlines()]
    assert len(scores)==1999
    tails={f'primary{i}':v for i,v in enumerate(ss['tails'])}
    for l,q in read('hom')['tails'].items():
        i=int(l.endswith('BA'))
        rows=scores[1:1000] if l.startswith('N1') else scores[1000:]
        assert Counter(s[i] for s in rows)=={int(k):v for k,v in q['hist'].items()}
        assert scores[0][i]==q['obs']
        tails['hom'+l]=q['p']
    for task in ('period','isolated'):
        for label,p in read(task)['tails'].items():tails[task+label]=p
    assert len(tails)==16
    adj={}
    bound=0.
    for j,key in enumerate(sorted(tails,key=tails.get)):
        bound=max(bound,min(1,(len(tails)-j)*tails[key]))
        adj[key]=round(bound,6)
    manifest={f.name:[f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()] for f in [D/'inputs.txt',D/'check.txt']}
    result=dict(checked=checked,packets=k+1,raw=tails,holm=adj,bulk=manifest,seconds=time.perf_counter()-start)
    print(result)
    (OUT/'audit.json').write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':main()
