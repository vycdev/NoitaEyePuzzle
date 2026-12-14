"""Refit the N observation against the entire known prefix list."""
from common654 import data, cpu, allmoves, solve, save, replace
from audit654 import read
from restore654 import all_ranks

def run():
    start=cpu()
    p,r=data()[8]
    row=read('restore')['rows'][-1]
    assert row['pair']==9
    for e in row['preps']: p=solve.change(p,e)
    i=row['panel']
    w=row['witness']
    q=replace(p,i,p['crib'][i][:30]+w['before'])
    moves,status=allmoves(9,r)
    assert status=='EXHAUSTED'
    hits,times=all_ranks(q,dict(offers=moves),i,w['trueGap'],w['sig'])
    assert sorted(list(e) for e in hits if e[0]<=8)==w['support']
    print(sorted(hits),cpu()-start)
    save('alloffers.json',dict(cpu=cpu()-start,support=sorted(hits),times=times))
if __name__=='__main__': run()
