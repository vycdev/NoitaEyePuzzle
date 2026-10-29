from common import *
from physical import verify, inverse
from collections import Counter
import re
C=load('counters337',ROOT/'results/canonical_saved_card_census_20261029/counters.py')

def runs(S):
    hist=Counter();spans=[]
    for i in range(9):
        for j in range(i):
            a,b=S[i],S[j];d=C.lcp(a,b)
            word=''.join(str(int(x==y)) for x,y in zip(a[d+1:],b[d+1:]))
            for m in re.finditer('1+',word):
                hist[len(m.group())]+=1
                if len(m.group())>=13:spans.append(dict(i=i,j=j,start=d+1+m.start(),length=len(m.group()),first_divergence=d))
    return dict(run_histogram=dict(sorted(hist.items())),run13=bool(spans),Lmax=max(hist,default=0),spans=spans)

def score(q):
    z=C.packet_score(q,q['H']);z.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
    for k,v in zip(C.MARGINAL_NAMES,z.pop('marginals')):z[k]=v
    z.update(runs(q['S']));z['mask']=[q['S'][0][t]==q['S'][1][t] for t in range(49)]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    return clean(z)

def cell(ss):
    items={k:dist([s[k] for s in ss],v) for k,v in C.SCALARS.items()}
    items.update({k:dist([s[k] for s in ss],v) for k,v in zip(C.MARGINAL_NAMES,C.PUBLISHED)})
    return dict(n=len(ss),six_floors={k:sum(s['hits'][k] for s in ss) for k in C.FLOORS},doubles=sum(s['doubles'] for s in ss),coverage_items=items,coverage_count=sum(x['inside'] for x in items.values()),S2=dist([s['S2'] for s in ss]),E8=dist([s['E8'] for s in ss]),run13=sum(s['run13'] for s in ss),mask=sum(s['mask'] for s in ss),Lmax=max(s['Lmax'] for s in ss),languages={l:sum(s['language']==l for s in ss) for l in ['en','fi']})

def gates(z,nul):
    n=z['n'];return dict(floors=min(z['six_floors'].values())>=math.ceil(.1*n),coverage=z['coverage_count']>=8,S2=z['S2']['median']<=132,runs=z['run13']>=math.ceil(n/8),null=nul['run13']<=math.floor(n/16),doubles=z['doubles']==0)

def paired(ss,a):
    by={(s['id'],s['trial']):s for s in ss}
    return sign([int(s['run13'])-int(by[a+'_NULL',s['trial']]['run13']) for s in ss if s['id']==a])

def finalizer(ss,arms,main=False):
    ss=json.loads(json.dumps(clean(ss),allow_nan=False));cs={a:cell([s for s in ss if s['id']==a]) for a in [x for a in arms for x in [a,a+'_NULL']]}
    ts={a:gates(cs[a],cs[a+'_NULL']) for a in arms};eligible=[a for a in arms if all(ts[a].values())]
    selected=sorted(eligible,key=lambda a:(-cs[a]['run13'],-cs[a]['coverage_count'],cs[a]['S2']['median'],arms.index(a)))[:1]
    frontier=[]
    for a in arms:
        x=cs[a];v=(x['run13'],x['coverage_count'],-x['S2']['median']);dominators=[]
        for b in arms:
            y=cs[b];w=(y['run13'],y['coverage_count'],-y['S2']['median'])
            if all(j>=i for i,j in zip(v,w)) and any(j>i for i,j in zip(v,w)):dominators.append(b)
        frontier.append(dict(id=a,runs=x['run13'],coverage=x['coverage_count'],S2=x['S2']['median'],pareto=not dominators,dominated_by=dominators))
    tests={a:paired(ss,a) for a in arms}
    return dict(cells=cs,gate_tests=ts,selected=selected,frontier=frontier,paired_tests=tests,verdict=('CANDIDATE' if selected and tests[selected[0]]['p']<.01 else 'PARTIAL') if main else ('ADVANCE' if selected else 'NONE'))

def report_text(z,title):
    ls=[title,'',f"Verdict: {z['verdict']}.",'','|Arm|Six floors|Card /10|Median S2|Run groups|Null run groups|Exact masks|Max run|','|---|---|---:|---:|---:|---:|---:|---:|']
    for a in z['gate_tests']:
        c=z['cells'][a];nu=z['cells'][a+'_NULL'];ls.append(f"|{a}|{'/'.join(map(str,c['six_floors'].values()))}|{c['coverage_count']}|{c['S2']['median']:g}|{c['run13']}/{c['n']}|{nu['run13']}/{nu['n']}|{c['mask']}|{c['Lmax']}|")
    ls+=['','Selected: '+(', '.join(z['selected']) or 'none')+'.','Pareto: '+', '.join(r['id'] for r in z['frontier'] if r['pareto'])+'.']
    return '\n'.join(ls)+'\n'

def verify_null(q,p):
    S,T,P=q['S'],p['S'],q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i in range(9):
        assert Counter(S[i])==Counter(T[i]) and S[i][:C.OPEN[i]+1]==T[i][:C.OPEN[i]+1]
        assert all(a!=b for a,b in zip(S[i],S[i][1:]))
    for h in p['H']:
        for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert S[i][start:start+h['length']]==[P[a] for a in T[i][start:start+h['length']]]

def independent(q,s):
    a=C.independent_returns(q['S']);assert a['lag_counts']==s['lag_counts'] and a['opportunities']==s['opportunities']
    for k,v in zip(C.MARGINAL_NAMES,a['marginals']):
        assert (v is None and s[k] is None) or (not math.isfinite(v) and s[k] is None) or abs(v-s[k])<1e-9
    # A second run scanner using incremental counters, independent of regex boundaries.
    hist=Counter()
    for i in range(9):
        for j in range(i):
            a,b=q['S'][i],q['S'][j];d=C.lcp(a,b);cur=0
            for t in range(d+1,min(len(a),len(b))):
                if a[t]==b[t]:cur+=1
                elif cur:hist[cur]+=1;cur=0
            if cur:hist[cur]+=1
    assert dict(hist)=={int(k):v for k,v in s['run_histogram'].items()}

def states(k,pt):
    loc=inverse(k['deck']);U=[inverse(u) for u in k['actions']];A=len(k['read']);h=[0]*k.get('H',0);last=-1;out=[]
    for a in pt:
        sites=k['read'] if k['id']=='K0' else [k['read'][(sum(h)-v)%A] for v in range(A)]
        raw=loc.index(sites[a]);c=raw
        if c==last:c=loc.index(min(set(range(83))-set(k['read'])))
        out.append(dict(D=inverse(loc),h=h[:],last=last,c=c,raw=raw));last=c;loc=[U[a][p] for p in loc]
        if k['id']=='LF4':h=h[1:]+[a]
    return out

def run_audit(q,s):
    if not s['spans']:return []
    xx=[states(q['key'],pt) for pt in q['pt']];out=[]
    for h in s['spans']:
        i,j,start,L=h['i'],h['j'],h['start'],h['length'];ticks=[]
        for t in range(start,start+L):
            a,b=xx[i][t],xx[j][t];assert a['c']==b['c']==q['S'][i][t]==q['S'][j][t]
            ticks.append(dict(t=t,equal_decks=a['D']==b['D'],support=sum(x!=y for x,y in zip(a['D'],b['D'])),same_input=q['pt'][i][t]==q['pt'][j][t],same_history=a['h']==b['h'],left_guard=a['c']!=a['raw'],right_guard=b['c']!=b['raw']))
        out.append(dict(id=q['id'],trial=q['trial'],**h,equal_decks_throughout=all(x['equal_decks'] for x in ticks),ticks=ticks))
    return out

def node(jobs,name):
    used=clock(name+' before node worker');src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
    assert not dst.exists();secs=min(5000,12600-used-600)
    with (GEN/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+secs)],cwd=ROOT,env=env(),stdout=f,stderr=f,timeout=secs,check=True)
    return rows(dst)

def stage(name,base,n,arms):
    clock(name+' before draw');trials=balanced(base,n);save(name.upper()+'_PROTOCOL.json',dict(trials=trials,arms=arms,balanced=True,n=n,before_draw=True))
    qs=node([dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in arms],name)
    ss=[score(q) for q in qs];p=GEN/(name+'_scores.jsonl');p.write_text(''.join(json.dumps(s,separators=(',',':'),allow_nan=False)+'\n' for s in ss))
    save(name.upper()+'_CLOSED_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),closed_before_aggregation=True,pins=[pin(GEN/(name+'_packets.jsonl')),pin(p)]))
    expected={(a+suffix,t) for a in arms for suffix in ['', '_NULL'] for t in trials};assert len(qs)==len(expected) and {(q['id'],q['trial']) for q in qs}==expected
    by={(q['id'],q['trial']):q for q in qs};chars=0;witness=[]
    for q,s in zip(qs,ss):
        independent(q,s)
        if q['control']:verify_null(q,by[q['parent_id'],q['trial']])
        else:chars+=verify(q);witness+=run_audit(q,s)
    for t in trials:
        for a in arms:
            other=a.rsplit('_',1)[0]+'_'+('K0' if a.endswith('LF4') else 'LF4')
            if other in arms:assert by[a,t]['source_hash']==by[other,t]['source_hash'] and by[a,t]['key']['actions']==by[other,t]['key']['actions']
        assert len({by[a,t]['base_key_hash'] for a in arms})==1
    save(name.upper()+'_VALIDATION.json',dict(status='PASS',original_packets=len(qs)//2,null_packets=len(qs)//2,characters=chars,independent_return_run_packets=len(qs),source_only_acceptance=[dict(id=q['id'],trial=q['trial'],plan=q['source_plan']) for q in qs if not q['control']],run_spans=len(witness),runtime_reads=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text())))
    save(name.upper()+'_RUN_AUDIT.json',dict(status='PASS',spans=witness))
    out=finalizer(rows(p),arms,main=name=='main');save(name.upper()+'.json',out);clock(name+' checkpoint');return out,ss

def pins():
    for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']

def power(ss,a):
    by={(s['id'],s['trial']):s for s in ss};win=lose=tie=0
    for s in ss:
        if s['id']!=a:continue
        d=int(s['run13'])-int(by[a+'_NULL',s['trial']]['run13']);win+=d>0;lose+=d<0;tie+=d==0
    n=win+lose+tie;num=0
    for w in range(65):
        for l in range(65-w):
            d=w+l
            if Fraction(sum(math.comb(d,j) for j in range(w,d+1)),2**d)>=Fraction(1,100):continue
            num+=math.comb(64,w)*math.comb(64-w,l)*win**w*lose**l*tie**(64-w-l)
    p=Fraction(num,n**64);ok=p>=Fraction(4,5) and win>lose
    save('POWER.json',dict(status='PASS' if ok else 'STOP',pilot_n=n,arm_only=win,null_only=lose,ties=tie,planned_n=64,alpha=.01,exact_numerator=str(p.numerator),exact_denominator=str(p.denominator),projected_power=float(p),minimum=.8,scope='Exact plug-in multinomial projection of whole-group paired outcomes; pilot uncertainty remains. No eighty-percent unconditional guarantee.'))
    return ok

def run():
    try:os.nice(10);priority='own-controller nice+10 succeeded; child inherits'
    except OSError as e:priority='own-controller nice denied; inherited priority: '+str(e)
    save('PRIORITY.json',dict(workers=1,threads=1,status=priority))
    assert read('TOY.json')['status']=='PASS';assert read('TOY.json')['selected']==LAWS
    clock('2 exact toy checkpoint')
    names=['PROTOCOL.json','TOY.json','TOY_PROTOCOL.json','TOY_AMENDMENT.json','CATALOG.json','laws.cjs','source_laws.cjs','source.cjs','tc109.cjs','encoders.cjs','public_readers.cjs','block_null.cjs','worker.cjs','study.py','common.py','physical.py']
    save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_rehearsal_and_screen=True,pins=[pin(OUT/f) for f in names]+read('INPUT_CLOSURE.json')['files']))
    z,ss=stage('rehearsal',337190000,2,ARMS)
    again=finalizer(rows(GEN/'rehearsal_scores.jsonl'),ARMS);assert z==again
    text=report_text(z,'Two-group throwaway serialized report');(GEN/'rehearsal_report.md').write_text(text)
    assert text==report_text(json.loads(json.dumps(again)),'Two-group throwaway serialized report')
    # Both main branches are exercised without changing the real two-group record.
    main=finalizer(rows(GEN/'rehearsal_scores.jsonl'),ARMS,main=True);assert main==finalizer(json.loads(json.dumps(ss)),ARMS,main=True)
    save('REHEARSAL.json',dict(status='PASS',two_groups=True,serialized_packet_scores_report_finalizer=True,main_mode_json_roundtrip=True,pins=[pin(GEN/'rehearsal_report.md'),pin(OUT/'REHEARSAL_CLOSED_SEAL.json')],no_scientific_credit=True))
    clock('3 full finalizer rehearsal checkpoint');pins()
    z,ss=stage('screen',337100000,16,ARMS);save('SELECTION.json',dict(selected=z['selected'],gate_tests=z['gate_tests']));save('FRONTIER.json',dict(rows=z['frontier']))
    if not z['selected']:
        save('VERDICT.json',dict(verdict='NONE',reason='No arm passes all frozen screen criteria.',pilot='NOT RUN: screen gate',main='NOT RUN: screen gate',readable=False));return
    a=z['selected'][0];pins();z,ss=stage('pilot',337150000,16,[a])
    if not power(ss,a):save('VERDICT.json',dict(verdict='PARTIAL',selected=a,reason='Screen passes; power below80%.',main='NOT RUN: power gate',readable=False));return
    pins();save('MAIN_SEAL.json',dict(before_main=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),selected=a,pins=[pin(OUT/f) for f in ['STUDY_SEAL.json','SELECTION.json','POWER.json','REHEARSAL.json']]))
    z,ss=stage('main',337200000,64,[a]);save('VERDICT.json',dict(verdict=z['verdict'],selected=a,reason='Frozen64-group main complete.',readable=False))
if __name__=='__main__':run()
