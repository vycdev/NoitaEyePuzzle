"""Reconcile all partitions, recompute positive states and publish compact totals."""
from positions import ref,G,R,TARGETS,json,csv,hashlib,time,collections,B,P
from ports import port_seed,get
from sources import read,NT,RAW,desc
from coupled import locations,masks
from pathlib import Path

def source_data():
    extra={}
    for path in ('random/rngWasm.ts','wasm/entries/rng.zig','random/random.ts',
                 'infoHandler/InfoProviders/Perk/index.ts','infoHandler/InfoProviders/Wand.ts'):
        url=RAW+NT+path
        extra[url]=desc(read(url,G/Path(path).name))
    return extra

def overlap():
    # W671's published 10,028 worlds include all 0..9999. The 28 additional
    # worlds exceed 65535, so none of them enter A.
    with open('results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv') as f:
        rows=list(csv.DictReader(f))
    pairs={(int(r['x']),int(r['y'])) for r in rows}
    pairs.update(map(tuple,getwiki()['pairs']))
    pairs.update([(0,0),(53296,16960),(70,48),(17920,0),(-17920,0),(1,2)])
    assert len(pairs)==59
    seen={}
    for line in (G/'primary.log').read_text().splitlines():
        if line.startswith('row '):
            tag,x,y,lo,hi,total=map(int,line.split()[1:])
            assert lo==0
            seen[x,y]=max(seen.get((x,y),0),hi)
    return dict(A_distinct=sum(seen.values()),A_W671=sum(min(seen[k],10000) for k in set(seen)&pairs),
                B_W671=len(set(B)&pairs)*10028,A_B=sum(seen.get(k,0) for k in B))
def getwiki():
    return json.loads(Path('results/rng_seeded_decks_20261024/WIKI_COORDINATES.json').read_text())

def tally(rows):
    # rows: target, world, x, y, d, tag
    result=[]
    for q in range(10):
        sub=[r for r in rows if r[0]==q]
        dc=collections.Counter(r[4] for r in sub)
        tag=collections.Counter(r[5] for r in sub)
        result.append(dict(matches=len(sub),worlds=len(set(r[1] for r in sub)),by_d=[dc[d] for d in range(10)],
                           by_tag=dict(sorted(tag.items()))))
    return result

def main():
    start=time.monotonic()
    info=dict(extra_texts=source_data(),overlap=overlap())
    direct={(q,w) for q,k,w,d,v,f in get('ports')['direct']}
    cross=[];diff=[];slots=[]
    both=list(masks())
    def replay(name,q,w,x,y,s,d):
        assert ref.seed_state(w,x,y)==s
        if port_seed(w,x,y)!=s:diff.append([name,q,w,x,y])
        if (q,w) in direct:cross.append([name,q,w])
        for _ in range(d):s=ref.step(s)
        assert s==TARGETS[q]
    for name in ['fixed','rooms','frames','perk']:
        groups=['broad','extension'] if name=='fixed' else [name]
        rows=[]
        for group in groups:
            for tag,q,w,x,y,s,d in get(group)['hits']:
                replay(name,q,w,x,y,s,d)
                rows.append([q,w,x,y,d,tag])
                if name=='fixed' and tag>=9:
                    for m,mask in enumerate(both):
                        if (x,y) in locations(w,mask).values():slots.append([q,w,x,y,m])
        assert len(rows)==len(set(map(tuple,rows)))
        info[name]=tally(rows)
    assert get('extension')['inputs']+get('broad')['inputs']==18*2**32
    assert set(r[0] for r in get('extension')['hits'])==set(range(18))
    low=get('coupled_pilot')['rows']+get('coupled')['rows']
    assert low[0][0]==0 and low[-1][1]==2**30 and all(a[1]==b[0] for a,b in zip(low,low[1:]))
    hi=get('part_0_96')['rows']+get('part_96_128')['rows']
    assert hi[0][1]==2**30 and hi[-4][2]==P
    assert all(r[0]==3 for r in hi[:-3]) and all(a[2]==b[1] for a,b in zip(hi[:-4],hi[1:-3]))
    assert sorted(r[1]^0xe4bc7e0 for r in hi[-3:])==[P,2*P,2*P+1]
    assert all(k==1 and lo==up for k,lo,up,*_ in hi[-3:])
    parts=['coupled_pilot','coupled','part_0_96','part_96_128']
    old=[];new=[];calls=[];mask_hits=[]
    for name in parts:
        for q,w,x,y,a,b,s,d in get(name)['hits']:
            replay(name,q,w,x,y,s,d)
            for m,(idx,target) in enumerate(((a,old),(b,new))):
                if idx>=0:
                    assert locations(w,both[m])[idx]==(x,y)
                    target.append([q,w,x,y,d,idx])
            calls.append([q,w,x,y,d,0])
            mask_hits.append([q,w,x,y,a,b,d])
    unique={(q,w,m) for q,w,x,y,a,b,d in mask_hits for m in (a,b) if m>=0}
    totals=[sum(get(n)['totals'][i] for n in parts) for i in range(3)]
    totals.append(sum(get(n)['totals'][3] for n in parts[:2])+sum(get(n)['absent'] for n in parts[2:]))
    assert totals[2]+totals[3]==18*2**32
    info['coupled']=dict(totals=totals,old=tally(old),new=tally(new),calls=tally(calls),
             distinct_slot_counts=[sum(i==q for i,w,m in unique) for q in range(10)],
             distinct_inputs=tally(sorted(set(map(tuple,calls)))),fixed_any_slot=slots)
    info.update(direct_cross=cross,telescope_diff=diff)
    # First exact witnesses by increasing world, for reproducible examples.
    info['examples']={name:sorted((r for r in rows if r[0]==0 and r[4]==0),key=lambda r:r[1])[:2]
                      for name,rows in [('october',old),('current',new)]}
    info['logs']={p.name:desc(p.read_bytes()) for p in sorted(G.glob('*.log'))}
    info['inputs']={p:desc(Path(p).read_bytes()) for p in [
        'data/derived/trigrams.csv','scripts/noita_native_rng.py','results/native_rng_source_20261016/CONTROL.json',
        'results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv','results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json',
        'results/rng_seeded_decks_20261024/WIKI_COORDINATES.json']}
    info['seconds']=time.monotonic()-start
    (R/'audit.json').write_text(json.dumps(info,indent=1)+'\n')
    print(info['overlap'],totals,'cross',cross,'diff',diff,'examples',info['examples'])
    for k in ('old','new','calls','distinct_inputs'):
        print(k,[(x['matches'],x['by_d'][0],x['worlds']) for x in info['coupled'][k]])
    print('world/slot pairs',info['coupled']['distinct_slot_counts'])
if __name__=='__main__':main()
