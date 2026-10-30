#!/usr/bin/env python3
import collections,itertools,json,pathlib,sys,time,os
from diagnostic596 import triangles,fixed_segments,masks,replay
P=pathlib.Path(os.environ.get('STEP596_WORK',pathlib.Path(__file__).resolve().parent/'generated'))

def read(path):
    with path.open() as f:
        for line in f:
            if line.strip():yield json.loads(line)

def calc(p,k0,r):
    assert (p['id'],p['trial'])==(r['id'],r['trial'])
    T=[replay(p['key'],x)[1] for x in p['pt']]
    # Cross-check the independent JS bank masks at every original passage coordinate.
    if p['key']['kind'] in ('QT','RAIL'):
        for H,M in ((p['H'],r['masks']),(k0['H'],r['k0masks'])):
            for h,m in zip(H,M):
                a,b=h['i'],h['j'];v=masks(p['pt'][a],p['pt'][b],T[a],T[b],p['key']['d'],h['offset'],p['key']['guard']);window=set(range(h['start'],h['end']))
                for x,y in [('F','F'),('G','G'),('Sel','selected')]:assert set(m[x])==v[y]&window,(p['id'],p['trial'],x,h)
    orig=triangles(p['S'],p['H']); K=triangles(k0['S'],k0['H']);cs={};ref={}
    for mode in ('F','G','union'):
        def edge_masks(mm):return {i:set(v['F']) if mode=='F' else set(v['G']) if mode=='G' else set(v['F'])|set(v['G']) for i,v in enumerate(mm)}
        f,fp=fixed_segments(p['S'],p['H'],edge_masks(r['masks']));red=triangles(p['S'],r['diag'][mode]);rf,rp=fixed_segments(k0['S'],k0['H'],edge_masks(r['k0masks']));rr=triangles(k0['S'],r['ref'][mode])
        cs[mode]={'fixed':brief(f),'redetected':brief(red),'fixed_segments':len(fp),'redetected_passages':len(r['diag'][mode])}
        ref[mode]={'fixed':brief(rf),'redetected':brief(rr),'fixed_segments':len(rp),'redetected_passages':len(r['ref'][mode])}
    # Index all cell triangles, preserving multiple overlapping passage identities.
    idx=collections.defaultdict(list)
    for t in orig['details']:
        if t['conflicts']==0:idx[tuple(t['bodies']+t['offsets'])].append(t)
    counts=collections.Counter(); examples=[]
    for t in K['details']:
        if t['conflicts']:continue
        a,b,c=t['bodies']; dx,dy,dz=t['offsets']; candidates=idx[tuple(t['bodies']+t['offsets'])];Hs=[k0['H'][i] for i in t['ids']];Ms=[r['k0masks'][i] for i in t['ids']]
        passage_matches=[]
        for h in Hs:passage_matches.append([ch for ch in p['H'] if ch['i']==h['i'] and ch['j']==h['j'] and ch['offset']==h['offset'] and max(ch['start'],h['start'])<min(ch['end'],h['end'])])
        coords=collections.defaultdict(list)
        for x in range(t['lo'],t['hi']):coords[k0['S'][a][x]].append(x)
        for label,positions in coords.items():
            counts['potential']+=1
            covered=[x for x in positions if any(v['lo']<=x<v['hi'] for v in candidates)]
            if covered:
                counts['retained']+=1
                if any(sum(v['lo']<=x<v['hi'] for v in candidates)>1 for x in covered):counts['multiple_matches']+=1
                continue
            counts['lost']+=1
            if any(not x for x in passage_matches):counts['missing_passage']+=1
            F=G=U=False
            for x in positions:
                for m,pos in zip(Ms,(x,x+dx,x)):
                    F|=pos in m['F'];G|=pos in m['G'];U|=(pos in m['Un'] and pos not in m['F'])
            if F: counts['F_witness_any']+=1
            if G: counts['G_witness_any']+=1
            if U:kind='unclassified'
            elif F and G:kind='both'
            elif F:kind='F_only'
            elif G:kind='G_only'
            elif U:kind='unclassified'
            else:kind='neither'
            counts[kind]+=1
            if len(examples)<4:examples.append(dict(triangle=t['ids'],label=label,coordinates=positions,signature=kind,missing_passage=any(not x for x in passage_matches)))
    assert counts['potential']==counts['retained']+counts['lost']
    assert counts['lost']==sum(counts[x] for x in ('both','F_only','G_only','unclassified','neither'))
    return dict(stage=p['stage'],id=p['id'],trial=p['trial'],language=p['language'],baseline=brief(orig),k0_baseline=brief(K),censored=cs,matched_k0=ref,mechanism=r['stats'],units=dict(counts),examples=examples,baseline_ok=True)

def brief(t):
    return dict(support=t['support'],conflicts=t['conflicts'],triangles=t['triangles'],opportunities=sum(x['length'] for x in t['details']),distinct_sum=sum(x['distinct'] for x in t['details']),max_overlap=max((x['length'] for x in t['details']),default=0))

def summary(rows):
    groups=collections.defaultdict(list)
    for r in rows:groups[(r['id'],r['language'])].append(r)
    out=[]
    for (name,lang),rs in sorted(groups.items()):
        u=collections.Counter();
        for r in rs:u.update(r['units'])
        def agg(f):
            vs=[f(r) for r in rs];return {'support_sum':sum(x['support'] for x in vs),'floor_hits':sum(x['support']>=25 and x['conflicts']==0 for x in vs),'conflicts':sum(x['conflicts'] for x in vs),'triangles':sum(x['triangles'] for x in vs),'overlap_opportunities':sum(x['opportunities'] for x in vs),'distinct_sum':sum(x['distinct_sum'] for x in vs),'max_overlap':max((x['max_overlap'] for x in vs),default=0)}
        o={'cell':name,'language':lang,'n':len(rs),'baseline':agg(lambda r:r['baseline']),'k0_baseline':agg(lambda r:r['k0_baseline']),'units':dict(u),'mechanism':dict(sumcounter(r['mechanism'] for r in rs))}
        for mode in ('F','G','union'):
            for view in ('fixed','redetected'):
                o[mode+'_'+view]=agg(lambda r:r['censored'][mode][view]);o['matched_k0_'+mode+'_'+view]=agg(lambda r:r['matched_k0'][mode][view])
        out.append(o)
    return out

def sumcounter(items):
    x=collections.Counter()
    for i in items:x.update(i)
    return x
if __name__=='__main__':
    mode=sys.argv[1];t=time.monotonic();rows=[]
    for q,r in zip(read(P/(mode+'_input.jsonl')),read(P/(mode+'_censored.jsonl'))):rows.append(calc(q['p'],q['k0'],r))
    with (P/(mode+'_analysis.jsonl')).open('x') as f:
        for r in rows:f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
    (P/(mode+'_summary.json')).write_text(json.dumps(summary(rows),indent=2,sort_keys=True)+'\n')
    print(json.dumps({'rows':len(rows),'seconds':time.monotonic()-t,'baseline_ok':all(r['baseline_ok'] for r in rows)}))
