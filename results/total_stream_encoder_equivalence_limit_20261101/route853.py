"""Full physical -> observer -> decision -> report -> entire parser -> C route."""
import json,hashlib
from pathlib import Path
import decl853 as D
import consumer_c853 as C

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def meter():return {k:0 for k in D.ROUTE}
def store(path,value,mt,raw=False):
    data=(value if raw else canonical(value)+'\n').encode();path.write_bytes(data);mt['bytes']+=len(data)
def digest(path,mt):
    b=path.read_bytes();mt['bytes']+=len(b)
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def nodes(x):
    if isinstance(x,dict):return 1+sum(1+nodes(v) for v in x.values())
    if isinstance(x,list):return 1+sum(nodes(v) for v in x)
    return 1

def parse_report(text,mt):
    out=dict(meta={},tables={},physical={},semantic={},decisions={},summary={},parse_errors=[])
    lines=text.splitlines();saw_end=False;mt['bytes']+=len(text.encode())
    if not lines or lines[0]!='TOTAL_STREAM_REPORT_V1':out['parse_errors'].append('header')
    for line_number,line in enumerate(lines[1:],1):
        mt['records']+=1
        try:
            tag,body=line.split(' ',1);value=json.loads(body);nn=nodes(value);mt['nodes']+=nn;mt['labels']+=nn
            if tag=='META':
                if out['meta']:out['parse_errors'].append('duplicate-meta')
                out['meta']=value
            elif tag in ('M','R','O','D'):
                target={'M':'tables','R':'physical','O':'semantic','D':'decisions'}[tag];key=value['id']
                if key in out[target]:out['parse_errors'].append('duplicate:'+target+':'+key)
                out[target][key]=value['value']
            elif tag=='S':
                if out['summary']:out['parse_errors'].append('duplicate-summary')
                out['summary']=value
            elif tag=='END':
                if saw_end or line_number!=len(lines)-1:out['parse_errors'].append('end-placement')
                saw_end=True
                if value!={'rows':len(out['physical'])}:out['parse_errors'].append('end-count')
            else:out['parse_errors'].append('tag:'+tag)
        except (ValueError,KeyError,TypeError):out['parse_errors'].append('line:'+str(line_number))
    if not saw_end or not text.endswith('\n'):out['parse_errors'].append('truncation')
    return out

def create_row(item,engine,mode,mt):
    m=item['model'];t=m['machine'];x=item['source']; row=dict(id=item['id'],canonical=list(x),source=D.named_source(x,m))
    # The interface supplies the named source, then applies inverse naming.
    interface=row['source'];cx=D.named_source(interface,m)
    for side in ('base','program'):
        base=side=='base'
        w,path=engine.forward(cx,t,m['A'],m['N'],mode,base)
        # Received named labels are explicitly converted back for inverse.
        received=D.named_wire(w,m);cw=D.named_wire(received,m)
        dec,choices,ipath=engine.inverse(cw,t,m['A'],m['N'],mode,base)
        rw,rpath=engine.forward(dec,t,m['A'],m['N'],mode,base)
        row[side]=dict(wire=received,decoded=D.named_source(dec,m),choices=[D.named_source(c,m) for c in choices],replay=D.named_wire(rw,m),forward_states=[D.named_state(s,m) for s in path],inverse_states=[D.named_state(s,m) for s in ipath],replay_states=[D.named_state(s,m) for s in rpath])
        mt['constructions']+=3;mt['transitions']+=3*len(x)*(m['A']+1 if engine.__name__.endswith('b853') else 2)
        mt['labels']+=24*len(x)+10;mt['cells']+=sum(len(s['t'])+1 for s in path+ipath+rpath)
    mt['records']+=1
    return row

def observer(row,m,engine,mt):
    eb,ew,latches,d=engine.observe(row,m);expected=[D.named_wire(eb,m),D.named_wire(ew,m)]
    issues=[]
    for side,w in zip(('base','program'),expected):
        part=row[side]
        if part['wire']!=w:issues.append(side+'-rule-wire')
        if part['decoded']!=row['source']:issues.append(side+'-inverse-source')
        if part['choices']!=[[a] for a in row['source']]:issues.append(side+'-inverse-injection')
        if part['replay']!=part['wire']:issues.append(side+'-replay')
        if any(a==b for a,b in zip(part['wire'],part['wire'][1:])):issues.append(side+'-double')
    actual=[s['l'] for s in row['program']['forward_states'][1:]]
    if actual!=latches:issues.append('latch-timing')
    mt['records']+=1;mt['pairs']+=1;mt['labels']+=20*len(row['canonical'])+10
    return dict(difference=row['base']['wire']!=row['program']['wire'],empty=not row['canonical'],physical_ok=not issues,issues=issues)

PAID=dict(memory='unbounded tape',finite_state=False,framing='external length/reset',names='supplied covariance',cost='abstract tape step')

def run(directory,which='a',mode='law',controls=False,fault=None,status='COMPLETE'):
    directory=Path(directory)
    if directory.exists():raise RuntimeError('output storage must be absent: '+str(directory))
    directory.mkdir(parents=True)
    engine=__import__('engine_'+which+'853');mt=meter()
    recipe=D.control_recipe() if controls else D.recipe()
    if controls=='prefix':recipe=[r for r in recipe if r['model']['id']=='H4-control' and len(r['source'])<4]
    mt['constructions']+=200 # Pays both recipe inventories and both finite table expansions, including C.
    ms={i['model']['id']:i['model'] for i in recipe}
    physical={i['id']:create_row(i,engine,mode,mt) for i in recipe}
    semantic={i['id']:observer(physical[i['id']],i['model'],engine,mt) for i in recipe}
    decisions={}
    proof_budget=0 if status=='INCOMPLETE' else len(ms)
    for key,m in ms.items():
        if proof_budget==0:decisions[key]=dict(verdict='INCOMPLETE',halt=None,proof='zero proof-step budget')
        else:decisions[key]=engine.classify(m['machine']);proof_budget-=1
    summary=dict(rows=len(recipe),models=len(ms),epsilon=sum(v['empty'] for v in semantic.values()),differences=sum(v['difference'] for v in semantic.values()),status=status)
    mt['pairs']+=2*len(recipe);mt['records']+=2*len(recipe)+len(ms)
    metadata=dict(status=status,paid=PAID,alphabet='supplied canonical integers',initial_halt='latch true at reset',timing='step then transform then emit then p=c')
    # All faults are declared, local control mutations before the full renderer.
    if fault=='free-memory':metadata['paid']=dict(PAID,memory='free',finite_state=True)
    if fault=='prefix-equivalent':
        for k in decisions:
            if 'H4' in k:decisions[k]=dict(decisions[k],verdict='EQUIVALENT')
    if fault=='omit-machine':ms.pop(next(iter(ms)))
    if fault=='omit-unreachable':
        key=next(iter(ms));ms=dict(ms);ms[key]=json.loads(canonical(ms[key]));ms[key]['machine']['table'][0].pop()
    if fault=='omit-empty':
        key=next(k for k,v in physical.items() if not v['canonical']);physical.pop(key);semantic.pop(key)
    if fault=='verdict':decisions[next(iter(decisions))]=dict(verdict='EQUIVALENT',halt=None,proof='prefix only')
    report=['TOTAL_STREAM_REPORT_V1','META '+canonical(metadata)]
    streams=[('tables.jsonl','M',ms),('physical.jsonl','R',physical),('semantic.jsonl','O',semantic),('decisions.jsonl','D',decisions)]
    for filename,tag,records in streams:
        lines=[]
        for key,v in records.items():
            value=dict(id=key,value=v);line=canonical(value);lines.append(line);report.append(tag+' '+line);mt['records']+=1
        store(directory/filename,'\n'.join(lines)+'\n',mt,True)
    report += ['S '+canonical(summary),'END '+canonical(dict(rows=len(physical)))]
    text='\n'.join(report)+'\n'
    if fault=='report-corruption':text=text.replace('"physical_ok":true','"physical_ok":false',1)
    if fault=='truncation':text=text[:-20]
    store(directory/'report.txt',text,mt,True)
    parsed=parse_report(text,mt);store(directory/'parsed.json',parsed,mt)
    wanted=C.inputs(controls)
    result=C.consume(parsed,wanted,status,mt);store(directory/'consumer.json',result,mt)
    streams={p.name:digest(p,mt) for p in sorted(directory.iterdir()) if p.is_file()}
    for k,v in mt.items():
        if v>(D.CONTROL if controls else D.ROUTE)[k]:raise RuntimeError(f'component {k} {v} exceeds envelope')
    seal=dict(streams=streams,meter=mt,consumer={k:v for k,v in result.items() if k!='errors'},summary=summary,observer_issues=sum(len(v['issues']) for v in semantic.values()),issue_counts={s:sum(s in v['issues'] for v in semantic.values()) for s in sorted({s for v in semantic.values() for s in v['issues']})})
    (directory/'SEAL.json').write_text(canonical(seal)+'\n')
    return seal
