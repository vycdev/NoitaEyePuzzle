"""Rejoin sealed decisions to evaluation IDs and check fixed cohort counts."""
import hashlib
import json
from pathlib import Path
from transferfit import labels

out = Path('results/work/W484')
arms = 'DOA'


def read(name,seal=None):
    raw = (out/(name+'.json')).read_bytes()
    if seal:
        assert hashlib.sha256(raw).hexdigest()==seal
    return json.loads(raw)


def count(ids,bits,classes=arms):
    assert len(set(map(tuple,ids)))==len(ids)==len(bits)
    assert sorted(map(tuple,ids))==sorted((i,a) for i in range(len(bits)//3) for a in classes)
    return [sum(int(v) for (_,y),v in zip(ids,bits) if y==x) for x in classes]


def holm(values):
    running = 0
    adjusted = {}
    for j,k in enumerate(sorted(values,key=values.get)):
        running = max(running,(len(values)-j)*values[k])
        adjusted[k]=min(1,running)
    return adjusted


def check(blocks=True):
    primary = read('primary')
    calls = read('calls',primary['calls_sha256'])
    families = {k:{} for k in ['exchange','transfer','matched','moments','sparse','trace','blocks']}
    for lang in ['EN','FI']:
        rows = primary[lang]['cases']
        assert all(calls[lang][str(j)]==list(r[2][:3]) for j,r in enumerate(rows))
        for t,model in enumerate(['full','support','twin','signs','vowels']):
            m = primary[lang]['matrix'][model]
            for j,b in enumerate(arms):
                assert count([r[:2] for r in rows],[r[2][t]==b for r in rows])==[row[j] for row in m]
        ex = read('exchange')[lang]['summary']
        assert ex['obs'][0]==primary[lang]['matrix']['full'][0][0]
        for j in range(2):
            families['exchange'][lang+str(j)] = ex['exchange'][j][-1]
        for view in ['masked','full']:
            name = lang+'_'+view
            tr = read('transfer')[lang][view]
            pred,margin,cuts = read('transfer_'+name,tr['seal'])
            for j,label in enumerate(labels):
                assert count(tr['ids'],[p[j] for p in pred])==tr['counts'][label]
            mt = read('matched')[lang][view]
            cp,sc = read('matched_'+name,mt['seal'])
            for j in range(3):
                assert count(mt['ids'],[p[j] for p in cp],'SCD')==mt['counts'][j]
                assert all(int(p[j])==(x[j]>mt['cuts'][j]) for p,x in zip(cp,sc))
            mo = read('moments')[lang][view]
            for k,entry in mo.items():
                mc = read('moments_'+name+'_'+k,entry['seal'])
                for j in range(2):
                    assert count(tr['ids'],[p[j] for p in mc])==entry['counts'][j]
                    if k=='observed':
                        assert [p[j] for p in mc]==[int(p[j]) for p in pred]
            for j in range(2):
                families['transfer'][name+str(j)] = tr['wins'][j][-1]
                families['matched'][name+str(j)] = mt['wins'][j][0][-1]
                families['moments'][name+str(j)] = mo['residual']['wins'][j][-1]
            families['trace'][name] = read('trace')[lang]['summary'][view]['wins'][-1]
            assert len(read('cycle')[lang]['cases'][view])==128
        sp = read('sparse')[lang]
        for k,(cut,scores,decisions) in read('sparse_'+lang,sp['seal']).items():
            for j in range(2):
                assert count(sp['ids'],[p[j] for p in decisions])==sp[k]['counts'][j]
                assert all(p[j]==(s[j]>cut) for p,s in zip(decisions,scores))
                if 'rich' in k:
                    families['sparse'][lang+k+str(j)] = sp[k]['wins'][j][-1]
        if blocks:
            b = read('blocks')[lang]
            sealed = read('blocks_'+lang,b['seal'])
            for j,r in enumerate(b['blocks']):
                for order in ['alpha','random']:
                    for k,bits in enumerate(sealed[str(j)+order]):
                        assert bits.count('1')==sum(sum(t[order][k]) for t in r.values())
            for arm,x in b['discord'].items():
                families['blocks'][lang+arm] = x[-1]
    for k,v in families.items():
        if v:
            a = holm(v)
            print(k,len(v),sum(x<=.05 for x in a.values()),max(a.values()))
    print('Call joins and seals passed.')


if __name__=='__main__':
    check()
