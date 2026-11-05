"""Resume only the four frozen1057 portfolios, then seal before answer access."""
from an1063_common import *
definitions(ROOT/'scripts/tp1057_run.py',{'opening_pairs','encode'},globals())
def run():
    clock('stage1_before')
    continuation=read(OLD/'CONTINUATION1057.json')
    assert sha(continuation['existing_seal']['path'])==continuation['existing_seal']['sha256']
    oldseal=read(continuation['existing_seal']['path']);assert len(oldseal['streams'])==20 and not oldseal['complete']
    streams=list(oldseal['streams']);seen={(s['case'],s['arm']) for s in streams}
    for stream in streams:
        for st in stream['stages']:
            for k in ['input','output','stderr']:assert sha(st[k]['path'])==st[k]['sha256']
    engine=read(OLD/'BUILD1057.json')['binary'];assert sha(engine['path'])==engine['sha256']
    for c in continuation['remaining']:
        assert (c['case'],c['arm']) not in seen
        clock('continuation_portfolio_before',case=c['case'],arm=c['arm'])
        for k in ['packet','order','ties']:
            if c.get(k):assert sha(c[k]['path'])==c[k]['sha256']
        p=read(c['packet']['path']);p['cr']=[[] for _ in p['ct']] if c['arm']=='TIED_0' else p['cr']
        pairs=read(c['ties']['path'])['pairs'] if c.get('ties') else []
        order=read(c['order']['path'])['order'];stages=[]
        for label,arm,cap in [('anneal',2,c['anneal_seconds']),('lds',1,c['LDS_seconds'])]:
            name=c['case']+'_'+c['arm']+'_'+label
            ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';ep=G/f'outputs/{name}.err';tp=G/f'outputs/{name}_timing.json'
            assert not any(z.exists() for z in [ip,op,ep,tp]),('never rerun completed native calls',name)
            base,extra=encode(dict(p,cap=cap),c['mode'],pairs,opening_pairs(p['ct']),order,arm)
            ip.write_text(base+extra);start=time.monotonic();events=[]
            with ip.open() as fi,op.open('w') as fo,ep.open('w') as fe:
                child=subprocess.Popen([engine['path'],str(OLD/'generated/tables/A27.actions'),str(OLD/'generated/tables/A27_order5.bin')],stdin=fi,stdout=subprocess.PIPE,stderr=fe,text=True,bufsize=1)
                try:
                    for line in child.stdout:
                        fo.write(line);fo.flush();z=json.loads(line)
                        events.append(dict(type=z['type'],keyword=z.get('keyword'),observed_seconds=time.monotonic()-start))
                    assert child.wait(timeout=25)==0
                finally:
                    if child.poll() is None:child.terminate();child.wait(timeout=10)
            rows=[json.loads(line) for line in op.read_text().splitlines()];assert rows[-1]['type']=='summary'
            write(tp,dict(events=events,timing='Parent-observed flushed line times; includes startup and scheduling latency, not exact native per-root CPU time.'))
            st=dict(name=name,input=pin(ip),output=pin(op),stderr=pin(ep),timing=pin(tp),wall_seconds=time.monotonic()-start,cap=cap,summary=rows[-1],emissions=sum(z['type']=='witness' for z in rows),mode=c['mode'],arm=arm,legacy=False)
            stages.append(st)
            with (G/'NATIVE_CALLS1063.jsonl').open('a') as f:f.write(canon(st)+'\n')
            clock('continuation_native_checkpoint',name=name,status=rows[-1]['status'],emissions=st['emissions'])
            if st['emissions'] or st['summary']['status']=='EMPTY':break
        streams.append(dict(case=c['case'],kind='plant',arm=c['arm'],mode=c['mode'],stages=stages,packet=c['packet'],permitted_crib_shape=list(map(len,p['cr']))))
        seen.add((c['case'],c['arm']))
        write(R/'CONTINUATION_PROGRESS1063.json',dict(streams=streams,answers_compared=False))
    assert len(streams)==24 and len(seen)==24
    write(R/'PILOT_OUTPUT_SEAL1063.json',dict(status='ALL24STREAMS_SEALED_BEFORE_GRADING',complete=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),streams=streams,answers_compared=False,preserved_partial_seal=continuation['existing_seal'],new_portfolios=4))
    clock('stage1_outputs_sealed',streams=24)
def grade():
    clock('stage1_grading_before')
    seal=read(R/'PILOT_OUTPUT_SEAL1063.json');assert seal['complete'] and len(seal['streams'])==24
    cases={c['name']:c for c in read(OLD/'PILOT_INPUT_SEAL1057.json')['cases']};rows=[];anatomy=[];certificates=[];keys=collections.defaultdict(set);plaintexts=collections.defaultdict(set);known_keys=collections.defaultdict(set);known_texts=collections.defaultdict(set)
    for stream in seal['streams']:
        c=cases[stream['case']];p=read(c['packet']['path']);p['cr']=[[] for _ in p['ct']] if stream['arm']=='TIED_0' else p['cr']
        outputs=[];perstage=[]
        for st in stream['stages']:
            assert sha(st['output']['path'])==st['output']['sha256']
            out=[json.loads(s) for s in Path(st['output']['path']).read_text().splitlines()];outputs+=out;perstage.append((st,out))
        witnesses=[z for z in outputs if z['type']=='witness'];texts=[]
        for h in witnesses:
            text=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],27)
            assert text is not None and encrypt(h['keyword'],h['q'],text,27)==p['ct']
            texts.append(text);keys[c['name']].add(canon([h['keyword'],h['q']]));plaintexts[c['name']].add(canon(text))
        row=dict(case=c['name'],kind=c['kind'],arm=stream['arm'],emissions=len(witnesses),statuses=[st['summary']['status'] for st in stream['stages']],owner_pass=False,grade='NO_EMISSION',reencrypted_characters=sum(sum(map(len,t)) for t in texts))
        if c['kind']=='plant':
            assert sha(c['answer']['path'])==c['answer']['sha256'];ans=read(c['answer']['path'])
            assert encrypt(ans['w'],ans['q'],ans['text'],27)==p['ct']
            known_keys[c['name']].add(canon([ans['w'],ans['q']]));known_texts[c['name']].add(canon(ans['text']))
            correct=[sum(x==y for a,b in zip(t,ans['text']) for x,y in zip(a,b)) for t in texts]
            good=bool(correct) and correct[0]>=math.ceil(.98*1027)
            row.update(correct=correct[0] if correct else None,total=1027,accuracy=correct[0]/1027 if correct else None,owner_pass=good,grade='TRUE' if good else 'FALSE_LEGAL' if texts else 'NO_EMISSION',equivalence_certified=bool(texts),nine_body_reencryption=bool(texts),exact=bool(correct) and correct[0]==1027,residual_count=1027-correct[0] if correct else None)
            for h,text in zip(witnesses,texts):
                residuals=[dict(body=b,position=t,planted=x,recovered=y) for b,(aa,bb) in enumerate(zip(ans['text'],text)) for t,(x,y) in enumerate(zip(aa,bb)) if x!=y]
                certificates.append(dict(case=c['name'],arm=stream['arm'],planted_answer=c['answer'],input=c['packet'],selected_keyword=h['keyword'],selected_q=h['q'],key_bijection=sorted(h['q'])==list(range(83)),legal_A4_domain=h['keyword'][2:]==[0,0] and all(0<=v<27 for v in h['keyword'][:2]),characters=1027,correct=1027-len(residuals),residuals=residuals,alternative_legal_decode=True,alternative_exact_9body_reencryption=True,planted_exact_9body_reencryption=True,certificate='Each residual belongs to a full legal alternative whose ciphertext equals the planted ciphertext at all1027positions; the key and exact replay make this constructive, without a language-score acceptance rule.'))
            order=read(c['order']['path'])['order'];rid=ans['w'][0]*27+ans['w'][1];rootrows=[z for z in outputs if z['type']=='root'];visits=[z for z in rootrows if z['keyword']==ans['w']]
            stages=[]
            for st,out in perstage:
                rr=[z for z in out if z['type']=='root'];true=[z for z in rr if z['keyword']==ans['w']]
                best=st['summary'];q=best['best_q'];bound=[i for i,v in enumerate(q) if v>=0]
                timing=read(st['timing']['path']) if st.get('timing') else None;alloc=[]
                if timing:
                    ev=timing['events']
                    for j,e in enumerate(ev):
                        if e['type']=='root':
                            end=next((v['observed_seconds'] for v in ev[j+1:] if v['type'] in ['root','summary']),st['wall_seconds'])
                            alloc.append(dict(keyword=e['keyword'],observed_seconds=end-e['observed_seconds']))
                stages.append(dict(name=st['name'],arm=st['arm'],native_seconds=best['seconds'],root_count=len(rr),legal_root_count=sum(z['legal'] for z in rr),true_root_visited=bool(true),true_root_legal=bool(true) and true[0]['legal'],true_root_forced_bound=true[0]['bound'] if true else None,true_root_forced_right=sum(v>=0 and v==ans['q'][i] for i,v in enumerate(true[0]['q'])) if true else None,best_keyword=best.get('best_keyword'),best_root_is_true=best.get('best_keyword')==ans['w'],best_depth=best['best_prefix_depth'],names_assigned=len(bound),names_right=sum(q[i]==ans['q'][i] for i in bound),per_root_observed_seconds=alloc,per_root_native_seconds='Not recorded by frozen1057binary; exact historical allocation is unrecoverable. A sole legal annealing root receives the remaining stage cap.',emission_seconds=[z.get('seconds_at_emit') for z in out if z['type']=='witness']))
            anatomy.append(dict(case=c['name'],arm=stream['arm'],true_root=ans['w'],true_root_rank=order.index(rid)+1,true_root_visited=bool(visits),true_root_legal=any(z['legal'] for z in visits),stages=stages,names_caveat='Chart-name comparison is directly interpretable at the true root; full assigned permutations can still fail physical decoding at other roots.'))
        rows.append(row)
    arms={}
    for arm in ['P1_48','TIED_48','TIED_0']:
        plants=[z for z in rows if z['kind']=='plant' and z['arm']==arm];nulls=[z for z in rows if z['kind']=='null' and z['arm']==arm]
        arms[arm]=dict(plants=len(plants),true=sum(z['grade']=='TRUE' for z in plants),false_legal=sum(z['grade']=='FALSE_LEGAL' for z in plants),exact=sum(z['exact'] for z in plants),nulls=len(nulls),null_emissions=sum(z['emissions'] for z in nulls))
    ambiguous=any(z['grade']=='FALSE_LEGAL' for z in rows)
    write(R/'PILOT_GRADES1063.json',dict(status='AMBIGUOUS_48' if ambiguous else 'COMPLETED_1057_TIES_NO_GAIN',arms=arms,rows=rows,distinct_emitted_keys={k:len(v) for k,v in keys.items()},distinct_emitted_plaintexts={k:len(v) for k,v in plaintexts.items()},legal_keys_including_planted_lower_bounds={k:len(v|keys[k]) for k,v in known_keys.items()},legal_plaintexts_including_planted_lower_bounds={k:len(v|plaintexts[k]) for k,v in known_texts.items()},output_seal=pin(R/'PILOT_OUTPUT_SEAL1063.json'),owner_gate_credit=0,ladder_admitted=not ambiguous))
    write(R/'ANATOMY1063.json',dict(rows=anatomy,timing_limit='Original1057root records lack timestamps. Continuation adds parent-observed timing without changing frozen solver code. Exact historical seconds per root cannot be recreated without forbidden reruns.'))
    write(R/'EQUIVALENCE1063.json',dict(certificates=certificates,independent_physical_replay='Performed separately byan1063_recount.py'))
    clock('stage1_checkpoint',ambiguous=ambiguous,arms=arms)
if __name__=='__main__':globals()[sys.argv[1]]()
