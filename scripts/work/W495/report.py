"""Cross-check compact receipts and print descriptive null intervals."""
import json
from common import R,FIELDS,INF,T,save

def get(name):
    return json.loads((R/(name+'.json')).read_text())

def interval(xs):
    a=sorted(xs)
    assert len(a)==999
    return [a[i] for i in [24,499,974]]

obs=get('observed')
a=[row[0] for lang in ['EN','FI'] for row in obs['observed'][lang]]
lines=get('lines')
words=get('words')
extra=get('word_replay')
replay=get('replay')
assert [row[:15] for row in lines['observed']]==a
assert len(words['rows'])==len(extra['rows'])==len(lines['rows'])==999
for i,k in enumerate(['EN0','EN1','FI0','FI1']):
    c=a[i]
    assert len(replay['whole'][k])==c[4]
    assert min((x['errors'] for x in replay['whole'][k]),default=INF)==c[12]
    for j in [0,1]:
        m=get('masks')[k]
        assert sum(m['masks'][j])==c[j]
        assert m['counts'][j]['six']==c[2+j*2]
        assert m['masks'][j][511]==c[3+j*2]
    assert get('relax')[k]['all']['n']==c[2]
    assert get('boundary')['rows'][k[:2]+'base'][i%2]['word'][:2]==c[4:6]

out={}
for name,menus in [('words',[[x+y for x,y in zip(row,ext)] for row,ext in zip(words['rows'],extra['rows'])]),
                   ('lines',lines['rows'])]:
    stats={}
    for k in (2,3,4,5,12,16,17):
        stats[lines['fields'][k]]=[interval([row[i][k] for row in menus]) for i in range(4)]
    for k in (12,13):
        best=min(x[k] for x in a)
        scores=[min(x[k] for x in row) for row in menus]
        n=sum(x<=best for x in scores)
        stats['pooled_'+FIELDS[k]]=dict(best=best,le=n,equal=scores.count(best),empty=scores.count(INF),
                                       interval=interval(scores))
        if k==12 and name=='words': assert words['p']==(1+n)/1000
    assert not any(any(x[6:11]) for row in menus for x in row)
    print(name,stats)
    out[name]=stats
tasks=['words','lines','replay','conditional','relax','bounds','boundary',
       'masks','word_replay','controls','geometry']
out['seconds']={name:get(name)['seconds'] for name in tasks}
print(out['seconds'])
save('summary.json',out)
