"""Post-decode logging-only replays, including the complete frequency pilot path."""
from fb1385_stages import *

def run():
    began=clock('STAGE3_BEGIN')
    ans=truth('EN_a')['key'];tp=G/'inputs/tracker.txt'
    tp.write_text(' '.join(map(str,ans['q']))+'\n'+'\n'.join(' '.join(map(str,r)) for r in ans['T'])+'\n')
    target=read(G/'outputs/PILOT_A.json')['nodes']
    checkpoint('DIAGNOSTIC_FREEZE',source=pin(Path(__file__)),binary=pin(G/'refill'),frequency_nodes=target,frozen_nodes=1345,cap_frequency=360,cap_frozen=180,rule='Tracker on first, then off to identical observed node count; truth affects logging only. Original binary, score, comparator and frontier cap retained. This diagnostic does not select or tune any decode output.')
    results=[]
    for order,args,nn,cap in [('frozen',[],1345,180),('frequency',['--freq-order'],target,360)]:
        xs=[]
        for track in (True,False):
            tag=f'TRACK_{order}_{int(track)}';ip=inputcopy(tag,NG/'inputs/DECODE_MAIN_EN_a.txt',cap)
            extra=['--truth-log',tp] if track else []
            if not track:nn=read(xs[0]['op'])['nodes']
            xs+=calls([dict(tag=tag,input=ip,cap=cap,args=args+['--diag','--nodes',str(nn),'--domains',NG/'outputs/MAIN_EN_a.domains']+extra)])
        oo=[read(x['op']) for x in xs]
        assert oo[0]['nodes']==oo[1]['nodes'] and oo[0]['expansion_hash']==oo[1]['expansion_hash'],'TRACKER_CHANGED_SEARCH'
        if order=='frequency' and oo[0]['nodes']==target:assert oo[0]['expansion_hash']==read(G/'outputs/PILOT_A.json')['expansion_hash'],'REPLAY_CHANGED_PILOT'
        row=dict(order=order,nodes=oo[0]['nodes'],target_nodes=target if order=='frequency' else 1345,hash_on_off=oo[0]['expansion_hash'],identical=True,**lineage(xs[0]['c']['tag']))
        events=[];last=None;prunes=[];at_divergence=None;truepops=[];counts=collections.Counter();priority_counts=collections.Counter();certs=oo[0]['distinct_texts']
        with Path(str(xs[0]['op'])+'.truth').open() as f:
            for line in f:
                vals=line.split()
                if vals[0]=='PRUNE':
                    prunes.append(dict(serial=int(vals[1]),depth=int(vals[2]),priority=float(vals[3])));continue
                serial,depth,is_true,rank,td,priority,frontier=vals[1:]
                last=dict(serial=int(serial),depth=int(depth),truth_rank=int(rank),truth_depth=int(td),truth_priority=float(priority),frontier=int(frontier))
                if int(is_true):truepops.append(last)
                counts[int(rank)]+=1;priority_counts[float(priority)]+=1
                if row['best_first_wrong'] and int(serial)==row['best_first_wrong']['serial']:at_divergence=last
                if int(rank)==-1 and not events:events.append(last)
        graph={}
        with Path(str(xs[0]['op'])+'.graph').open() as f:
            for line in f:
                serial,parent,depth,v,mask,priority,decided=line.split();graph[int(serial)]=dict(parent=int(parent),depth=int(depth),variable=int(v),letter=int(v)//58 if int(v)>=0 else None,priority=float(priority),decided=int(decided))
        for pr in prunes:pr['branch']=graph[pr['serial']]
        unknown=sum(v is None for r in parse_input(xs[0]['c']['input'])['crib'] for v in r)
        complete=next((dict(**p,branch=graph[p['serial']],S_rank=1) for p in truepops if graph[p['serial']]['decided']==unknown),None)
        # Equal-priority S ranks are reported as ties, separately from depth/serial rank.
        tied_rank=1 if at_divergence and at_divergence['truth_priority']==-3.5 and row['best_priority']==-3.5 else None
        row.update(certified_texts=certs,truth_frontier_prunes=prunes,first_truth_absent=events[0] if events else None,last_truth_frontier=last,rank_at_best_path_divergence=at_divergence,S_only_rank_at_divergence=tied_rank,truth_rank_histogram=dict(counts),truth_priority_histogram=dict(priority_counts),truth_rank_definition='Full frozen frontier rank; priority includes S mean and progress bonus. Zero-decided states tie at -3.5; first wrong branch on a selected path is not eviction of the true branch.')
        row['truth_complete_pop']=complete
        row['truth_exit_reason']='Completed text, removed for certification' if complete else ('Frontier pruning' if prunes else 'Truth remains in frontier within this replay')
        results.append(row)
    checkpoint('STAGE3',status='COMPLETE',orders=results,seconds=clock('STAGE3_END')-began)
    assert clock('STAGE3_CAP')-began<1200

if __name__=='__main__':run()
