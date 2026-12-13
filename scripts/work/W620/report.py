"""Cross-file consistency and compact descriptive summary."""
from pillar import *
from collections import Counter


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


trial=read('trial')
checks=read('checks')
s=[r['max'] for r in trial['actual']]
assert len(s)==60 and len(checks['primary'])==199 and len(checks['prefix'])==999
scores=[max(s[i],s[30+i]) for i in range(30)]
report=dict(orders=scores,null_ge=sum(max(x)>=max(s) for x in checks['primary']),
            prefix_ge=sum(x[0]>=max(s) for x in checks['prefix']))
assert (report['null_ge']+1)/200==trial['p']
aliases=[]
for n in SIZES:
    assert len({tuple(plan(n,a)) for a in MENU})==60
    aliases.append([len({tuple(k for _,k in plan(n,a)) for a in MENU if a[0]==mode})
                    for mode in ('len','sum')])
report['maskCounts']=aliases
assert aliases[4]==[1,1]
dam=read('damage')
report['damage']=[]
for i in range(5):
    rows=[r[i] for k,v in dam.items() if k!='seconds' for r in v]
    assert len(rows)==200
    report['damage'].append([sum(x[j] for x in rows) for j in range(3)]+
                            [sum(x[4]>1 for x in rows),min(x[5]-x[6] for x in rows)])
natural=read('natural')
plants=read('plants')
report['natural']={}
for key,r in natural.items():
    if key=='seconds':
        continue
    body=[x for x in plants[key[:2]]['rows'] if x['mode']==key[2:]]
    values=[x[-1] for x in r['direct'] if x[-1]]
    pooled=r['samples']
    assert len(body)==50
    assert all(x[0]>=30 for x in values+pooled)
    report['natural'][key]=dict(eligible=sum(all(x['legal']) for x in body),
        legalStarts=sum(r['sizes']),direct=len(values),directWins=sum(x[1]>x[2] for x in values),
        pooled=len(pooled),pooledWins=sum(x[1]>x[2] for x in pooled),
        edits=sum(x['changed'] for x in body))
for lang in ('EN','FI'):
    for row in plants[lang]['rows']:
        assert row['plain'][0]>=30 and row['fixed'][0]>=30
        assert all(row[k][1]>row[k][2] for k in ('plain','fixed'))
for arm,v in read('prose').items():
    if arm=='seconds':
        continue
    assert v['hi']==v['lo']+1 and all(r[1]!=-1 for r in v['rows'])
    assert [r[:2] for r in read('groups')[arm]]==[[v['hi'],0],[v['lo'],1]]
for row,free in zip(read('bounds')['rows'],read('free')['rows']):
    assert max(x[0] for x in row)<=free[0]<=free[1]
marginal=read('rank')
replay=read('rank_replay')
for name in ['len9','len10','len11','len12','sum11','sum12']:
    assert marginal[name]==replay[name]
joint=read('coincident')
audit=read('intersection')
for k in ('11','12'):
    denom,l,su,both,either=joint[k]
    assert denom==326918592000 and either==l+su-both
    assert [denom,l,both]==audit[k]
    assert l==marginal['len'+k][2]*288 and su==marginal['sum'+k][2]
worse=denom-joint['11'][-1]
better=joint['12'][-1]
report['word_orders']=dict(below=worse,tied=denom-worse-better,above=better,total=denom)
bulk={}
for name in ['read.txt','recount.txt']:
    file=BULK/name
    if file.exists():
        bulk[name]=dict(size=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
assert bulk['read.txt']==trial['read']
report['bulk']=bulk
print(json.dumps(report,indent=1))
(OUT/'summary.json').write_text(json.dumps(report,indent=1)+'\n')
