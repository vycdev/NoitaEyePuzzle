"""Fresh joined-prose pilot with sealed outputs before answer grading."""
from m95_1137_consumer import *
from m95_1137_mask_complete import relevant
import urllib.request, unicodedata
defs(ROOT/'scripts/m94_1131_language.py',{'fetch_book'},globals())
def sources(phase,need):
    res=read(R/'RESERVATIONS1137.json');inv=read(G/'freshness_inventory.json');hashes=set(inv['hashes']);rows=[];rejected=[]
    pool=res['reserved_ids'][:100] if phase=='pilot' else res['reserved_ids'][100:220]
    for bid in pool:
        clock('stage3_source_preflight_before',phase=phase,book=bid);assert bid not in inv['ids']
        try:
            r=fetch_book(bid);hs={r['raw']['sha256'],r['normalized']['sha256'],r['collapsed_sha256'],r['normalized_newline_sha256']}
            assert not hs&hashes,'PRIOR_CONTENT_HASH';rows.append(r)
        except Exception as e:rejected.append(dict(book=bid,error=repr(e)))
        write(R/f'{phase.upper()}_SOURCES1137.json',dict(books=rows,used_ids=[r['book'] for r in rows],rejected=rejected,source_rule='First eligible reserved English prose books by language/title/size/format/hash; selected before any plant/search outcome.'))
        if len(rows)==need:break
    assert len(rows)==need,'RESERVED_PUBLIC_PROSE_POOL_EXHAUSTED'
    res['used_ids']=sorted(set(res['used_ids'])|{r['book'] for r in rows});write(R/'RESERVATIONS1137.json',res);return rows
def replace_window(prov,body,start,pos,book):
    kept=[];end=start+5
    for w in prov['windows']:
        if w['body']!=body or w['start']>=end or w['start']+w['length']<=start:kept.append(w);continue
        if w['start']<start:kept.append(dict(w,length=start-w['start']))
        if w['start']+w['length']>end:kept.append(dict(w,start=end,length=w['start']+w['length']-end,offset=w['offset']+end-w['start']))
    kept.append(dict(body=body,start=start,length=5,offset=pos,book=book,bridge=True));prov['windows']=kept
def joined(model,key,seed,corpus,book):
    k,u,v=key;pt,prov=base_source(corpus,seed);bridges=[]
    words={}
    for pos in range(len(corpus)-4):words.setdefault(corpus[pos:pos+5],pos)
    domain=[(tuple(map(ALPH.index,w)),pos) for w,pos in sorted(words.items())]
    for start in [24,32]:
        _,states=encode(model,key,pt,trace=True);entry=states[0][start]
        assert relevant(model,entry)==relevant(model,states[1][start])
        groups=collections.defaultdict(list);winner=None;tested=0
        for wi in offset_order(len(domain),seed+start+500009):
            word,pos=domain[wi]
            if start==24 and word[0]==pt[2][24]:continue
            s=entry;out=[]
            for t,a in enumerate(word,start):
                physical,z=emit(model,k,s,a,t,0,83,27,u,v);g=(u*physical+v)%83;out.append(g);s=advance(model,k,s,a,physical,z,g,t)
            for w,pp,cy in groups[relevant(model,s)]:
                if all(x!=y for x,y in zip(out[:4],cy[:4])) and out[4]==cy[4]:winner=((w,pp),(word,pos));break
            tested+=1
            if winner:break
            groups[relevant(model,s)].append((word,pos,out))
        if winner is None:return None,dict(status='SOURCE_SUPPORT_EMPTY',domain=len(domain),tested=tested,start=start,seed=seed,scope='All natural five-gram pairs of this fixed selected corpus and base state exhausted in the declared relevant-state join constructor; no key/book redraw and no general-model exclusion.')
        for b,(word,pos) in enumerate(winner):pt[b][start:start+5]=word;replace_window(prov,b,start,pos,book)
        bridges.append(dict(start=start,tested=tested,domain=len(domain),offsets=[p for _,p in winner]))
    ct=literal(model,key,pt);assert encode(model,key,pt)==ct
    checks=dict(lengths=list(map(len,pt))==L,source_forks=all(lcp(pt[i],pt[j])==f for i,j,f in TREE),cipher_forks=all(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK,no_doubles=not any(x==y for row in ct for x,y in zip(row,row[1:])),natural=all(pt[w['body']][w['start']:w['start']+w['length']]==list(map(ALPH.index,corpus[w['offset']:w['offset']+w['length']])) for w in prov['windows']))
    assert all(checks.values()),(model,checks)
    prov.update(status='JOINED_PROSE_WITNESS',book=book,seed=seed,bridges=bridges,checks=checks,joins=[2,5,9,20,24,28,29,32,36,37,49],law='1119joined-prose fragment geometry implemented with the1054opening/copy union. Every source character comes from a recorded verbatim normalized public-prose window; two five-gram pairs enforce the exact49mask. Artificial joins and inside-word starts are disclosed. Source/keys/books never redrawn for solver results.')
    return dict(model=model,seed=seed,key=key,plaintext=pt,ciphertext=ct,provenance=prov),prov
def strict_null(parent,seed):
    ns=dict(globals());defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    return ns['make_null'](None,parent,seed,truth=None)
def freeze_protocol(phase,models):
    gate=phase=='gate';seeds=list(range(1137400000,1137400004)) if gate else list(range(1137100000,1137100002));nulls=list(range(1137450000,1137450004)) if gate else list(range(1137150000,1137150004))
    write(R/f'{phase.upper()}_PROTOCOL1137.json',dict(status='FROZEN_BEFORE_INPUTS',models=models,seeds=seeds,null_seeds=nulls,key_law='Uniform independent k0..3,u1..82,v0..82 drawn once from the case seed; no redraw.',source_law='First2pilot/4gateeligible pre-reserved public prose books, case book fixed; exact1119joined-prose geometry with natural five-gram projected joins and all source/frame prechecks. Full selected normalized corpus supplies the domain, no invented letters.',consumer=pin('scripts/m95_1137_consumer.py'),models_source=pin('scripts/m95_1137_models.py'),literal=pin('scripts/m95_1137_literal.py'),source=pin(Path(__file__)),domain_per_design=27224,cap_seconds_per_call=60,selection='Complete legal sets only, lexicographically smallest flattened source-rank text then key. No language pruning. Unique plaintext must recover exactly.',success='Owner98%+legal ciphertext-equivalent residuals; all9messages reencrypt exactly. Pilot both2pass and all4nulls complete EMPTY. Gate at least3of4pass and no readable null (conservatively require all4complete EMPTY). Caps fail recovery and remain UNKNOWN for exclusion.',procedural_separation='Generator writes inputs and separate answer files; outputs sealed and checkpoint pushed before evaluator opens answers. One executor, no independent evaluator or OS isolation claim.',A27_v3='Pinned report rule remains unchanged; no score selects or prunes candidates. EMPTYnulls cannot emit readable text.'))
    checkpoint(f'stage3 freeze {phase} source law keys seeds consumer and owner success rule')
    return seeds,nulls
def run_phase(phase,models):
    clock('stage3_phase_before',phase=phase,models=models);seeds,nullseeds=freeze_protocol(phase,models)
    books=sources(phase,len(seeds));jobs=[];parents={};draws=[]
    for model in models:
        parents[model]=[]
        for case,seed in enumerate(seeds):
            keyrng=random.Random(seed);key=[keyrng.randrange(4),keyrng.randrange(1,83),keyrng.randrange(83)];book=books[case];corpus=(ROOT/book['normalized']['path']).read_text()
            obj,prov=joined(model,key,seed,corpus,book['book']);label=f'{phase}_{model}_{case}'
            if obj is None:
                draws.append(dict(model=model,case=case,seed=seed,status='SOURCE_SUPPORT_EMPTY',provenance=prov));continue
            ip=G/f'inputs/{label}.json';ap=G/f'answers/{label}.json';write(ip,dict(model=model,ciphertext=obj['ciphertext']));write(ap,obj);parents[model].append(obj['ciphertext']);jobs.append(dict(model=model,kind='plant',case=case,seed=seed,label=label,input=pin(ip),answer_path=str(ap.relative_to(ROOT))));draws.append(dict(model=model,case=case,seed=seed,status='READY',input=pin(ip),answer=pin(ap)))
        if len(parents[model])==len(seeds):
            for case,seed in enumerate(nullseeds):
                ct,cert=strict_null(parents[model][case%len(seeds)],seed);label=f'{phase}_{model}_null_{case}';ip=G/f'inputs/{label}.json';write(ip,dict(model=model,ciphertext=ct));cp=R/f'{phase.upper()}_{model}_NULLCERT{case}_1137.json';write(cp,cert);jobs.append(dict(model=model,kind='null',case=case,seed=seed,label=label,input=pin(ip),certificate=pin(cp)))
    write(G/f'{phase}_jobs.json',jobs);write(R/f'{phase.upper()}_INPUT_SEAL1137.json',dict(jobs=[{k:v for k,v in j.items() if k!='answer_path'} for j in jobs],draws=draws,protocol=pin(R/f'{phase.upper()}_PROTOCOL1137.json')))
    checkpoint(f'stage3 seal {phase} plants and strict block nulls before search')
    outputs=[]
    for job in jobs:
        clock('stage3_consumer_before',phase=phase,model=job['model'],kind=job['kind'],case=job['case'])
        ct=read(ROOT/job['input']['path'])['ciphertext'];rec,sol=census(job['model'],ct,job['label'],cap=60)
        for w in sol:assert literal(job['model'],w['key'],w['plaintext'])==ct
        chosen=min(sol,key=lambda w:(sum(w['plaintext'],[]),w['key'])) if rec['status']=='COMPLETE' and sol else None
        seal=G/f'outputs/{job["label"]}.selected.json';write(seal,dict(chosen=chosen,call=rec));outputs.append(dict(**{k:v for k,v in job.items() if k!='answer_path'},call=rec,selection=pin(seal)))
    write(R/f'{phase.upper()}_OUTPUT_SEAL1137.json',dict(rows=outputs,answers_not_graded=True));checkpoint(f'stage3 seal all {phase} outputs before answer evaluation')
    grades=[]
    for model in models:
        plants=[];nullrows=[]
        for row in outputs:
            if row['model']!=model:continue
            chosen=read(ROOT/row['selection']['path'])['chosen']
            if row['kind']=='null':nullrows.append(dict(case=row['case'],complete=row['call']['status']=='COMPLETE',keys=row['call']['keys'],empty=row['call']['status']=='COMPLETE' and not chosen));continue
            obj=read(G/f'answers/{row["label"]}.json');correct=sum(a==b for a,b in zip(sum(obj['plaintext'],[]),sum(chosen['plaintext'],[]))) if chosen else 0
            legal=chosen is not None and literal(model,chosen['key'],chosen['plaintext'])==obj['ciphertext'];unique=len({tuple(sum(w['plaintext'],[])) for w in read(ROOT/row['call']['output']['path'])['solutions']})==1
            passed=row['call']['status']=='COMPLETE' and legal and correct>=math.ceil(.98*1027) and (correct==1027 if unique else True)
            plants.append(dict(case=row['case'],seed=row['seed'],correct=correct,total=1027,unique_legal_plaintext=unique,exact_reencryption=legal,equivalence_certificate='Both planted and recovered complete legal keys reencrypt this identical nine-body ciphertext; every residual belongs to its ciphertext-equivalence class.' if legal else None,passed=passed))
        need=3 if phase=='gate' else 2;passed=sum(x['passed'] for x in plants)>=need and len(plants)==len(seeds) and len(nullrows)==4 and all(x['empty'] for x in nullrows)
        grades.append(dict(model=model,status='GATE_PASS' if phase=='gate' and passed else 'POWERED' if passed else 'UNPOWERED',plants=plants,nulls=nullrows,pass_count=sum(x['passed'] for x in plants),source_draws=[r for r in draws if r['model']==model]))
    write(R/f'{phase.upper()}_GRADE1137.json',dict(rows=grades,outputs_sealed_before_answers=True));clock('stage3_phase_complete',phase=phase);checkpoint(f'stage3 {phase} owner-rule grades and strict null results');return grades
def main():
    clock('stage3_power_before');allowed=set(read(R/'CENSUS_DESIGNS1137.json')['models']);models=[m for m in read(R/'CONTROLS1137.json')['passed'] if m in allowed];grades=run_phase('pilot',models) if models else []
    write(R/'POWER1137.json',dict(rows=grades,powered=[r['model'] for r in grades if r['status']=='POWERED'],all_admitted=read(R/'ADMISSION_COMPLETE1137.json')['admitted']))
    clock('stage3_complete');checkpoint('stage3 complete controls source and sealed power pilot')
if __name__=='__main__':main()
