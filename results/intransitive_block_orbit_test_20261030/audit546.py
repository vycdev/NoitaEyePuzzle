"""Post-pilot independent physical-deck graph/classification audit; no new seeds."""
from common546 import *
import collections, statistics
from study546 import rows, aggregate, pilotgate, render, evaluate
def connected(edges,n=83):
    adj=[set() for _ in range(n)]
    for x,y in edges:adj[x].add(y);adj[y].add(x)
    left=set(range(n));sizes=[]
    while left:
        component={min(left)};stack=list(component)
        while stack:
            x=stack.pop()
            for y in adj[x]-component:component.add(y);stack.append(y)
        sizes.append(len(component));left-=component
    return sorted(sizes,reverse=True)
def graph(H,blocks):
    support=collections.defaultdict(set)
    for i,h in enumerate(H):
        for x,y in h['arrows']:support[tuple(sorted((x,y)))].add(i)
    multi=[e for e,ss in support.items() if len(ss)>=2]
    ca=connected(support);cb=connected(multi)
    return dict(a=ca[0],b=cb[0],components_a=ca,components_b=cb,passages=len(H),unique_edges=len(support),multi_edges=len(multi),c=sum(blocks[x]!=blocks[y] for x,y in support),c_multi=sum(blocks[x]!=blocks[y] for x,y in multi),support_histogram={str(k):v for k,v in collections.Counter(map(len,support.values())).items()})
def decks(k,pt):
    if k['id']=='K0':deck=k['deck'][:]
    else:
        deck=[]
        for j,g in enumerate(k['voices']):deck.extend(k['D'][g['offset']+p] for p in g['mul'][k['initial'][j]])
    out=[]
    for a in pt:out.append(deck);deck=[deck[p] for p in k['actions'][a]]
    return out
def cov(left,right):
    p=[None]*83
    for x,y in zip(left,right):p[x]=y
    return p
def audit(q,score):
    k,pt,S,H=q['key'],q['pt'],q['S'],q['H'];states=[decks(k,p) for p in pt];blocks=[0]*83
    if k['id']!='K0':
        for j,g in enumerate(k['voices']):
            for x in range(g['n']):blocks[k['D'][g['offset']+x]]=j
    z=graph(H,blocks)
    for key,v in z.items():assert v==score[key],(q['id'],q['trial'],key)
    guaranteed=accidental=cross=local_count=common=partial=0;G=[];A=[];category=collections.Counter();every_occurrence=collections.Counter()
    for index,h in enumerate(H):
        p0=cov(states[h['i']][h['start']],states[h['j']][h['other_start']]);witness=set();local=set();whole=True;occ=collections.defaultdict(list)
        for r in range(h['length']):
            i=h['start']+r;j=h['other_start']+r;x=S[h['i']][i];y=S[h['j']][j]
            eq=pt[h['i']][i]==pt[h['j']][j];occ[x,y].append(eq)
            if not eq:whole=False;continue
            p=cov(states[h['i']][i],states[h['j']][j]);assert p[x]==y
            local.add((x,y))
            if p==p0:witness.add((x,y))
        gs=[];aa=[];details=[]
        for x,y in h['arrows']:
            ok=p0[x]==y and (x,y) in witness;cb=blocks[x]!=blocks[y];loc=(x,y) in local
            assert not(ok and cb)
            details.append(dict(x=x,y=y,guaranteed=ok,cross_block=cb,equal_input_witness=loc))
            guaranteed+=ok;accidental+=not ok;cross+=cb;local_count+=loc
            (gs if ok else aa).append([x,y])
            category['guaranteed' if ok else 'cross_block_accidental' if cb else 'within_block_accidental_local_equal' if loc else 'within_block_accidental_no_equal']+=1
            if not ok:every_occurrence['all_unequal' if not any(occ[x,y]) else 'mixed_equal_unequal' if not all(occ[x,y]) else 'all_equal_different_covariance']+=1
        assert details==q['details'][index]['edges'] and whole==q['details'][index]['whole_common_plaintext']
        common+=whole;partial+=bool(gs and aa);G.append(dict(arrows=gs));A.append(dict(arrows=aa))
    for field,value in dict(guaranteed_edges=guaranteed,accidental_edges=accidental,cross_block_arrow_occurrences=cross,equal_input_witness_edges=local_count,whole_common_passages=common,partial_passages=partial).items():assert value==score[field],field
    for field,hh in (('guaranteed_graph',G),('accidental_graph',A)):
        gg=graph(hh,blocks)
        assert all(score[field][f]==v for f,v in gg.items()),field
    blockmax=83 if k['id']=='K0' else max(g['n'] for g in k['voices'])
    assert score['guaranteed_graph']['a']<=blockmax and score['guaranteed_graph']['c']==0
    return dict(id=q['id'],trial=q['trial'],language=q['language'],category=dict(category),accidental_occurrence_categories=dict(every_occurrence),guaranteed_a=score['guaranteed_graph']['a'],accidental_a=score['accidental_graph']['a'],a=z['a'],b=z['b'],c=z['c'],c_multi=z['c_multi'],guaranteed_components=len(score['guaranteed_graph']['components_a']),all_components=len(z['components_a']),largest_block=blockmax)
def main():
    clock('closeout_before_independent_audit')
    checkfreeze();g=G/'pilot';qs=rows(g/'packets.jsonl');rs=rows(g/'packets.jsonl.scores.jsonl');audits=[audit(q,r) for q,r in zip(qs,rs)]
    by={}
    for name in ARMS+['K0']:
        a=[r for r in audits if r['id']==name];cats=collections.Counter();occ=collections.Counter()
        for r in a:cats.update(r['category']);occ.update(r['accidental_occurrence_categories'])
        by[name]=dict(categories=dict(cats),accidental_occurrence_categories=dict(occ),guaranteed_a_values=[r['guaranteed_a'] for r in a],accidental_a_values=[r['accidental_a'] for r in a],cross_block_unique_values=[r['c'] for r in a],cross_block_multi_values=[r['c_multi'] for r in a],accident_merges_values=[r['guaranteed_components']-r['all_components'] for r in a],at_or_above_published_81=sum(r['a']>=81 for r in a),language={lang:dict(a_median=statistics.median(r['a'] for r in a if r['language']==lang),b_median=statistics.median(r['b'] for r in a if r['language']==lang)) for lang in ('en','fi')})
    save('ACCIDENTAL_ANATOMY.json',dict(status='PASS',arms=by,groups=audits,scope='Post-pilot descriptive audit. Full physical-deck states reconstruct covariance independently of the native group-coordinate calculation. Published81 is exposed task context, not a new Eye reading.'))
    # Deterministic same-seed packet replay from public sources, new empty storage.
    replay=G/'pilot_replay'
    if not replay.exists():
        replay.mkdir(exist_ok=False);save('jobs.json',read(g/'jobs.json'),base=replay)
        node('worker546.cjs',replay/'jobs.json',replay/'packets.jsonl',START.timestamp()+CAP-1200,timeout=max(1,int(clock('closeout_before_seed_replay')-1200)))
    checks=[]
    for name in ('jobs.json','packets.jsonl','packets.jsonl.scores.jsonl'):
        assert (replay/name).read_bytes()==(g/name).read_bytes(),name;checks.append(dict(name=name,sha256=hashlib.sha256((replay/name).read_bytes()).hexdigest(),bytes=(replay/name).stat().st_size))
    original_io=read(g/'packets.jsonl.IO.json');replay_io=read(replay/'packets.jsonl.IO.json')
    assert [s.replace(str(g),'PACKET_DIR') for s in original_io]==[s.replace(str(replay),'PACKET_DIR') for s in replay_io]
    rep=rows(replay/'packets.jsonl.scores.jsonl');assert aggregate(rep,8)==aggregate(rs,8) and pilotgate(rep)==read(D/'PILOT_GATE.json')
    rendered=render(aggregate(rep,8),evaluate(aggregate(rep,8)));assert rendered==(D/'PILOT_SUMMARY.md').read_text()
    # Exact frozen pilot sign test independently enumerate using integer ranks.
    gate=read(D/'PILOT_GATE.json');rank_checks={}
    for field,z in gate['endpoints'].items():
        dif=z['exact_rank']['differences']
        # General doubled midrank: 2*(number strictly lower)+number tied+1.
        weights=[2*sum(abs(y)<abs(x) for y in dif)+sum(abs(y)==abs(x) for y in dif)+1 for x in dif]
        obs=sum(w if x>0 else -w for w,x in zip(weights,dif));count=0
        for mask in range(1<<len(dif)):
            count+=sum(w if mask>>i&1 else -w for i,w in enumerate(weights))>=obs
        assert count==z['exact_rank']['numerator'];rank_checks[field]=dict(numerator=count,denominator=1<<len(dif))
    save('REPLAY.json',dict(status='PASS',same_seed_files_byte_equal=checks,IO_equal_after_normalizing_only_jobs_directory=True,physical_classifier_groups=len(audits),all_detected_arrows=sum(r['guaranteed_edges']+r['accidental_edges'] for r in rs),independent_graph_bfs=True,independent_exact_rank=rank_checks,summary_and_actual_exporter_exact=True,no_new_seeds=True,Eye_reads=0))
    clock('closeout_independent_replay_checkpoint')
if __name__=='__main__':main()
