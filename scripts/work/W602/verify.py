"""Cross-check compact W602 receipts after the individual experiment replays."""
from common import *
from statistics import median

def get(name):
    return json.loads((OUT/(name+'.json')).read_text())

def calls(pair):
    # Holm adjusted inclusive numerators, in original cell order.
    result=[False]*4
    adjusted=[0]*4
    mx=0
    for rank,t in enumerate(sorted(range(4),key=lambda j:max(pair[j]))):
        mx=max(mx,max(pair[t])*(4-rank))
        adjusted[t]=min(mx,200)
        result[t]=mx<=10
    return result,adjusted

def verify():
    head,eye,pins=eyes()
    pins.update({p.name:sha256(p.read_bytes()).hexdigest() for p in BOOKS.values()})
    s=get('summary')
    assert s['head']==head and s['pins']==pins
    avail=s['source']
    total=sum(sum(x[1]) for x in avail)
    assert total==279647
    obs=get('observed')
    nulls=[get('N'),get('words')]
    assert len(obs)==49 and all(len(d)==49*199 for d in nulls)
    cal=get('calibration')
    for q,packet in enumerate(obs):
        nums=[]
        for t,vec in enumerate(packet):
            score=[9-vec.count(0),sum(vec)]
            p=[[1+sum(line[t][i]>=score[i] for line in table[q::49]) for i in [0,1]] for table in nulls]
            assert p==cal[q][t]['tails'] and score==cal[q][t]['score']
            nums.append([v[1] for v in p])
        detected,_=calls(nums)
        assert [x['call'] for x in cal[q]]==[bool(detected[t] and all(packet[t])) for t in range(4)]
    assert not any(sum(vec) for vec in obs[0])
    assert not any(sum(cell) for series in nulls for record in series for cell in record)
    hard=get("hard")["data"]
    for i in range(24):
        for a in range(2):
            assert cal[1+2*i][2*(i%2)+a]['call']
            assert not any(x['call'] for x in cal[2+2*i])
            assert hard[1+3*i][2*(i%2)+a][2]
            assert not any(x[2] for x in hard[2+3*i])
    for h in range(2):
        for p in range(9):
            for a in range(2):
                k=h*18+a*9+p
                cell=avail[h][1][a*9+p]
                assert cell>0 and get('inventory')['counts'][h][a*9+p][:2]==[cell,0]
                assert sum(get('strict_check')['data'][k])==cell
                assert all(v[0]==v[1][0] for v in get('strict')['data'][k][1])
                assert get('ordered_replay')['data'][k]==[get('ordered')['data'][k][0],0]
                for d in range(2):
                    x=get('partial')['data'][h*4+a*2+d][p]
                    assert max(x[0],x[6])<12 and x[12:14]==[cell,0]
            assert get('skip2')['data'][h*2][p]['scan'][-1][0]==get('skip2')['data'][h*2+1][p]['scan'][-1][0]
    assert len(get('anycheck')['data'])==72 and all(not row[-1] for row in get('anycheck')['data'])
    assert len(get('frontier_check')['data'])==18
    assert all(not diff for n,diff in get('partial')['equal'])
    assert sum(n for n,diff in get('partial')['equal'])==689
    table=get('near')['data']
    observed=get('near_observed')
    perm=get('near_priorities')
    rc=get('nearcheck')
    assert observed[:1]+observed[49:]==rc['obs']
    assert [r[0] for r in perm]==rc['sums']
    adjusted=[]
    for q,row in enumerate(table):
        pairs=[]
        for t,cell in enumerate(row):
            cost=sum(observed[q][t])
            n=[sum(z[t]) for z in observed[49:]]
            o=[x[q][t] for x in perm]
            assert len(n)==len(o)==199
            pair=[1+sum(v<=cost for v in vals) for vals in (n,o)]
            assert cell[:3]==[cost]+pair
            pairs.append(pair)
            if q==0:print(t,cost,[(min(v),median(v),max(v)) for v in (n,o)],pair)
        tests,adj=calls(pairs)
        adjusted.append(adj)
        assert tests==[c[3] for c in row]
    print('Holm E',adjusted[0])
    powers=[sum(table[1+2*i][2*(i%2)+a][3] for i in range(24)) for a in (0,1)]
    false=sum(any(c[3] for c in v) for v in table[2::2])
    print('near calibration',powers,false)
    assert all(observed[1+2*i][2*(i%2)+a]==[1]*9 for i in range(24) for a in range(2))
    names="""N anycheck anylength availability branches calibration capacity frontier_check
        frontier_first frontier_second hard hard_observed hard_plants hard_replay hard_words
        inventory near near_observed near_priorities nearcheck observed ordered ordered_replay
        partial plants repair replay skip2 skipcheck strict strict_check summary trim words""".split()
    sizes=[(OUT/(name+'.json')).stat().st_size for name in names]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print(len(names),'receipts, bytes total and maximum',sum(sizes),max(sizes))
    print('All checks complete.')

if __name__=='__main__':verify()
