"""Verify the stored bounds directly without a card-visit graph or optimization."""
import csv
from collections import defaultdict
import json
from pathlib import Path
import sys
import time

OUT=Path('results/work/W494')


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def payloads():
    rows=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index'])>=2:
                rows[r['message']].append(int(r['value']))
    return list(rows.values())


def layers(s,key,unknown=None):
    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
    for i,j in enumerate(s):
        if unknown is not None:
            k=i%(len(key)+unknown)
            if k<len(key):
                options=[(j+1+alphabet.index(key[k]))%83]
            else:
                options=range(83)
        elif key is None:
            options=range(83)
        else:
            options={82 if c=='*' else (j+1+alphabet.index(c))%83 for c in key}
        edges=[set() for _ in range(83)]
        for q in options:
            identity=list(range(83))
            chosen=identity.pop(j)
            identity.insert(q,chosen)
            for dst,source in enumerate(identity):
                edges[source].add(dst)
        yield j,edges


def check_path(events,row,k):
    tolls=row['paid']
    assert len(tolls)==len(events) and min(tolls)>=0
    rewards=[0]*83
    for (j,edges),price in zip(reversed(events),reversed(tolls)):
        rewards=[max(rewards[p] for p in targets) for targets in edges]
        rewards[j]=max(0,rewards[j]+1-price)
    bound=sum(tolls)+sum(rewards[:30])
    if k>=45:
        bound+=sum(rewards[68:])
    if k==56:
        bound+=sum(sorted(rewards[30:68])[-11:])
    assert len(events)-bound==row['deficit']
    return rewards


def measures(h):
    return [sum(c>0 for c in h),*(sum(sorted(h)[:83-k]) for k in (30,45,56)),
            sum(h[30:]),sum(h[30:68]),sum(sorted(h[30:68])[:27])]


def verify_paths(packet):
    prefix='EIVÄLTTÄMÄTTÄTIEDÄMITÄ'
    phrase=prefix+'TULEE'
    title='KORTITRIIMUJA'
    menus=dict(phrase=phrase,title=title,union=phrase+title+'TEKEE*',
               upper='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ*',free=None)
    rows=read('paths')['rows']
    assert set(menus)==rows.keys()
    checks=0
    for name,key in menus.items():
        for i,s in enumerate(packet):
            e=list(layers(s,key))
            for k in (30,45):
                check_path(e,rows[name][str(k)][i],k)
                checks+=1
    common=read('common')
    assert common['prefix']==measures(common['prefix_counts'])
    for length,data in enumerate(read('variable')['result']):
        mins=[0]*83
        totals=[0]*3
        for i,s in enumerate(packet):
            e=list(layers(s,prefix,length))
            for k,row in enumerate(data['panels'][i]):
                check_path(e,row,(30,45,56)[k])
                totals[k]+=row['deficit']
                checks+=1
            floor=[0]*83
            for j,edges in reversed(e):
                floor=[min(floor[p] for p in choices) for choices in edges]
                floor[j]+=1
            mins=[a+b for a,b in zip(mins,floor)]
        record=common['variable'][length]
        assert mins==record['minima'] and measures(mins)==record['measures']
        assert totals==data['bounds']
        assert record['best']==[max(x,y) for x,y in zip(totals,measures(mins)[4:])]
    print(checks,'verified path bounds')


def main():
    start=time.perf_counter()
    packet=payloads()
    assert len(packet)==9 and sum(map(len,packet))==1018
    trial=read('trial')
    audit=read('audit')
    assert trial['readings']==audit['TULEE']['readings']
    assert trial['nulls']==[p[0][:-1] for p in audit['N']['scores']]
    for name in ('N','chart'):
        for m in (1,2):
            rows=audit[name]['scores']
            scores=[max(pair[:m],key=lambda x:x[0]) for pair in rows]
            winner=max(scores,key=lambda x:x[0])
            r=audit[name][str(m*6)]
            assert r['best']==scores.index(winner) and r['score']==winner
            assert (1+sum(s[0]>=trial['winner'][0] for s in scores))/(1+len(rows))==r['p']
    moving=read('moving')
    target=moving['target']
    def longest(text):
        answer=run=0
        for c in text:
            run=run+1 if c.isalpha() or c==' ' else 0
            answer=max(answer,run)
        return answer
    assert target==max(longest(s) for panels in moving['readings'].values() for s in panels)
    for name in ('N','chart'):
        r=moving[name]
        scores=[entry[0] for entry in r['scores']]
        assert len(scores)==len(audit[name]['scores'])
        assert all(v>=max(a[0],b[0]) for v,(a,b) in zip(scores,audit[name]['scores']))
        assert r['best']==scores.index(max(scores))
        assert max(map(longest,r['panels']))==max(scores)
        assert r['p']==(1+sum(v>=target for v in scores))/(1+len(scores))
    schedules=read('support')['schedules']
    assert len(schedules)==135
    for r in schedules.values():
        assert sum(r['counts'])==1018 and measures(r['counts'])==r['total']
    verify_paths(packet)
    if '--partial' not in sys.argv:
        buckets=read('verb')['buckets']
        assert len(buckets)==6
        for n,b in enumerate(buckets):
            assert len(b)==6 and all(sum(d.values())==29**n for d in b)
            mins=[min(map(int,h)) for h in b]
            r=read('common')['variable'][n]
            assert all(x<=y for x,y in zip(r['measures'][1:4]+r['best'],mins))
            if n==5:
                for s in ('new','old'):
                    assert all(str(x) in h for h,x in zip(b,schedules[s+'/1/0']['total'][1:]))
        assert sum(sum(b[0].values()) for b in buckets)==21243690
    sizes=[p.stat().st_size for p in OUT.glob('*.json')]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),sum(sizes),time.perf_counter()-start)


if __name__=='__main__':
    main()
