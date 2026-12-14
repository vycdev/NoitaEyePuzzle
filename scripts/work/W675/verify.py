"""Audit input equality, counts, limits and result sizes. No broad directory scans."""
import csv
import json
from collections import Counter
import screen as s
from timing import DIR

def read(name):
    return json.loads((s.OUT/(name+'.json')).read_text())

def native(stage):
    raw=(s.OUT/(stage+'.txt')).read_bytes()
    assert raw==(DIR/(stage+'.fast')).read_bytes()==(DIR/(stage+'.physical')).read_bytes()
    return list(csv.DictReader(raw.decode().splitlines(),delimiter=' '))

def inputs():
    manifest={}
    for name in ['timing','legal','width','window','tails','orders','trie','hold']:
        raw=(DIR/(name+'0.in')).read_bytes()
        assert raw==(DIR/(name+'1.in')).read_bytes()
        manifest[name]={'bytes_each':len(raw),'sha256':s.sha(raw)}
    return manifest

def stats(stage):
    rows=native(stage)
    total=Counter()
    for row in rows:
        if row['group'].startswith('subset'):
            continue
        for key in ('settings','trials','nodes','ambiguous','forks','extra','paths','caps',
                    'too_wide','dead','trials_pruned','paths27','paths30','top','pass27','pass30',
                    'literal27','literal30','valid_steps'):
            if key in row:
                total[key]+=int(row[key])
        for key in ('best','max27','max30','joint'):
            if key in row:
                total[key]=max(total[key],int(row[key]))
        if 'histogram' in row:
            hist=list(map(int,row['histogram'].split(',')))
            assert len(hist)==int(row['best'])+1 and hist[-1] and sum(hist)==int(row['trials'])
        assert int(row['trials'])==int(row['settings'])*(1 if stage=='window' else 9)
    return total

def verify():
    first=read('primary')
    repeat=read('primary_replay')
    assert all(first[k]==repeat[k] for k in ('keys_sha','trials_sha'))
    assert not first['complete'] and not first['stats']['all']['capped']
    assert first['stats']['all']['trials']==repeat['replayed']==17*4*14*8*9
    assert 54 not in repeat['prediction']['30']['read']
    agg={k:stats(k) for k in ('timing','legal','width','window','phase','tails','orders','hold')}
    assert agg['timing']['settings']==(17*2*4*2*(83*83+48)+17*4*(13+4))*8
    assert agg['legal']['settings']==17*2*39*8
    assert agg['width']['settings']==(17*83+83*82)*4*2*8
    assert agg['window']['trials']==(952+1326+6)*4*83*sum(n-63 for n in s.LENS)
    assert agg['phase']['settings']==(83*(164+2)+4)*2*4*7*8
    assert agg['tails']['settings']==17*3*3*2*4*83*4
    assert agg['tails']['trials']==agg['tails']['top']+agg['tails']['too_wide']
    assert agg['hold']['settings']==324*83*4*8
    assert agg['orders']['settings']==(1496//2)*8*(27*18+30*8)*8
    for stage,t in agg.items():
        assert not any(t[k] for k in ['paths','paths27','paths30','pass27','pass30'])
        if stage!='width':
            assert not t['caps']
    delay=read('delay')
    assert agg['width']['caps']==len(delay['overflow'])==delay['totals']['unshifted_capped']==10
    assert delay['totals']['full']==0 and delay['totals']['max_nodes']<100000
    assert delay['totals']['checks']*83==17*4*83*8*9
    assert [row['depth'] for row in read('prefix_checks')]==[8,18,10,18]
    product=read('product')
    for i in [0,1]:
        assert product==json.loads((DIR/f'product{i}.json').read_text())
    for name,z in product['groups'].items():
        assert z['banks']==z['control_open']+z.get('control_cap',0)
        assert z['settings']*9==sum(z.get(k,0) for k in ('open','slot','prefix','cap'))
    rows=native('trie')
    ids=[[row[k] for k in ('group','tag','deck','frame')] for row in rows]
    assert ids==product['joint_unknown']
    trie={}
    for row in rows:
        part='cut' if '_cut' in row['tag'] else 'other'
        counts=trie.setdefault(row['group']+'_'+part,Counter())
        counts['short_'+row['short']]+=1
        counts['full_'+row['full']]+=1
        assert (row['short']=='closed')==(row['full']=='skip')
        assert max(int(row[x]) for x in ('states12','statesAll'))<=100000
    cached=native('contradictions')
    fields=['group','tag','deck','frame']
    assert [[z[k] for k in fields] for z in cached]==[
        [z[k] for k in fields] for z in rows if z['full']=='cap']
    assert all(0<int(z['calls'])<=100000 for z in cached)
    assert all(int(z['root_pins'])>0 for z in cached if z['status']=='closed')
    literal=Counter()
    for item in [first['stats']['all']]+[agg[k] for k in ('timing','legal','phase','tails','orders','hold')]:
        for k in ('settings','trials','forks','ambiguous'):
            literal[k]+=item.get(k,item.get('ambiguous_trial',0) if k=='ambiguous' else 0)
    assert literal==dict(settings=57318704,trials=515868336,forks=6366067,ambiguous=5449963)
    summary={'inputs':inputs(),'native':agg,'joint_trie':trie,'literal':literal,
             'cached':Counter(z['status'] for z in cached)}
    s.save('verified',summary)
    paths=['primary','primary_replay','delay','prefix_checks','legal_checks','product','verified']
    sizes=[(s.OUT/(n+'.json')).stat().st_size for n in paths]
    sizes+=[(s.OUT/(n+'.txt')).stat().st_size for n in list(agg)+['trie','contradictions']]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),'receipts, bytes',sum(sizes),'largest',max(sizes))
    print(agg,trie)

if __name__=='__main__':
    verify()
