"""Paired first-word propagation on the four open controls. No Eye inputs."""
import check
from check import OUT,random,json
from literal import ALPH,DECKS,texts
from itertools import product


def run():
    rng=random.Random(741)
    sm=check.tiny(rng)
    print(sm,flush=True)
    records=[json.loads((OUT/(name+'.json')).read_text())['large']['counts']
             for name in ('controls','preforce','memo','ahead')]
    lines=[];tags=[]
    j=0
    for alpha,book in zip(ALPH,texts()):
        for (b,deck),f,A in product(DECKS.items(),(1,3),(27,30,37)):
            if len(alpha)>A:continue
            packet,h,hint=check.plant(book,alpha,deck,f,A,rng)
            for p in packet:
                rng.randrange(83)
                for _ in p[1:]:rng.randrange(82)
            tag=[len(alpha),b,f,A]
            assert all(data[j]['tag']==tag for data in records)
            for arm in ['full','given_h','fault','null']:
                complete={(r['joint'],r['possible']) for d in records for r in d[j][arm] if 'cap' not in r}
                assert len(complete)<=1
            if any('cap' in y for y in records[-1][j]['full']):
                lines.append(check.query(deck,A,packet));tags.append(tag)
            j+=1
    a,b,t=check.compare(lines)
    print(tags,t,flush=True)
    for i,tag in enumerate(tags):
        idx=[x['tag'] for x in records[0]].index(tag)
        for r in [a[i],b[i]]:
            if not isinstance(r,dict):
                assert r[-2]>0
                for d in records:
                    for done in d[idx]['full']:
                        if 'cap' not in done:assert done['joint']==r[-2]
    (OUT/'pairs.json').write_text(json.dumps(dict(tiny=sm,tags=tags,event=a,words=b,times=t))+'\n')


if __name__=='__main__':run()
