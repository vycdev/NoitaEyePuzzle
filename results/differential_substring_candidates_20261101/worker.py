"""Frozen oracle, full pipeline, lawful/fault controls and sealed comparisons."""
import sys, signal, time, copy, itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import engine_a as A
import engine_b as B
import consumer_c as C

def oracle(out):
    out.mkdir(); m=Meter(); tables={}; enumerations=[]
    for name in (0,1):
        for grammar in GRAMMARS:
            dictionary={}
            for length in range(4):
                for word in itertools.product(range(3),repeat=length):
                    for initial in range(3):
                        m.add(occ=2,coord=2+len(word)); p=0; last=initial; wire=[]
                        for letter in word:
                            p=(p+1+(letter-last)%3)%5; last=letter
                            wire.append(p if name==0 else (p*p*p+7)%5)
                            m.add(coord=8,transitions=1)
                        allowed=(grammar=='FREE' or (grammar=='NOZERO' and all(a!=0 for a in word)) or
                                 (grammar=='NOEQUAL' and all(x!=y for x,y in zip(word,word[1:]))) or
                                 (grammar=='STARTZERO' and (not word or word[0]==0)))
                        m.add(grammar=length,incidences=1)
                        enumerations.append(dict(name=name,grammar=grammar,source=list(word),initial=initial,wire=wire,accepted=allowed))
                        if allowed: dictionary.setdefault(blob(wire).strip(),{}).setdefault(blob(list(word)).strip(),[]).append([initial,0])
            tables[f'{name}:{grammar}']={w:[dict(source=load_word,initial=initials) for load_word,initials in sorted([(json.loads(k),v) for k,v in groups.items()])] for w,groups in dictionary.items()}
    raw=m.encode(tables); (out/'dictionary.json').write_bytes(raw)
    (out/'enumerations.json').write_bytes(m.encode(enumerations))
    assert len(enumerations)==960 and m.d['occ']==1920
    assert all(m.d[k]<=ORACLE[k] for k in CAPS)
    save(out/'receipt.json',dict(meter=m.d,enumerations=960,source_events=2448,pass_gate=True,
                                 dictionary_sha256=sha(raw),utc=utc()))

def oracle_compare(rows,tables,m):
    checks=[]
    for row in rows:
        q=row['query']
        if q['N']!=5: continue
        expected=tables[f"{q['name']}:{q['grammar']}"].get(blob(q['wire']).strip(),[])
        m.tree(expected); checks.append(dict(id=q['id'],ok=row['candidates']==expected))
    return checks

def route(queries,engine,m,mutant='none',cap=None):
    rows=[engine.decode(q,m,mutant,cap) for q in queries]
    report=assemble(rows,m,'INCOMPLETE' if cap is not None else 'COMPLETE',len(queries))
    raw=m.encode(report); parsed=m.parse(raw)
    consumer=C.consume(parsed,queries,m,allow_incomplete=cap is not None)
    return report,raw,parsed,consumer

def full(which,out,mutant):
    out.mkdir(); m=Meter(); queries=catalogue(m); engine=A if which=='A' else B
    report,raw,parsed,consumer=route(queries,engine,m,mutant)
    dictionary=load(G/'oracle/dictionary.json')
    checks=oracle_compare(report['rows'],dictionary,m)
    invariance=[]; reductions=[]
    for r,o in zip(report['rows'],report['observer']):
        q=r['query']; n=len(q['b']); k=o['distinct']
        if q['grammar']=='FREE': invariance.append(k==(q['A'] if n else 1))
        if q['grammar']=='NOEQUAL': invariance.append(k in ((0,q['A']) if n else (1,)))
        if q['grammar'] in ('STARTZERO','NOZERO') and n: reductions.append(k<q['A'])
    scientific=dict(rows=len(queries),tiny=sum(q['N']==5 for q in queries),native=sum(q['N']==83 for q in queries),
                    dictionary_checks=len(checks),dictionary_agreement=all(x['ok'] for x in checks),
                    shift_invariance=all(invariance),constraint_reduction=any(reductions),
                    empty_rows=sum(not q['wire'] for q in queries),physical_failures=consumer['physical_failures'],source_failures=consumer['source_failures'])
    if mutant=='none': gate=consumer['ok'] and scientific['dictionary_agreement'] and all(invariance) and any(reductions)
    else: gate=not consumer['ok'] and consumer['physical_failures']>0 and consumer['source_failures']>0 and scientific['dictionary_agreement']
    records=streams(report,parsed,consumer)
    pins={}
    for name in STREAMS:
        data=raw if name=='report' else m.encode(records[name])
        (out/(name+'.json')).write_bytes(data); pins[name]=dict(bytes=len(data),sha256=sha(data))
    (out/'oracle_checks.json').write_bytes(m.encode(checks))
    within={k:m.d[k]<=CAT[k] for k in CAPS}
    rec=dict(utc=utc(),engine=which,mutant=mutant,scientific=scientific,histograms=histograms(report),
             meter=m.d,bounds=CAT,within=within,streams=pins,pass_gate=gate and all(within.values()))
    save(out/'receipt.json',rec); save(out/'SEALED.json',dict(utc=utc(),receipt_sha256=sha((out/'receipt.json').read_bytes()),streams=pins))
    print(blob(rec))
    assert rec['pass_gate'], 'FULL_REQUIRED_GATE_FAILED'

def histograms(report):
    h={}
    for row,obs in zip(report['rows'],report['observer']):
        q=row['query']; key=f"{q['N']}/{q['A']}/{q['grammar']}"
        d=h.setdefault(key,dict(distinct={},multiplicity={}))
        for field,val in [('distinct',obs['distinct']),('multiplicity',obs['initial_multiplicity'])]:
            d[field][str(val)]=d[field].get(str(val),0)+1
    return h

def fixtures(m):
    specifications=[('epsilon','FREE',[]),('none','NOZERO',[0,1,1]),('unique','STARTZERO',[1,0]),('ambiguous','FREE',[0,1])]
    qs=[query('fixture:'+ident,5,3,0,g,b,m) for ident,g,b in specifications]
    qs += [query('fixture:emptyI',5,3,0,'FREE',[1],m,I=[]),query('fixture:emptyF',5,3,0,'FREE',[],m,F=[])]
    prefix=query('fixture:prefix',5,3,0,'NOEQUAL',[1],m)
    # Actually decode and physically construct the supplied reset prefix; all
    # work paid, and the prefix is ALSO included in the complete fixture report.
    prefix_row=A.decode(prefix,m)
    relation=sorted({(p['source'][-1],p['grammar'][-1]) for p in prefix_row['paths'] if p['accepted']})
    boundary=prefix_row['paths'][0]['replay']['states'][-1][1]
    suffix=query('fixture:suffix',5,3,0,'NOEQUAL',[0,1],m,I=relation,p0=boundary)
    qs.extend([prefix,suffix,query('fixture:invalid',5,3,0,'FREE',[],m,wire=[4]),
               query('fixture:unknownlabel',5,3,0,'FREE',[],m,wire=[99]),
               query('fixture:epsilon_multiq',5,3,0,'STARTZERO',[],m,I=[(0,0),(0,1),(1,1)])])
    custom=query('fixture:supplied_parity_dfa',5,3,0,'FREE',[1,1],m,I=[(0,0),(1,1),(2,0)],F=[0])
    custom['grammar']='PARITY'; custom['dfa']=[[1]*3,[0]*3]
    qs.append(custom)
    return qs,dict(prefix=prefix_row,relation=[list(x) for x in relation],boundary=boundary)

def controls(out):
    out.mkdir(); m=Meter(); qs,entry=fixtures(m); receipts=[]
    def test(name,queries,report,expected,raw=None,allow=False):
        data=m.encode(report) if raw is None else raw
        parsed=None; result=None; parse_error=None
        try: parsed=m.parse(data)
        except (ValueError,UnicodeError) as e: parse_error=type(e).__name__
        if parsed is not None: result=C.consume(parsed,queries,m,allow_incomplete=allow)
        ok=(parse_error is not None if expected=='PARSE_REJECT' else (result['ok']==(expected=='ACCEPT')))
        (out/(name+'.json')).write_bytes(data)
        receipt=dict(name=name,expect=expected,pass_gate=ok,parse_error=parse_error,consumer=result)
        save(out/(name+'.receipt.json'),receipt); receipts.append(receipt)
    base,_,_,_=route(qs,A,m)
    test('lawful_12fixtures',qs,base,'ACCEPT')
    # Separate lawful naming covariance route; actual source words match after
    # changing only rho. No claim of a randomized negative control.
    named=query('naming',5,3,1,'FREE',[0,1],m)
    nr,_,_,_=route([named],B,m); test('lawful_naming',[named],nr,'ACCEPT')
    assert [p['source'] for p in nr['rows'][0]['paths']]==[p['source'] for p in base['rows'][3]['paths']]
    capq=qs[3]; capped,_,_,_=route([capq],A,m,cap=0)
    test('lawful_actual_cap0',[capq],capped,'ACCEPT',allow=True)
    assert capped['status']=='INCOMPLETE' and not capped['rows'][0]['paths']
    # Full baseline for each fault is regenerated, not borrowed uncharged.
    faultnames=('reset_s0','ignore_grammar','ignore_F','ignore_I','epsilon_per_state','invalid_modA',
                'omit_candidate','omit_empty','omit_row','fabricated_unique','wrong_grammar_reset',
                'wrong_p0','inverse_corruption','verdict_corruption','summary_corruption',
                'report_corruption','false_complete','truncated','trailing')
    for fault in faultnames:
        indices={'reset_s0':3,'ignore_grammar':1,'ignore_F':5,'ignore_I':4,'epsilon_per_state':0,
                 'invalid_modA':8,'omit_candidate':3,'omit_empty':0,'omit_row':3,'fabricated_unique':3,
                 'wrong_grammar_reset':7,'wrong_p0':7,'inverse_corruption':3,'verdict_corruption':3,
                 'summary_corruption':3,'report_corruption':3,'false_complete':3,'truncated':3,'trailing':3}
        q=qs[indices[fault]]; selected=[q]; r,_,_,_=route(selected,A,m)
        if fault in ('ignore_grammar','ignore_F','ignore_I','wrong_grammar_reset','wrong_p0','invalid_modA'):
            wrong=copy.deepcopy(q)
            if fault=='ignore_grammar': wrong['grammar']='FREE'; wrong['dfa']=[[0]*3]; wrong['F']=[0]
            if fault=='ignore_F': wrong['F']=[0]
            if fault=='ignore_I': wrong['I']=[[s,0] for s in range(3)]
            if fault=='wrong_grammar_reset': wrong['I']=[[s,0] for s,_ in q['I']]
            if fault=='wrong_p0': wrong['p0']=0
            if fault=='invalid_modA': wrong['wire']=[1]
            row=A.decode(wrong,m); row['query']=q; r=assemble([row],m,expected=1)
        elif fault=='reset_s0':
            for p in r['rows'][0]['paths']:
                z=A.inverse(q,q['wire'],0,m); p['source']=z['source']
                p['replay']=A.forward(q,p['source'],0,m); p['inverse']=A.inverse(q,p['replay']['wire'],0,m)
            r=assemble(r['rows'],m,expected=1)
        elif fault=='epsilon_per_state': r['rows'][0]['candidates']=[dict(source=[],initial=[x]) for x in q['I']]; r=assemble(r['rows'],m,expected=1)
        elif fault in ('omit_candidate','fabricated_unique'):
            r['rows'][0]['candidates']=r['rows'][0]['candidates'][:1]; r=assemble(r['rows'],m,expected=1)
        elif fault in ('omit_empty','omit_row'): r['rows']=[]; r['observer']=[]; r['decision']=[]
        elif fault=='inverse_corruption': r['rows'][0]['paths'][0]['inverse']['source'][0]=99
        elif fault=='verdict_corruption': r['decision'][0]['verdict']='UNIQUE'
        elif fault=='summary_corruption': r['summary']['histogram']={'1':1}
        elif fault=='report_corruption': r['unparsed_claim']='COMPLETE'
        elif fault=='false_complete': r,_,_,_=route(selected,A,m,cap=0); r['status']='COMPLETE'
        data=None; expectation='REJECT'
        if fault=='truncated': data=m.encode(r)[:-5]; expectation='PARSE_REJECT'
        if fault=='trailing': data=m.encode(r)+b'{}'; expectation='PARSE_REJECT'
        test('fault_'+fault,selected,r,expectation,raw=data)
    save(out/'entering_relation.json',entry)
    within={k:m.d[k]<=SMALL[k] for k in CAPS}
    result=dict(utc=utc(),fixtures=len(qs),lawful=3,faults=len(faultnames),controls=[dict(name=r['name'],pass_gate=r['pass_gate'],parse_error=r['parse_error'],physical_failures=None if r['consumer'] is None else r['consumer']['physical_failures']) for r in receipts],meter=m.d,within=within,pass_gate=all(r['pass_gate'] for r in receipts) and all(within.values()))
    save(out/'receipt.json',result); print(blob(result)); assert result['pass_gate'],'CONTROLS_STOP'

def compare(left,right,target):
    # Both full seals must already exist; no constructor or source oracle calls.
    assert (left/'SEALED.json').exists() and (right/'SEALED.json').exists()
    m=Meter(); comparisons=[]
    for name in STREAMS:
        a=(left/(name+'.json')).read_bytes(); b=(right/(name+'.json')).read_bytes()
        # All eight full streams are compared byte for byte. Parsed report and
        # C result additionally receive independent full JSON object comparisons;
        # the other streams were already fully parsed/consumed inside each route.
        if name in ('parsed','consumer'): objects_equal=m.parse(a)==m.parse(b)
        else: m.add(bytes=len(a)+len(b)); objects_equal=None
        comparisons.append(dict(stream=name,equal_bytes=a==b,equal_objects=objects_equal,bytes=len(a),sha256=sha(a)))
    within={k:m.d[k]<=COMPARE[k] for k in CAPS}
    r=dict(utc=utc(),streams=comparisons,meter=m.d,within=within,pass_gate=all(v['equal_bytes'] and v['equal_objects'] is not False for v in comparisons) and all(within.values()))
    save(target,r); print(blob(r)); assert r['pass_gate'],'COMPARISON_STOP'

if __name__=='__main__':
    entry(); task=sys.argv[1]
    if task=='probe':
        signal.signal(signal.SIGTERM,lambda *_:sys.exit(130)); print('PROBE_READY856',flush=True); signal.pause()
    elif task=='oracle': oracle(Path(sys.argv[2]))
    elif task=='controls': controls(Path(sys.argv[2]))
    elif task=='full': full(sys.argv[2],Path(sys.argv[3]),sys.argv[4])
    elif task=='compare': compare(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    else: raise ValueError(task)
