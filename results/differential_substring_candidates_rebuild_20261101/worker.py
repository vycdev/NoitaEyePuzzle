"""Frozen sole scientific worker. Every exit persists a charge receipt in finally."""
import sys,copy,itertools,signal,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import engine_a as A
import engine_b as B
import consumer_c as C
entry()
SCHEDULE=load(ROOT/'schedule.json')
OBS=dict(occ=0,rows=0,paths=0,events=0,bytes=0,nodes=0)
def nodes(x):
    if isinstance(x,dict): return 1+sum(nodes(v) for v in x.values())
    if isinstance(x,list): return 1+sum(nodes(v) for v in x)
    return 1
def write(p,x):
    data=blob(x).encode(); OBS['bytes']+=len(data); OBS['nodes']+=nodes(x); Path(p).write_bytes(data)
def manufacture(N,a,name,g,b,ident,engine=A,law='DIFF',p0=0,I=None,F=None):
    q=query(N,a,name,g,[],p0,I,F,ident)
    reg=0; source=[]
    for digit in b: reg=(reg+digit)%a; source.append(reg)
    ph=engine.physical(q,source,0,law); q['wire']=ph['wire'][:]
    seed=dict(source=source,physical=ph,inverse=engine.inverse(q,ph,0))
    return q,seed

def fixtures(engine=A,name=0):
    bank=[('epsilon','FREE',[]),('nozero','NOZERO',[0,1,1]),('unique','STARTZERO',[1,0]),('ambiguous','FREE',[0,1]),('emptyI','FREE',[1]),('emptyF','FREE',[]),('prefix','NOEQUAL',[1])]
    pairs=[]
    for ident,g,b in bank:
        pairs.append(manufacture(5,3,name,g,b,ident,engine,I=[] if ident=='emptyI' else None,F=[] if ident=='emptyF' else None))
    prefix=pairs[-1][0]; accepted=[p for p in engine.solve(prefix) if p['accept']]
    # Actually decoded and physically replayed prefix, then carry BOTH states.
    relation=sorted({(p['physical']['states'][-1][0],p['grammar'][-1]) for p in accepted})
    boundary=accepted[0]['physical']['states'][-1][1]
    pairs.append(manufacture(5,3,name,'NOEQUAL',[0,1],'suffix',engine,p0=boundary,I=list(map(list,relation))))
    q,seed=manufacture(5,3,name,'FREE',[],'invalid_digit',engine); q['wire']=[q['rho'][4]]; seed['input_edit']='invalid carrier digit 3'; pairs.append((q,seed))
    q,seed=manufacture(5,3,name,'FREE',[],'invalid_label',engine); q['wire']=[99]; seed['input_edit']='unknown label 99'; pairs.append((q,seed))
    pairs.append(manufacture(5,3,name,'STARTZERO',[],'multi_epsilon',engine,I=[[0,0],[0,1],[1,1]]))
    q,seed=manufacture(5,3,name,'FREE',[1,1],'parity',engine,I=[[0,0],[1,1],[2,0]],F=[0]); q['dfa']=[[1]*3,[0]*3]; pairs.append((q,seed))
    assert len(pairs)==12
    # Prefix construction above is separately charged, not a free historical fixture.
    OBS['occ']+=9
    return pairs

def route(pairs,engine=A,law='DIFF',fault=None):
    rows=[]
    targets=dict(reset_s0='ambiguous',ignore_grammar='nozero',ignore_F='emptyF',ignore_I='emptyI',invalid_mod='invalid_digit',grammar_reset='suffix',wrong_predecessor='ambiguous')
    for q,seed in pairs:
        selected=fault if targets.get(fault)==q['id'] else None
        paths=engine.solve(q,law,selected,cap=0 if fault=='cap0' else None)
        groups=group(paths)
        if fault=='reset_s0' and q['id']=='ambiguous':
            # Explicit deliberately stale semantic join, preserved faithfully.
            groups=group(engine.solve(q)); OBS['occ']+=3*len(q['I'])
        rows.append(dict(query=q,construction=seed,paths=paths,groups=groups))
    if fault=='epsilon_per_entry':
        r=next(r for r in rows if r['query']['id']=='multi_epsilon')
        r['groups']=[dict(word=[],paths=[j]) for j,p in enumerate(r['paths']) if p['accept']]
    if fault=='missing_candidate':
        r=next(r for r in rows if r['query']['id']=='ambiguous'); r['groups'][0]['paths']=[]
    if fault=='missing_empty': rows=[r for r in rows if r['query']['id']!='nozero']
    if fault=='missing_row': rows=rows[:-1]
    if fault=='inverse_corruption':
        r=next(r for r in rows if r['query']['id']=='ambiguous'); r['paths'][0]['inverse']['source'][0]=(r['paths'][0]['inverse']['source'][0]+1)%3
    report=assembly(rows,complete=fault!='cap0',cap=0 if fault=='cap0' else None)
    if fault=='fabricated_unique':
        r=next(r for r in rows if r['query']['id']=='ambiguous'); r['observer'].update(kind='UNIQUE',distinct_sources=1,certificate=[0]); r['decision']='UNIQUE'
    if fault=='verdict': report['rows'][0]['decision']='NONE'
    if fault=='summary': report['summary']['distinct_sources']+=1
    if fault=='report': report['protocol']='859-DIFF-false'
    if fault=='false_complete':
        # Genuine cap exhaustion produced all rows but no candidate paths.
        report=route(pairs,engine,fault='cap0'); report['complete']=True
        for r in report['rows']: r['decision']=r['observer']['kind']
    return report

def consume(report,pairs):
    data=blob(report).encode(); OBS['bytes']+=2*len(data); OBS['nodes']+=2*nodes(report)
    parsed=parse(data)
    result=C.check(parsed,[q for q,s in pairs],[s for q,s in pairs])
    P=sum(len(r['paths']) for r in report['rows']); W=sum(len(p['source']) for r in report['rows'] for p in r['paths'])
    EP=c['expected_paths']
    OBS['occ']+=3*P+3*EP+4*len(pairs); OBS['rows']+=len(pairs); OBS['paths']+=P; OBS['events']+=W
    return parsed,result

FAULTS=['reset_s0','ignore_grammar','ignore_F','ignore_I','epsilon_per_entry','invalid_mod','missing_candidate','missing_empty','missing_row','fabricated_unique','grammar_reset','wrong_predecessor','inverse_corruption','verdict','summary','report','false_complete','truncation','trailing_JSON']
DETECTORS={
 'reset_s0':['candidate_source','physical_entry','groups'], 'ignore_grammar':['candidate_accept','groups'], 'ignore_F':['candidate_accept','groups'], 'ignore_I':['path_count','extra_path'],
 'epsilon_per_entry':['groups'], 'invalid_mod':['path_count','extra_path','replay_wire'], 'missing_candidate':['groups'], 'missing_empty':['rows','query'], 'missing_row':['rows','missing_row'],
 'fabricated_unique':['observer','verdict'], 'grammar_reset':['candidate_grammar','candidate_accept'], 'wrong_predecessor':['physical_entry','replay_wire'], 'inverse_corruption':['inverse_field'],
 'verdict':['verdict'],'summary':['summary'],'report':['report'],'false_complete':['completion','missing_path']}
def controls(out):
    records=[]
    for title,eng,name,cap in [('lawful',A,0,False),('renamed_B',B,1,False),('genuine_cap0',A,0,True)]:
        pairs=fixtures(eng,name); report=route(pairs,eng,fault='cap0' if cap else None); parsed,c=consume(report,pairs)
        write(out/(title+'.json'),report); record=dict(name=title,C=c,pass_gate=c['pass_gate'] and c['rows_visited']==12 and (report['complete']!=cap)); records.append(record)
        write(out/'progress.json',records); assert record['pass_gate'],record
    for fault in FAULTS:
        pairs=fixtures(); report=route(pairs,fault=fault); raw=blob(report).encode()
        if fault=='truncation': raw=raw[:-4]
        if fault=='trailing_JSON': raw+=b'{}'
        (out/(fault+'.json')).write_bytes(raw); OBS['bytes']+=len(raw)
        if fault in ('truncation','trailing_JSON'):
            rejected=False
            try: parse(raw)
            except (ValueError,UnicodeError): rejected=True
            record=dict(name=fault,parser_only=True,pass_gate=rejected)
        else:
            parsed,c=consume(report,pairs)
            record=dict(name=fault,parser_only=False,C=c,expected_detectors=DETECTORS[fault],pass_gate=(not c['pass_gate'] and c['rows_visited']==12 and all(c['errors'].get(k,0)>0 for k in DETECTORS[fault])))
        records.append(record); write(out/'progress.json',records); assert record['pass_gate'],record
    write(out/'controls.json',records)

def oracle(out):
    # Independent physical equations and direct predicates; no A/B/C call.
    tables={}; enumerated=[]
    for name in range(2):
        rho=[p if name==0 else (p*p*p+7)%5 for p in range(5)]
        for grammar in ('FREE','NOZERO','NOEQUAL','STARTZERO'):
            mapping={}
            for word in words(3,3):
                for initial in range(3):
                    pos=0; prev=initial; wire=[]
                    for symbol in word:
                        difference=(symbol-prev)%3; pos=(pos+1+difference)%5; wire.append(rho[pos]); prev=symbol
                    accepted=(grammar=='FREE' or grammar=='NOZERO' and 0 not in word or grammar=='NOEQUAL' and all(x!=y for x,y in zip(word,word[1:])) or grammar=='STARTZERO' and (not word or word[0]==0))
                    enumerated.append(dict(name=name,grammar=grammar,source=word,entry=initial,wire=wire,accept=accepted))
                    if accepted: mapping.setdefault(tuple(wire),set()).add(tuple(word))
            tables[f'{name}/{grammar}']={','.join(map(str,k)):[list(w) for w in sorted(v)] for k,v in mapping.items()}
    assert len(enumerated)==960
    OBS['occ']+=1920; OBS['events']+=2448
    write(out/'tuples.json',enumerated); write(out/'dictionary.json',tables)

def full(out,which,law):
    engine=A if which=='A' else B
    pairs=[manufacture(N,a,name,g,b,ident,engine,law) for N,a,name,g,b,ident in recipes()]
    assert len(pairs)==416
    report=route(pairs,engine,law); parsed,c=consume(report,pairs)
    # All 320 tiny query candidate sets versus fresh ONCE-built dictionary.
    dictionary=load(G/'oracle/dictionary.json'); equality=[]; hist={}; multiplicity={}; certificates=[]; reduce=False
    for r in report['rows']:
        q=r['query']; N,a,name,g,j=q['id'].split('/'); count=len(r['groups']); key=f'{N}/{a}/{name}/{g}'
        hist.setdefault(key,{}); hist[key][str(count)]=hist[key].get(str(count),0)+1
        states=sum(len(gr['paths']) for gr in r['groups']); multiplicity.setdefault(key,{}); multiplicity[key][str(states)]=multiplicity[key].get(str(states),0)+1
        if law=='DIFF':
            if N=='5':
                want=dictionary[f'{name}/{g}'].get(','.join(map(str,q['wire'])),[])
                equality.append(want==[gr['word'] for gr in r['groups']])
            if g=='FREE' and q['wire']: assert count==int(a)
            if g=='NOEQUAL': assert count in ((0,int(a)) if q['wire'] else (1,))
            if g in ('NOZERO','STARTZERO') and q['wire'] and count<int(a): reduce=True
        if count:
            certificates.append(dict(id=q['id'],kind=r['observer']['kind'],distinct=count,states=states,witnesses=[dict(word=gr['word'],paths=gr['paths']) for gr in r['groups'][:2]]))
    lawful=law=='DIFF'
    named_mutant=None
    if not lawful:
        named_mutant=C.verify_declared_mutant(report,law)
        OBS['occ']+=sum(len(r['paths']) for r in report['rows'])+len(pairs)
        assert named_mutant['pass_gate'] and named_mutant['rows_visited']==416,named_mutant
    if lawful: assert len(equality)==320 and all(equality) and reduce and c['pass_gate'],c
    else: assert c['rows_visited']==416 and c['errors'].get('physical_source_law',0)>0 and c['errors'].get('source_inverse',0)>0,c
    streams={
      'query':[dict(input=r['query'],construction=r['construction']) for r in report['rows']],
      'candidate':[dict(paths=[{k:v for k,v in p.items() if k not in ('physical','inverse')} for p in r['paths']],groups=r['groups']) for r in report['rows']],
      'physical':[[dict(physical=p['physical'],inverse=p['inverse']) for p in r['paths']] for r in report['rows']],
      'observer':[r['observer'] for r in report['rows']], 'decision':[r['decision'] for r in report['rows']], 'report':report,'parsed':parsed,'C':c}
    for key,value in streams.items(): write(out/(key+'.json'),value)
    write(out/'histograms.json',dict(distinct_sources=hist,state_multiplicity=multiplicity))
    write(out/'certificates.json',certificates)
    write(out/'study.json',dict(rows=416,tiny_equal=len(equality) if all(equality) else 0,ambiguity_reduction=reduce,C=c,law=law,named_mutant=named_mutant))
    write(out/'seal.json',{k:dict(bytes=(out/(k+'.json')).stat().st_size,sha256=sha((out/(k+'.json')).read_bytes())) for k in streams})

def compare(out,left,right):
    result={}
    for name in ('query','candidate','physical','observer','decision','report','parsed','C'):
        x=(left/(name+'.json')).read_bytes(); y=(right/(name+'.json')).read_bytes(); OBS['bytes']+=len(x)+len(y)
        result[name]=dict(equal=x==y,semantic=parse(x)==parse(y),bytes=len(x)); OBS['nodes']+=nodes(parse(x))+nodes(parse(y))
    write(out/'comparison.json',result); assert all(r['equal'] and r['semantic'] for r in result.values())

if __name__=='__main__':
    task=sys.argv[1]
    if task=='probe':
        signal.signal(signal.SIGTERM,lambda *args:sys.exit(130)); print('PROBE_READY859',flush=True); signal.pause(); sys.exit(1)
    out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=False)
    component='CAT' if task=='full' else task.upper(); allowance=SCHEDULE['components'][component]
    passed=False; error=None
    try:
        if task=='oracle': oracle(out)
        elif task=='controls': controls(out)
        elif task=='full': full(out,sys.argv[3],sys.argv[4])
        elif task=='compare': compare(out,Path(sys.argv[3]),Path(sys.argv[4]))
        else: raise ValueError(task)
        assert OBS['occ']<=allowance['occ'] and OBS['bytes']<=allowance['bytes'] and OBS['nodes']<=allowance['parser'],OBS
        passed=True
    except BaseException as exc:
        error=repr(exc); traceback.print_exc()
    finally:
        # Entire allowance charged, even if local observation is lost or incomplete.
        save(out/'receipt.json',dict(utc=utc(),task=task,pass_gate=passed,error=error,charged=allowance,observed=OBS,failed_stage_full_charge=not passed))
    sys.exit(0 if passed else 1)
