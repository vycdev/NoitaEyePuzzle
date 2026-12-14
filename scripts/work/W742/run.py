"""One decision traversal of W742. Compare the alternate screen on all offsets."""
from collections import defaultdict
import itertools
from common import *
from assign import Limit,solve


def join(st,src,offsets,packets,glyphs,lim):
    left,right=offsets
    # Equal emitted prefix => equal letters, by deterministic inversion.
    shared=next((i for i,(l,r) in enumerate(zip(*glyphs)) if l!=r),20)
    shared=min(shared,20)
    groups=defaultdict(list)
    for j in right:groups[src[j:j+shared]].append(j)
    def candidates():
        for i in left:
            for j in groups.get(src[i:i+shared],()):yield i,j
    totals=[]
    pairlist=candidates()
    for a,b in [(24,20),(40,40),(64,64)]:
        joint=packets[0].head(a).pair(packets[1].head(b))
        counts=[0]*5
        keep=[]
        # Batch by pairs, using the same two independent native checks.
        stream=iter(pairlist)
        while True:
            batch=list(itertools.islice(stream,4096))
            if not batch:break
            if len(batch)+lim.joins>lim.maxjoins:raise TimeoutError("joins")
            lim.joins+=len(batch)
            raw=b''.join(src[i:i+a]+src[j:j+b] for i,j in batch)
            starts=array.array('i',range(0,len(raw),a+b))
            results=[screen(joint,raw,starts,u,remaining=lim.deadline-time.process_time())[:2]
                     for u in (False,True)]
            assert results[0]==results[1]
            for (i,j),code in zip(batch,results[0][0]):
                if code==3:
                    s=src[i:i+a]+src[j:j+b]
                    code,book=solve(joint,s,lim)
                    assert code in (3,4)
                    if book is not None:
                        forward(st,book,s[:a],glyphs[0][:a])
                        forward(st,book,s[a:],glyphs[1][:b])
                        keep.append((i,j))
                counts[code]+=1
        totals.append(dict(tested=sum(counts),outcomes=counts,equal=sum(i==j for i,j in keep)))
        pairlist=keep
    return shared,totals


def main():
    start=time.monotonic(); cpu=time.process_time()
    wires,meta=inputs()
    report=dict(inputs=meta,source={W.LANGS[i]:source(i)[2] for i in range(2)},cells=[])
    secs=[0.,0.]
    for st in settings():
        data,starts,_=source(st.lang)
        row=dict(cell=label(st),local=[])
        glyphs=[w[st.start:st.start+64] for w in wires]
        offsets=[];ps=[]
        lim=Limit(cpu+1500)
        try:
            for glyph,t in zip(glyphs,(24,20)):
                p=packet(st,glyph)
                alt=packet(st,glyph,True)
                assert p==alt
                ps.append(p)
                pairs=[]
                for replay,pack in enumerate([p,alt]):
                    at=time.process_time()
                    pairs.append(screen(pack.head(t),data,starts,replay,remaining=lim.deadline-at)[:2])
                    secs[replay]+=time.process_time()-at
                assert pairs[0]==pairs[1],label(st)
                code,bad=pairs[0]
                offsets.append([starts[i] for i,c in enumerate(code) if c==3])
                row['local'].append(dict(stages=[code.count(i) for i in range(4)],
                                        first_collision=[bad.count(i) for i in range(1,t+1)],
                                        receipt=digest(code+bad)))
            row['shared'],row['tiers']=join(st,data,offsets,ps,glyphs,lim)
        except TimeoutError as e:
            row['unknown']=str(e) or 'CPU'
        row.update(nodes=lim.nodes,joins=lim.joins)
        report['cells'].append(row)
        if len(report['cells'])%16==0 or row['nodes']>0:
            print(len(report['cells']),round(time.process_time()-cpu,3),row['local'][0]['stages'] if row['local'] else '-',row['joins'],flush=True)
    report.update(cpu=time.process_time()-cpu,elapsed=time.monotonic()-start,local_cpu=secs)
    save('primary.json',report)
    for lang in W.LANGS:
        for sel in ('key','draw'):
            rows=[r for r in report['cells'] if lang in r['cell'] and sel in r['cell']]
            print(lang,sel,len(rows),'unknown',sum('unknown' in r for r in rows))
            for j in range(2):
                print('local',j,[sum(v) for v in zip(*(r['local'][j]['stages'] for r in rows if 'unknown' not in r))])
            print('pairs',sum(r['joins'] for r in rows),'nodes',sum(r['nodes'] for r in rows))


if __name__=='__main__':main()
