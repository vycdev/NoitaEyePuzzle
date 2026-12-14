"""Cross-check compact W783 receipts after running all scripts."""
import json
from pathlib import Path
from math import comb

out=Path('results/work/W783')
def read(name):
    return json.loads((out/(name+'.json')).read_bytes())

def wide(first,second,expected,kinds,cases):
    a,b=read(first),read(second)
    for key in ('count','order','totals'):
        assert a[key]==b[key],(first,key)
    assert a['count']==expected
    if first=='orbit':
        assert a['packet_order']==b['packet_order'] and a['mode']==b['mode']==7
        assert a['schedules']==b['schedules']==['W','I','C']
    else:
        assert a['tags']==b['tags'] and a['want']==b['want']==expected
    assert len(a['totals'])==kinds*cases
    for z in a['totals']:
        assert len(z)==18 and z[0]==expected and z[15]==0
        assert all(x>=y for x,y in zip(z,z[1:16]))
    print(first,second,'max layers reached',max(sum(x>0 for x in z[1:16]) for z in a['totals']))
    print('CPU / elapsed',[(z['cpu'],z['wall']) for z in [a,b]])

if __name__=='__main__':
    s=read('screen')
    nulls=read('nulls')
    controls=read('controls')
    assert len(controls['plants'])==96 and all(not any(g[-2]) and any(g[-1]) for g in controls['plants'])
    assert len(nulls)==16 and sum(r[4] for r in s['raw_c_spans'])==246
    assert all(not any(row) for row in s['identity'].values())
    for packet in [s]+nulls:
        assert len(packet['cells'])==48
        assert all(row['n']==4096 and not row['copies_only'] and not row['passes'] for row in packet['cells'])
        assert all(not any(row[1:]) for row in packet['identity'].values())
    b=read('breaks')
    assert b['eyes']['exact_rows']==196608 and b['tiny']==44168
    for key,edges in [('82',8),('83',10)]:
        row=s['totals'][key]['all']
        assert not any(row['omit']) and sum(row['first'])==98304
        assert sum(row['pass_count'])==sum((15-i)*n for i,n in enumerate(row['fail_hist']))
        assert min(map(int,b['eyes']['profiles'][key]['edge_cuts']))==edges
    for k,j in b['eyes']['profiles']['both']['excluded_by_size'].items():
        assert 0<=j<=comb(15,int(k))
    p=read('positions')
    assert len(p['cases'])==17 and all(row[x] for row in p['cases'] for x in ['82','83'])
    assert all(p['cases'][0][w]['minimum']==6 for w in ['82','83'])
    assert p['tiny']==4096
    wide('orbit','verify',2147483646,3,9)
    assert read('check_orders')['verified']==17*393216
    extra=read('orders')
    assert len(extra['controls'])==192 and all(not any(z[-2]) and any(z[-1]) for z in extra['controls'])
    assert len(extra['packets'])==17
    for u in extra['packets']:
        assert len(u['cells'])==96 and all(not v[5] and not v[6] and sum(v[-1].values())==4096 for v in u['cells'])
    assert read('rank_controls')['delays']==2**26
    wide('rank','rankcheck',2**26+2594,2,34)
    sizes=[p.stat().st_size for p in out.iterdir() if p.is_file()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('PASS. Bytes, largest and total:',max(sizes),sum(sizes))
