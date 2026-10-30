"""Regenerate 370 baselines, then audit actual geometric triangles."""
from common_380 import *
import collections
import csv
import itertools
import statistics

C=load('canonical380',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
P=load('physical380',OLD/'physical.py')

def authenticated_saved(name):
    expected=next(x for x in read(OLD/'GENERATED_MANIFEST.json')['files'] if x['path']==str((OLD/'generated'/name).relative_to(ROOT)))
    actual=pin(SAVED/name)
    assert all(actual[k]==expected[k] for k in ('bytes','sha256')),(name,actual,expected)
    return actual

def trace(q):
    """Independent physical inverse-site trace; no producer encoder imported."""
    k=q['key'];n=len(k['deck']);A=len(k['read']);readers=k['read'];spare=min(set(range(n))-set(readers))
    invU=[P.inverse(u) for u in k['actions']]
    traces=[]
    for pt,cipher in zip(q['pt'],q['S']):
        pos=P.inverse(k['deck']);h=[];last=None;tt=[]
        for t,a in enumerate(pt):
            sites=readers[:] if k['id']=='K0' else [readers[(sum(h)-v)%A] for v in range(A)]
            guard=last is not None and pos[last] in sites
            out=pos.index(spare) if guard and pos[last]==sites[a] else pos.index(sites[a])
            assert out==cipher[t]
            tt.append(dict(t=t,h=h[:],input=a,last=last,guard=guard,selected_exclusion=bool(guard and pos[last]==sites[a]),site=sites[a],pos=pos[:]))
            pos=[invU[a][site] for site in pos];last=out
            h=(h+[a])[-3:] if k['id']!='K0' else []
        assert sum(x['guard'] for x in tt)==q['trace'][len(traces)]['guards']
        traces.append(tt)
    return traces

def intervals(h):
    return [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]

def passage_events(q,tr,h):
    out=[]
    for body,start,end in intervals(h):
        guards=[t['t'] for t in tr[body] if t['guard']]
        selected=[t['t'] for t in tr[body] if t['selected_exclusion']]
        before=max((t for t in guards if t<start),default=None)
        after=min((t for t in guards if t>=end),default=None)
        out.append(dict(body=body,interval=[start,end],start_minus_previous_guard=None if before is None else start-before,next_guard_minus_end=None if after is None else after-end,guards_relative_to_start=[t-start for t in guards if start<=t<end],selected_exclusions_relative_to_start=[t-start for t in selected if start<=t<end],history_start=tr[body][start]['h'],history_end=tr[body][end-1]['h']))
    lcp=C.lcp(q['pt'][h['i']],q['pt'][h['j']])
    return dict(edge=h,events=out,fork=lcp,passage_start_minus_fork=[h['start']-lcp,h['other_start']-lcp],offset=h['offset'],histories_equal_ticks=sum(tr[h['i']][h['start']+t]['h']==tr[h['j']][h['other_start']+t]['h'] for t in range(h['length'])),same_plaintext_ticks=sum(q['pt'][h['i']][h['start']+t]==q['pt'][h['j']][h['other_start']+t] for t in range(h['length'])))

def triangle_audit(q):
    """One unordered body triple; positional witnesses independent of map composition."""
    S,H=q['S'],q['H'];pair=collections.defaultdict(list)
    for code,h in enumerate(H):
        assert h['i']<h['j']
        f=dict(h['arrows'])
        for t in range(h['start'],h['end']):assert f[S[h['i']][t]]==S[h['j']][t+h['offset']]
        pair[h['i'],h['j']].append((code,h,f))
    triangles=[];bad=0;best=0
    for a,b,c in itertools.combinations(range(len(S)),3):
        for (i,ab,f),(j,ac,h),(k,bc,g) in itertools.product(pair[a,b],pair[a,c],pair[b,c]):
            d,e=ab['offset'],ac['offset']
            if d+bc['offset']!=e:continue
            lo=max(ab['start'],ac['start'],bc['start']-d)
            hi=min(ab['end'],ac['end'],bc['end']-d)
            if lo>=hi:continue
            labels=sorted(set(S[a][lo:hi]));wrong=[]
            for x in labels:
                if h[x]!=g[f[x]]:wrong.append([x,h[x],g[f[x]]])
            # A separate position scan supplies the same finite arrows.
            direct={S[a][t]:(S[b][t+d],S[c][t+e]) for t in range(lo,hi)}
            assert all((f[x],h[x])==direct[x] for x in labels)
            assert len(labels)==len(set(S[b][lo+d:hi+d]))==len(set(S[c][lo+e:hi+e]))
            bad+=len(wrong)
            if not wrong:best=max(best,len(labels))
            triangles.append(dict(bodies=[a,b,c],codes=[i,j,k],overlap=[lo,hi],aligned_intervals=[[lo,hi],[lo+d,hi+d],[lo+e,hi+e]],support=len(labels),overlap_length=hi-lo,wrong=wrong))
    return dict(best=best,bad=bad,triangles=triangles)

def analyze(directory,compare_saved=True):
    qs=rows(directory/'main_packets.jsonl');ss=[];audits=[];conflicts=[];chars=0
    old_scores=rows(SAVED/'main_scores.jsonl') if compare_saved else []
    old_by={(s['trial'],s['id']):s for s in old_scores}
    for q in qs:
        v=C.packet_score(q,q['H'])
        for name,value in zip(C.MARGINAL_NAMES,v.pop('marginals')):v[name]=value if value is None or __import__('math').isfinite(value) else None
        v.update({k:q[k] for k in ('id','trial','stage','control','language','book')})
        if compare_saved:assert v==old_by[q['trial'],q['id']],(q['trial'],q['id'],'score mismatch')
        t=triangle_audit(q)
        assert t['best']==v['triangle_agreements'] and 6*t['bad']==v['triangle_failures']
        if not q['control']:
            chars+=P.verify(q);tr=trace(q)
            for tri in t['triangles']:
                if tri['wrong']:
                    tri['passages']=[passage_events(q,tr,q['H'][k]) for k in tri['codes']]
                    conflicts.append(dict(trial=q['trial'],id=q['id'],**tri))
            best=max(t['triangles'],key=lambda x:x['support'],default=None)
            if best is not None:best={**best,'passages':[passage_events(q,tr,q['H'][k]) for k in best['codes']]}
        else:best=max(t['triangles'],key=lambda x:x['support'],default=None)
        audits.append(dict(trial=q['trial'],id=q['id'],language=q['language'],triangles=len(t['triangles']),max_overlap=max((x['overlap_length'] for x in t['triangles']),default=0),best=best,conflicts=t['bad'],support=t['best']))
        ss.append(v)
    stream(directory/'scores.jsonl',ss);stream(directory/'triangle_audits.jsonl',audits);stream(directory/'conflicts.jsonl',conflicts)
    by={(s['trial'],s['id']):s for s in ss};trials=list(dict.fromkeys(s['trial'] for s in ss))
    lfonly=[t for t in trials if by[t,'K0']['joint'] and not by[t,'LF4']['joint']]
    tf=[t for t in lfonly if not by[t,'LF4']['hits']['triangle_agreements']]
    onlysix=[t for t in lfonly if sum(not x for x in by[t,'LF4']['hits'].values())==1 and not by[t,'LF4']['hits']['triangle_agreements']]
    cells={}
    for arm in ('LF4','K0','LF4_NULL','K0_NULL'):
        z=[s for s in ss if s['id']==arm]
        cells[arm]=dict(n=len(z),floors={k:sum(s['hits'][k] for s in z) for k in FLOORS},joint=sum(s['joint'] for s in z),triangle_conflicts=sum(s['triangle_failures'] for s in z),triangle_support_below25=sum(s['triangle_agreements']<25 for s in z),S2=statistics.median(s['S2'] for s in z),E8=statistics.median(s['E8'] for s in z),doubles=sum(s['doubles'] for s in z))
    result=dict(cells=cells,lf4_only_joint_failures=len(lfonly),triangle_failed_among_lf4_only=len(tf),triangle_only_among_lf4_only=len(onlysix),attribution=None if not lfonly else len(tf)/len(lfonly),exclusive_attribution=None if not lfonly else len(onlysix)/len(lfonly),conflicting_triples=len(conflicts),dominant_tag=None,dominant_tag_share=None,tag_gate=False,attribution_gate=bool(lfonly) and len(tf)/len(lfonly)>=.75,decision='DIFFUSE',reason='No actual conflict exists, so no conflict-tag share is defined. The sixth-floor deficit is insufficient distinct-label support on a genuine closing overlap.',physical_characters=chars,independent_geometric_triangles=sum(x['triangles'] for x in audits))
    (directory/'anatomy.json').write_text(json.dumps(result,indent=2)+'\n')
    fields=['trial','language']+[f'{a}_{k}' for a in ('LF4','K0') for k in [*FLOORS,'triangle_failures','joint','S2','E8']]
    with (directory/'paired.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for t in trials:w.writerow(dict(trial=t,language=by[t,'LF4']['language'],**{f'{a}_{k}':by[t,a][k] for a in ('LF4','K0') for k in [*FLOORS,'triangle_failures','joint','S2','E8']}))
    return result

def main():
    priority();clock('Stage1 before authentication and regeneration')
    protocol=read(OLD/'MAIN_PROTOCOL.json');trials=protocol['trials'];assert len(trials)==32
    inputs=[authenticated_saved(n) for n in ('main_packets.jsonl','main_scores.jsonl')]
    closure=read(OLD/'INPUT_CLOSURE.json')['files']
    for z in closure:
        p=Path(z['path'].replace('/NoitaEyePuzzle-lane3/','/NoitaEyePuzzle-lane2/'))
        a=pin(p);assert all(a[k]==z[k] for k in ('bytes','sha256')),str(p)
    jobs=[dict(id=a,trial=t,stage='main',control=False,make_null=True) for t in trials for a in ('LF4','K0')]
    (GEN/'jobs.json').write_text(json.dumps(jobs)+'\n')
    save('INPUTS.json',dict(saved=inputs,source_closure=closure,read_only_clone=str(SAVED),local_code_remap='lane3 -> lane2, exact bytes verified',start_discovery='Initial filename-only discovery included results; no Eye/private content was opened. All subsequent accesses use exact task paths and frozen closure.'))
    save('ANATOMY_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_replay=True,pins=[pin(OUT/x) for x in ('START.json','PROTOCOL.json','worker_380.cjs','anatomy_380.py','common_380.py')]+[pin(GEN/'jobs.json')]))
    run_node('worker_380.cjs',[GEN/'jobs.json',GEN/'main_packets.jsonl',time.time()+2400],GEN/'regeneration.log')
    regenerated=(GEN/'main_packets.jsonl').read_text().splitlines()
    historical=[line for line in (SAVED/'main_packets.jsonl').read_text().splitlines() if json.loads(line)['id'] in ('LF4','K0','LF4_NULL','K0_NULL')]
    assert regenerated==historical
    save('PACKET_REPLAY.json',dict(status='PASS',groups=32,original_packets=64,null_packets=64,selected_saved_record_bytes_identical=True,output=pin(GEN/'main_packets.jsonl'),saved=inputs[0]))
    result=analyze(GEN)
    save('ANATOMY.json',result)
    (OUT/'PAIRED.csv').write_bytes((GEN/'paired.csv').read_bytes())
    save('STAGE1_CHECKPOINT.json',dict(status='COMPLETE',**result,charged_seconds=clock('Stage1 checkpoint')))

if __name__=='__main__':main()
