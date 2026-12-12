"""Audit all four predeclared multiplicity adjustments and report a combined sensitivity."""
from pathlib import Path
from fractions import Fraction as F
import json
out=Path('results/work/W525')
def read(name):return json.loads((out/(name+'.json')).read_text())

def holm(rows):
    items=sorted(rows,key=rows.get)
    running=F()
    result={}
    for i,k in enumerate(items):
        running=max(running,(len(rows)-i)*rows[k])
        result[k]=min(F(1),running)
    # Check via rejection until the first failed step.
    accepted=set()
    for i,k in enumerate(items):
        if rows[k]>F(1,20*(len(items)-i)):break
        accepted.add(k)
    assert accepted=={k for k,x in result.items() if x<=F(1,20)}
    return result

def main():
    groups={}
    raw={}
    for name,n,tab,m in [
        ('7',5000,read('placement'),32),
        ('9',5000,{x['key']:x for x in read('blocktest')['tests']},24),
        ('11',2000,{x['label']:x for x in read('identity')},24)]:
        assert len(tab)==m
        p={k:F(x['rank'],n) for k,x in tab.items()}
        adj=holm(p)
        assert all(float(v)==tab[k]['holm'] for k,v in adj.items())
        groups[name]=sum(x<=F(1,20) for x in adj.values())
        raw.update({name+'/'+k:x for k,x in p.items()})
    direct=read('direct')
    tab={tag+'/'+arm:row for tag,val in direct.items() if tag!='seconds'
         for arm,row in val['paired'].items()}
    assert len(tab)==24
    p={k:F(x['p']) for k,x in tab.items()}
    adj=holm(p)
    assert all((v<=F(1,20))==tab[k]['pass'] for k,v in adj.items())
    groups['8']=sum(v<=F(1,20) for v in adj.values())
    raw.update({'8/'+k:x for k,x in p.items()})
    assert len(raw)==104
    adj=holm(raw)
    passed={g:sum(x<=F(1,20) for k,x in adj.items() if k.split('/')[0]==g) for g in groups}
    print('local',groups,'global',passed)
    for k,x in adj.items():
        if x<=F(1,20) and not k.startswith('8/'):print(k,float(x))
    (out/'menus.json').write_text(json.dumps(dict(local=groups,globalCounts=passed,
            adjusted={k:str(v) for k,v in adj.items()}))+'\n')
if __name__=='__main__':main()
