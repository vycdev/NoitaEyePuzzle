"""C: independent radix recipes, literal-rule checker, finite string-window tape.
No imports from A/B/decl. Fused constraints verify supplied inverse and replay,
without generating extra inverse or replay streams.
"""
def inputs(controls=False):
    ts=[]
    for integer in range(64):
        bits=[(integer>>k)&1 for k in range(5,-1,-1)]
        ins=[]
        for offset in (0,3):
            ins.append([bits[offset],1 if bits[offset+1] else -1,-1 if bits[offset+2] else 0])
        ts.append(dict(id='T'+str(integer).zfill(2),table=[ins],start=0))
    for name,length in [('H2',2),('H4',4)]:
        tab=[]
        for q in range(length):
            to=q+1 if q+1<length else -1
            tab.append([[0,1,to],[0,1,to]])
        ts.append(dict(id=name,table=tab,start=0))
    ts.append(dict(id='PERIOD2',table=[[[0,1,1],[0,1,1]],[[0,-1,0],[0,-1,0]]],start=0))
    ts.append(dict(id='DRIFT2',table=[[[1,1,1],[1,1,1]],[[1,1,0],[1,1,0]]],start=0))
    short=[[]]
    for length in (1,2,3):
        for number in range(2**length):short.append([(number>>j)&1 for j in range(length-1,-1,-1)])
    native=[[],[0],[1],[2],[1,0,0],[0,1,2,2,1,0]]
    if controls:
        select={t['id']:t for t in ts[-4:]}
        initial=dict(select['H2'],id='INITIAL',start=-1)
        ms=[dict(id=name,machine=t,A=2,N=3,name='id') for name,t in [('H2-control',select['H2']),('H4-control',select['H4']),('period-control',select['PERIOD2']),('drift-control',select['DRIFT2']),('initial-control',initial)]]
        rows=[]
        for model in ms:
            for src in [[],[0],[0,0,0],[0,0,0,0]]: rows.append(dict(model=model,source=src,id=model['id']+':'+''.join(str(a) for a in src)))
        named=dict(ms[1],id='transport-control',name='reverse')
        rows += [dict(model=named,source=src,id=named['id']+':'+''.join(str(a) for a in src)) for src in [[],[0],[0,0,0,0],[1,0,1,0]]]
        if controls=='prefix':return [r for r in rows if r['model']['id']=='H4-control' and len(r['source'])<4]
        return rows
    ms=[dict(id=t['id']+'-tiny',machine=t,A=2,N=3,name='id') for t in ts]
    for alpha in [27,30]:
        for t in ts[-4:]:ms.append(dict(id=t['id']+'-'+str(alpha),machine=t,A=alpha,N=83,name='id'))
    return [dict(model=m,source=src,id=m['id']+':'+''.join(str(a) for a in src)) for m in ms for src in (short if m['A']==2 else native)]

def proof(t):
    if t['start']<0:return dict(verdict='DIFFERENT',halt=0,proof='initial halt')
    if len(t['table'])==1:
        instruction=t['table'][0][0]
        # Independent invariant: blank instruction either halts immediately or
        # preserves q0 and marches into an unvisited zero cell, forever.
        halt=instruction[2]<0
        return dict(verdict='DIFFERENT' if halt else 'EQUIVALENT',halt=1 if halt else None,proof='blank halt' if halt else 'fresh blanks')
    if t['id']=='PERIOD2':return dict(verdict='EQUIVALENT',halt=None,proof='two-step cycle')
    if t['id']=='DRIFT2':return dict(verdict='EQUIVALENT',halt=None,proof='right drift')
    return dict(verdict='DIFFERENT',halt=len(t['table']),proof='two-step chain' if len(t['table'])==2 else 'four-step chain')

def expected(source,model,base=False):
    t=model['machine'];control=t['start'];stop=control==-1
    tape='0';origin=0;head=0;last=0;wire=[];path=[]
    def state():
        return dict(q=control,h=head,l=stop,p=last,t=[[origin+k,int(bit)] for k,bit in enumerate(tape) if bit!='0'])
    path.append(state())
    for symbol in source:
        if not base and not stop:
            at=head-origin
            write,move,control=t['table'][control][int(tape[at])]
            tape=tape[:at]+str(write)+tape[at+1:];head+=move
            if head<origin:tape='0'+tape;origin-=1
            elif head==origin+len(tape):tape+='0'
            stop=control==-1
        output_symbol=1-symbol if not base and stop and symbol in (0,1) else symbol
        last=(last+1+output_symbol)%model['N'];wire.append(last);path.append(state())
    return wire,path

def export_source(x,m):return [m['A']-a-1 for a in x] if m['name']!='id' else list(x)
def export_labels(w,m):return [m['N']-c-1 for c in w] if m['name']!='id' else list(w)
def export_state(s,m):
    if m['name']=='id':return s
    return {'q':'HALTED' if s['q']<0 else 'K'+str(len(m['machine']['table'])-1-s['q']),'h':-s['h'],'l':s['l'],'p':m['N']-1-s['p'],'t':sorted([[-c,0] for c,v in s['t']]),'blank':1}

def consume(parsed,expected_rows,status,meter):
    errors=[];checks=0
    def check(ok,key):
        nonlocal checks
        checks+=1
        if not ok:errors.append(key)
    check(parsed['parse_errors']==[], 'entire-parser')
    meta=parsed.get('meta',{})
    check(meta.get('status')==status,'completion')
    check(meta.get('paid')==dict(memory='unbounded tape',finite_state=False,framing='external length/reset',names='supplied covariance',cost='abstract tape step'),'paid-interface')
    check(meta==dict(status=status,paid=dict(memory='unbounded tape',finite_state=False,framing='external length/reset',names='supplied covariance',cost='abstract tape step'),alphabet='supplied canonical integers',initial_halt='latch true at reset',timing='step then transform then emit then p=c'),'entire-metadata')
    ms={r['model']['id']:r['model'] for r in expected_rows}
    supplied=parsed['tables']; check(len(supplied)==len(ms),'machine-count')
    for key,m in ms.items():
        check(supplied.get(key)==m,'table:'+key)
        meter['records']+=1
    got=parsed['physical']; check(len(got)==len(expected_rows),'row-count')
    expected_ids={r['id'] for r in expected_rows}
    check(set(got)==expected_ids,'entire-domain')
    semantic=parsed['semantic'];check(set(semantic)==expected_ids,'observer-domain')
    differing=0;empty=0; inverse_bad=0; wire_bad=0;bad_rows=0;empty_bad=0;divergence={}
    for item in expected_rows:
        before_errors=len(errors)
        rid=item['id'];m=item['model'];src=item['source'];record=got.get(rid,{})
        meter['constructions']+=2;meter['records']+=1;meter['pairs']+=1
        check(record.get('source')==export_source(src,m),'source:'+rid)
        check(record.get('canonical')==src,'canonical:'+rid)
        check(set(record)=={'id','source','canonical','base','program'} and record.get('id')==rid,'record-fields:'+rid)
        wires=[]
        for side in ('base','program'):
            w,states=expected(src,m,side=='base');nw=export_labels(w,m);ns=export_source(src,m)
            part=record.get(side,{})
            check(set(part)=={'wire','decoded','replay','choices','forward_states','inverse_states','replay_states'},'physical-fields:'+rid+side)
            path=[export_state(s,m) for s in states]
            for key,value in [('wire',nw),('decoded',ns),('replay',nw),('choices',[[a] for a in ns]),('forward_states',path),('inverse_states',path),('replay_states',path)]:
                ok=part.get(key)==value;check(ok,side+':'+key+':'+rid)
                if key=='wire' and not ok:wire_bad+=1
                if key in ('decoded','choices') and not ok:inverse_bad+=1
            wires.append(nw)
            meter['transitions']+=len(src);meter['labels']+=16*len(src)+8
            meter['cells']+=sum(len(s['t'])+1 for s in states)*3
        different=wires[0]!=wires[1];differing+=different;empty+=not src
        if different:
            first=next(i for i,(a,b) in enumerate(zip(*wires),1) if a!=b)
            divergence[str(first)]=divergence.get(str(first),0)+1
        # A third, independently written observer expectation.
        obs=semantic.get(rid,{})
        check(obs.get('difference')==different,'observer-difference:'+rid)
        check(obs.get('empty')==(not src),'observer-epsilon:'+rid)
        check(obs.get('physical_ok') is True,'observer-physical:'+rid)
        check(obs.get('issues')==[],'observer-issues:'+rid)
        bad_rows+=len(errors)>before_errors
        empty_bad+=(not src) and len(errors)>before_errors
    ds=parsed['decisions'];check(set(ds)==set(ms),'decision-domain')
    for key,m in ms.items():
        wanted=proof(m['machine'])
        if status=='INCOMPLETE':wanted=dict(verdict='INCOMPLETE',halt=None,proof='zero proof-step budget')
        check(ds.get(key)==wanted,'decision:'+key)
        meter['records']+=1
    summary=parsed.get('summary',{})
    wanted=dict(rows=len(expected_rows),models=len(ms),epsilon=empty,differences=differing,status=status)
    check(summary==wanted,'full-summary')
    return dict(accepted=not errors,checks=checks,error_count=len(errors),errors=errors,rows_checked=len(expected_rows),bad_rows=bad_rows,unchanged_rows=len(expected_rows)-bad_rows,epsilon_bad=empty_bad,wire_violations=wire_bad,inverse_violations=inverse_bad,divergence=divergence,summary_expected=wanted)
