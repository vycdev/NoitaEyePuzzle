"""Exact fixed-arrow census and boundary robustness for candidate puzzle copies."""
from fx1271_common import *
import statistics, argparse
if (G/'FAST_VERIFIED').exists():
    from fx1271_fastcheck import FastNative as Native
NS=pure(); DSU=NS['DSU']

def partition(ws,base,edits):
    d=DSU(sum(L));holes=set(map(tuple,edits))
    for a,b in base:d.union(OFF[a[0]]+a[1],OFF[b[0]]+b[1])
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:d.union(OFF[a[0]]+a[1],OFF[b[0]]+b[1])
    return d

def windows(c,trim=0,drop=None):
    return [dict(w,s=w['s']+trim,t=w['t']+trim,n=w['n']-2*trim) for index,w in enumerate(c['original_windows']) if index!=drop and w['n']>2*trim]

def statistic(maps,d):
    rr=[(r,geometry_rule(r,d)['product_length']) for r in maps]
    active=[r for r,n in rr if n];num=sum(sum(x==y for x,y in r['arrows']) for r in active)
    assert active
    return dict(fixed_per_nonzero_run=num/len(active),nonzero_fixed_arrows=num,nonzero_runs=len(active),runs=len(rr))

def ranges(rows):
    return {k:dict(min=min(r[k] for r in rows),median=statistics.median(r[k] for r in rows),max=max(r[k] for r in rows)) for k in rows[0]}

def carriers(maps,d,c,edits,ct):
    # Distances are in physical body coordinates, to last INCLUDED window cell,
    # first cell after a common opening, and the nearest physical edit cell.
    out=[]
    for r in maps:
        g=geometry_rule(r,d);fixed=sorted(x for x,y in r['arrows'] if x==y)
        if not fixed or not g['product_length']:continue
        ends=collections.defaultdict(list)
        for w in c['original_windows']:
            ends[w['i']].extend([w['s'],w['s']+w['n']-1]);ends[w['j']].extend([w['t'],w['t']+w['n']-1])
        i,p,j,q=[r[k] for k in ('i','s','j','t')];op=0
        if i!=j:
            bg=partition([],c['background'],[])
            while op<min(L[i],L[j]) and bg.find(OFF[i]+op)==bg.find(OFF[j]+op):op+=1
        def distance(cells):
            ds=lambda targets:min([abs(t-u) for b,t in cells for bb,u in targets if b==bb],default=None)
            return dict(window_end=ds([(b,t) for b,v in ends.items() for t in v]),opening_end=ds([(i,op),(j,op)]) if i!=j else None,edit_cell=ds(list(map(tuple,edits))))
        direct=[]
        for k in range(r['n']):
            if ct[i][p+k]==ct[j][q+k] and ct[i][p+k] in fixed:
                cells=[(i,p+k),(j,q+k)];direct.append(dict(arrow=ct[i][p+k],offset=k,cells=cells,distances=distance(cells)))
        out.append(dict(geometry={k:r[k] for k in ('i','s','j','t','n')},body_pair=[i,j],move_product_length=g['product_length'],fixed_arrows=fixed,common_opening_length=op,entrance_distances=distance([(i,p),(j,q)]),span_distances=distance([(i,p+k) for k in range(r['n'])]+[(j,q+k) for k in range(r['n'])]),direct_fixed_positions=direct,chart_implied_without_direct_position=sorted(set(fixed)-{v['arrow'] for v in direct})))
    return out

def init_inputs():
    p=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-editcells_1267/results/editcells_1267/generated/RESULT.json');b=p.read_bytes();x=json.loads(b)
    assert x['enumeration']=='COMPLETE' and x['minimum']==3 and len(x['optimal_sets'])==6216
    sets=x['optimal_sets'];assert len(set(tuple(map(tuple,v)) for v in sets))==6216
    assert {tuple(sorted(map(tuple,v))) for v in contract()['U']['optimal_edit_sets']} <= {tuple(sorted(map(tuple,v))) for v in sets}
    write(G/'U_OPTIMA.json',sets)
    dump('U_INPUT',dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),enumeration='COMPLETE',minimum=3,optima=len(sets),read_only_other_clone=True))

def selected():
    clock('stage1_selected_before');ct=eye();results=[]
    for tag,c in contract().items():
        for trim in range(3):
            ws=windows(c,trim);maps=Native(ws,c['background']).run(ct,c['best_edit_cells']);d=partition(ws,c['background'],c['best_edit_cells'])
            results.append(dict(tag=tag,trim=trim,statistic=statistic(maps,d),carriers=carriers(maps,d,c,c['best_edit_cells'],ct)))
        loo=[]
        for index,w in enumerate(c['original_windows']):
            ws=windows(c,drop=index);maps=Native(ws,c['background']).run(ct,c['best_edit_cells']);d=partition(ws,c['background'],c['best_edit_cells'])
            loo.append(dict(window_index=index,window=w,**statistic(maps,d)))
        dump('SELECTED_LOO_'+tag,dict(scope='selected repair, each original window removed and complete closure rebuilt',rows=loo,ranges=ranges([{k:r[k] for k in ('fixed_per_nonzero_run','nonzero_fixed_arrows','nonzero_runs','runs')} for r in loo])))
    dump('SELECTED',dict(rows=results));clock('stage1_selected_complete')

def batch(tag,variant,start,count):
    c=contract()[tag];ct=eye();sets=c['optimal_edit_sets'] if tag=='S3' else read(G/'U_OPTIMA.json')
    trim=int(variant[-1]) if variant.startswith('trim') else 0
    drop=int(variant[3:]) if variant.startswith('loo') else None
    ws=windows(c,trim,drop);native=Native(ws,c['background']);out=[]
    for index in range(start,min(start+count,len(sets))):
        edits=sets[index];maps=native.run(ct,edits);d=partition(ws,c['background'],edits)
        out.append(dict(index=index,**statistic(maps,d)))
    write(G/f'{tag}_{variant}_{start}.json',out)

def aggregate():
    out=[]
    for tag in ('S3','U'):
        for variant in ('raw','trim1','trim2'):
            rr=[]
            for p in sorted(G.glob(f'{tag}_{variant}_*.json')):rr.extend(read(p))
            rr.sort(key=lambda r:r['index']);assert len(rr)==(940 if tag=='S3' else 6216) and [r['index'] for r in rr]==list(range(len(rr)))
            x=ranges([{k:v for k,v in r.items() if k!='index'} for r in rr]);out.append(dict(tag=tag,variant=variant,branches=len(rr),ranges=x,min_branches=[r['index'] for r in rr if r['fixed_per_nonzero_run']==x['fixed_per_nonzero_run']['min']],max_branches=[r['index'] for r in rr if r['fixed_per_nonzero_run']==x['fixed_per_nonzero_run']['max']]))
    dump('BRANCHES',dict(rows=out));clock('stage1_branches_complete',ranges=[dict(tag=v['tag'],variant=v['variant'],**v['ranges']['fixed_per_nonzero_run']) for v in out])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['init','selected','batch','aggregate']);ap.add_argument('--tag');ap.add_argument('--variant');ap.add_argument('--start',type=int);ap.add_argument('--count',type=int,default=200);a=ap.parse_args()
    if a.mode=='init':init_inputs()
    elif a.mode=='selected':selected()
    elif a.mode=='aggregate':aggregate()
    else:batch(a.tag,a.variant,a.start,a.count)
