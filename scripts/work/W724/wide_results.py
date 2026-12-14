"""Completed and capped parts of the width extension are counted separately."""
from collections import Counter
import csv
from prepare import G,O

def wider():
    def records(name):
        for line in (G/(name+'.log')).open():
            fields=line.split()
            if fields[0]=='cpu':
                break
            yield fields
    menu=[]
    for row in records('widemenu'):
        d,s,l,i,n=map(int,row[:5])
        assert n==len(row)-5
        menu.append((d,s,l,i,n))
    boundary={}
    for row in records('special'):
        d,s,l,i,n,r=map(int,row)
        assert r==n
        boundary[d,s,l,i,n]=r
    assert {key for key in menu if key[1] in (2,41)}==set(boundary)
    verified={}
    for record in records('widecheck'):
        index,count,passed,capped=map(int,record[:4])
        assert menu[index][4]==count
        verified[menu[index]]=passed,capped
    attempted=Counter()
    explicit=Counter()
    for row in records('wide'):
        if row[0]=='block':
            key=tuple(map(int,row[1:6]))
            assert key==menu[len(attempted)]
            attempted[key]=0
        else:
            lo,hi,cuts=map(int,row[:3])
            attempted[key]+=hi-lo+1
            if cuts<0:explicit[key]+=hi-lo+1
    summary=Counter()
    with (O/'wider.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('dir step lo frame preload phases verified_rejections capped unverified_or_unvisited'.split())
        for key in menu:
            d,s,l,i,n=key
            passed,capped=verified.get(key,(0,0))
            assert attempted[key]>=passed+capped and explicit[key]>=capped
            if key in boundary:
                passed=n
                capped=0
            else:
                summary['odd_blocks']+=1
                summary['odd_initial']+=n
                summary['odd_excluded']+=passed
                summary['odd_complete_blocks']+=passed==n
                summary['odd_explicit_caps']+=explicit[key]
                summary['odd_unchecked']+=attempted[key]-explicit[key]-passed
                summary['odd_unvisited']+=n-attempted[key]
            out.writerow([d,s,l,1+2*(i//2),i%2,n,passed,explicit[key],n-passed-explicit[key]])
    summary['boundary_live_blocks']=len(boundary)
    summary['boundary_rejected']=sum(boundary.values())
    return dict(summary)
