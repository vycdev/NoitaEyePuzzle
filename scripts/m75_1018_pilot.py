"""Frozen six-proposal synthetic power comparison, with independent answer seals."""
from m75_1018_search import *
from m75_1018_plants import make
from m75_1018_nulls import discover,null904
SHAPES={'O151':OPEN,'O133':[22,22,22,3,7,3,18,18,18],'D133':[20,20,20,1,5,1,16,16,16]}
SPARSE=[52,28,33,50,62,61,56,33,32]
def known(text,shape):
    k=[row[:n]for row,n in zip(text,SHAPES[shape])]
    if shape=='D133':
        for b,t in enumerate(SPARSE):k[b]+=[-1]*(t+2-len(k[b]));k[b][t:t+2]=text[b][t:t+2]
    assert sum(a>=0 for row in k for a in row)==(151 if shape=='O151'else 133)
    return k
def ties_for(ct):
    hits=discover(ct);ties=set()
    for h in hits:
        for i in range(6,h.n-6):ties.add((h.i,h.s+i,h.j,h.u+i))
    return sorted(ties),[dict(b=h.i,s=h.s,c=h.j,t=h.u,n=h.n,rich=h.rich,literal=h.literal)for h in hits]
def prepare():
    clock('stage2_prepare_before');assert read(R/'CONTROLS1018.json')['passed']
    f=read(R/'PROPOSAL_FREEZE1018.json');assert sha(R/'PROPOSALS1018.json')==f['proposals_sha256']
    assert not(G/'PILOT_JOBS1018.json').exists();books=read(R/'POWER_BOOKS1018.json')['books'];alljobs=[];answers=[];structure=[];nullcerts=[]
    for prior_group in ['BASE','ANCHOR8','ORDER12','AFFINE6']:
        for i,book in enumerate(books):
            A=book['A'];source=(ROOT/book['path']).read_text();assert hashlib.sha256(source.encode()).hexdigest()==book['normalized_sha256']
            seed=1018100000+100*A+i;ans,ct=make(source,A,seed,prior_group);ans.update(book=book['book'])
            ap=G/'answers'/f'P_{prior_group}_{i}.json';write(ap,ans);answers.append(dict(group=prior_group,plant=i,path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
            assert ans['distinct_labels']==83,('MISSING_PUBLIC_LABEL',prior_group,i,ans['distinct_labels'])
            ties,hits=ties_for(ct);write(G/f'TIES_{prior_group}_{i}.json',dict(ties=ties,hits=hits))
            variants=['COPY','RELAC','SCATTER']if prior_group=='BASE'else[prior_group]
            for proposal in variants:
                shorter='D133'if proposal=='SCATTER'else'O133'
                for shape in [shorter,'O151']:
                    k=known(ans['text'],shape)
                    alljobs.append(dict(proposal=proposal,shape=shape,A=A,plant=i,tag='truth',ct=ct,known=k,ties=ties if proposal in ['COPY','SCATTER']else[],group=prior_group,answer=str(ap.relative_to(ROOT))))
                k=known(ans['text'],shorter);t=10 if shorter!='D133'else 8
                a=(k[0][t]+1+i)%A
                for b in[0,1,2]:k[b][t]=a
                alljobs.append(dict(proposal=proposal,shape=shorter,A=A,plant=i,tag='wrong',ct=ct,known=k,ties=ties if proposal in ['COPY','SCATTER']else[],group=prior_group))
                if i in [0,2]:
                    seednull=1018200000+1000*IDS[proposal]+i
                    nul,cert=null904(ct,seednull,ans['pairs']);assert nul is not None,cert
                    nties,nhits=ties_for(nul);alljobs.append(dict(proposal=proposal,shape=shorter,A=A,plant=i,tag='null',ct=nul,known=known(ans['text'],shorter),ties=nties if proposal in ['COPY','SCATTER']else[],group=prior_group));nullcerts.append(dict(proposal=proposal,plant=i,**cert))
            structure.append(dict(group=prior_group,plant=i,A=A,book=book['book'],ciphertext_sha256=digest(ct),all36_opening_forks=True,full49_mask=True,observed_copy_coordinates=18,distinct_labels=83,detected_hits=len(hits),derived_ties=len(ties),conditioning_visits=ans['mask_conditioning_visits'],source_seconds=ans['mask_conditioning_seconds']))
            print('prepared',prior_group,i,A,ans['mask_conditioning_visits'],len(hits),len(ties),flush=True)
    order=list(IDS)[1:];alljobs.sort(key=lambda j:(order.index(j['proposal']),0 if j['tag']=='truth'and j['shape']!='O151'else 1 if j['tag']=='truth'else 2 if j['tag']=='wrong'else 3,j['plant']))
    write(G/'PILOT_JOBS1018.json',alljobs);write(R/'PILOT_INPUT_SEAL1018.json',dict(answers=answers,jobs=[dict(proposal=j['proposal'],shape=j['shape'],plant=j['plant'],tag=j['tag'],sha256=digest(j))for j in alljobs],sealed_before_calls=True,blinding='Same-executor procedural separation; native solver only receives ciphertext, literal arrays, fixed rules, action tables; no OS-enforced blindness claimed.'))
    write(R/'STRUCTURE_PILOTS1018.json',structure);write(R/'PILOT_NULL_CERTIFICATES1018.json',nullcerts);clock('stage2_prepare_done',jobs=len(alljobs),packets=16,nulls=len(nullcerts))
def calls():
    clock('stage2_pilot_before');jobs=read(G/'PILOT_JOBS1018.json');rows=[];cache={};stopped=False
    for n,j in enumerate(jobs):
        name=f'P_{j["proposal"]}_{j["shape"]}_{j["tag"]}_{j["plant"]}'
        if elapsed()+300+120>=7200:stopped=True;break
        if j['tag']=='truth':
            key=digest([j['ct'],j['known'],j['A']])
            if key not in cache:
                s,h=run('B_'+name,j['ct'],j['known'],j['A'],cap=300,deadline=7200)
                cache[key]=dict(kind='baseline',job=n,**s);rows.append(cache[key]);write(G/'PILOT_ROWS1018.json',rows)
                print('baseline',name,s['status'],s['hits'],s['nodes'],round(s['wall_seconds'],3),flush=True)
            baseline=cache[key]['name']
        else:baseline=None
        if elapsed()+300+120>=7200:stopped=True;break
        s,h=run(name,j['ct'],j['known'],j['A'],j['proposal'],cap=300,ties=j['ties'],deadline=7200)
        rows.append(dict(kind='proposal',job=n,baseline=baseline,tag=j['tag'],shape=j['shape'],plant=j['plant'],group=j['group'],**s));write(G/'PILOT_ROWS1018.json',rows)
        print('proposal',name,s['status'],s['hits'],s['nodes'],round(s['wall_seconds'],3),flush=True)
    write(R/'PILOT_OUTPUT_SEAL1018.json',dict(rows_sha256=sha(G/'PILOT_ROWS1018.json'),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],sealed_before_answer_read=True,calls=len(rows),jobs_completed=sum(s['kind']=='proposal'for s in rows),total_jobs=len(jobs),time_limit=stopped))
    clock('stage2_pilot_outputs_sealed',calls=len(rows),jobs_done=sum(s['kind']=='proposal'for s in rows),total_jobs=len(jobs))
def witnesses(name):return[json.loads(line)for line in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()if '"q"'in line]
def grade():
    clock('stage2_grade_before');seal=read(R/'PILOT_OUTPUT_SEAL1018.json');assert sha(G/'PILOT_ROWS1018.json')==seal['rows_sha256'];rows=read(G/'PILOT_ROWS1018.json');jobs=read(G/'PILOT_JOBS1018.json');grades=[];anatomy=[]
    for s in rows:
        if s['kind']!='proposal'or s['tag']!='truth':continue
        j=jobs[s['job']];ans=read(ROOT/j['answer']);hs=sorted(witnesses(s['name']),key=lambda h:(h['w'],h['q']));h=hs[0]if hs else None
        b=next(r for r in rows if r['name']==s['baseline']);bh=sorted(witnesses(b['name']),key=lambda h:(h['w'],h['q']));base=bh[0]if bh else None
        correct=sum(x==y for x,y in zip(flatten(h['text']),flatten(ans['text'])))if h else 0
        exact=bool(h and h['text']==ans['text']);bexact=bool(base and base['text']==ans['text'])
        retained=prior(ans['q'],s['proposal'])and all(ans['text'][u][t]==ans['text'][v][z]for u,t,v,z in j['ties'])
        # A capped no-witness baseline proves a lower bound on nodes to truth.
        # Total completed-census nodes are not a first-truth-node measurement.
        # This interpretation is fixed before any pilot answer file is opened.
        first= witnesses(s['name'])[:1]
        first_exact=bool(first and first[0]['text']==ans['text'])
        cut=b['nodes']/s['first_hit_nodes']if first_exact and s.get('first_hit_nodes')and not b['hits']and not b['exhaustive']else None
        census_cut=b['nodes']/s['nodes']if s['nodes']and s['exhaustive']and b['exhaustive']and exact and bexact else None
        row=dict(proposal=s['proposal'],shape=s['shape'],plant=s['plant'],A=s['A'],name=s['name'],exact=exact,correct=correct,keys=s['hits'],exhaustive=s['exhaustive'],baseline_name=b['name'],baseline_exact=bexact,baseline_keys=b['hits'],baseline_exhaustive=b['exhaustive'],nodes=s['nodes'],baseline_nodes=b['nodes'],completed_truth_node_cut=cut,truth_node_cut_is_lower_bound=cut is not None,completed_census_node_ratio=census_cut,truth_retained_by_extra_predicate=retained,wall_seconds=s['wall_seconds'],baseline_wall_seconds=b['wall_seconds'],reencrypted=bool(h),residual=1027-correct if h else None)
        grades.append(row);anatomy.append(dict(**row,true_keyword=ans['w'][:2],last_keyword=s.get('last_keyword'),max_named=s.get('max_named'),dominant_depth=sorted(enumerate(s.get('named_hist',[])),key=lambda x:-x[1])[:6],true_keyword_nodes=s.get('word_nodes',[0]*900)[ans['w'][0]*s['A']+ans['w'][1]],tie_rejects=s.get('tie_rejects',0),prior_rejects=s.get('prior_rejects',0),ac_removed=s.get('ac_removed',0)))
    proposals=[]
    for p in list(IDS)[1:]:
        gr=[g for g in grades if g['proposal']==p];neg=[r for r in rows if r['kind']=='proposal'and r['proposal']==p and r['tag']!='truth'];cells=[]
        for shape in ['D133'if p=='SCATTER'else'O133','O151']:
            gs=[g for g in gr if g['shape']==shape]
            power=len(gs)==4 and(sum(g['exact']for g in gs)>=2 and sum(g['baseline_exact']for g in gs)==0 or any((g['completed_truth_node_cut']or 0)>10 for g in gs))
            cells.append(dict(shape=shape,completed=len(gs),exact=sum(g['exact']for g in gs),baseline_exact=sum(g['baseline_exact']for g in gs),over10x=sum((g['completed_truth_node_cut']or 0)>10 for g in gs),power=power,truth_retained=all(g['truth_retained_by_extra_predicate']for g in gs)))
        negatives_ok=len(neg)==6 and all(r['exhaustive']and not r['hits']for r in neg)
        proposals.append(dict(proposal=p,cells=cells,negative_calls=len(neg),negative_keys=sum(r['hits']for r in neg),negative_caps=sum(not r['exhaustive']for r in neg),negative_empty=sum(r['exhaustive']and not r['hits']for r in neg),passed=negatives_ok and any(c['power']and c['truth_retained']for c in cells),reason='PASS'if negatives_ok and any(c['power']and c['truth_retained']for c in cells)else'NO_POWER_OR_REQUIRED_CONTROLS',shortest_shape=next((c['shape']for c in cells if c['power']and c['truth_retained']),None)))
    write(R/'POWER1018.json',dict(proposals=proposals,grades=grades,passing=[p['proposal']for p in proposals if p['passed']],baseline_calls=sum(s['kind']=='baseline'for s in rows),proposal_calls=sum(s['kind']=='proposal'for s in rows),caps=sum(not s['exhaustive']for s in rows),witnesses=sum(s['hits']for s in rows),time_limit=seal['time_limit']))
    write(R/'ANATOMY1018.json',dict(cells=anatomy,meaning='Capped finite trace counters are not exhaustive subtree sizes. Zero truth-keyword nodes means the traversal did not reach that keyword. No language score is used.'))
    clock('stage2_grade_done',passing=[p['proposal']for p in proposals if p['passed']])
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','calls','grade']);a=ap.parse_args();globals()[a.stage]()
