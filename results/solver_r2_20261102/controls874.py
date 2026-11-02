"""Production validation and first-match labels, exercised before main."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study874 import *
from information874 import detector, constraints, model_for

def verdict(rows,unlocks=None,rung=None,errors=None,complete=True):
    if errors:return 'FAILED_CONTROL'
    if not complete:return 'INCOMPLETE'
    u=unlocks or {};r=rung or {}
    if r.get('PEL_pilots',0)==2 and r.get('PEL_fresh',0)>=3 and not any(x['null'] and x['readable'] for x in rows):return 'R2_CLEARS'
    if u.get('PEL',0)>=8 and u.get('PEL',0)>=2*u.get('BASE',0):return 'WALL_MOVED'
    if (u.get('PO',0)>=8 and u.get('PO',0)>=2*u.get('BASE',0)) or (r.get('PO_pilots',0)==2 and r.get('PO_fresh',0)>=3):return 'ORACLE_ONLY'
    return 'WALL_STANDS'
def audit(item):
    p=item['p'];opts=item['options'];errors=[];truth=read(G/'answers'/(p['id']+'.json'))
    if not p.get('outdomain'):
        try:
            PH.legal(truth['key'])
            if [PH.encrypt(truth['key'],b) for b in truth['source']['pt']]!=p['cipher']:errors.append('packet does not match separate FIFO3 encoder')
        except (AssertionError,KeyError):errors.append('illegal source key')
    elif 'K0_key' in truth:
        k=truth['K0_key'];n=p['N'];X=sorted(p['read'])[:14];Y=[x for x in range(n) if x not in p['read']][:13];bad=[]
        for a,u in enumerate(k['actions']):
            t=[(x-1)%n for x in u]
            if any(t[t[x]]!=x for x in range(n)) or any(t[x]!=x for x in range(n) if x not in X+Y) or any(sum(t[x]!=x for x in side)!=6 or any(t[x] not in side for x in side) for side in (X,Y)):bad.append(a)
        if bad:errors.append('out-of-domain source action maps: '+str(bad))
    if item['config'] in ('PE','PEL'):
        expected=p.get('inherited_equalities') if p.get('null') else detector(p['cipher'])['eq']
        if opts['eq']!=expected:errors.append('detected equality provenance mismatch')
    if opts.get('model'):
        split=read(pathlib.Path(opts['model']).with_suffix('.json'))
        if p['source_book'] in split['training_books'] or not split['excluded']:errors.append('source-book leakage')
    return errors
def delay_encrypt(key,body,d):
    n=key['N'];deck=key['D'][:];out=[];q=[];m=mapping(key)
    for a in body:
        out.append(deck[key['read'][(a+sum(x+1 for x in q))%key['A']]])
        old=q.pop(0) if len(q)==d else None
        deck=[deck[((m[old*n+p] if old is not None else p)+1)%n] for p in range(n)];q.append(a)
    return out
def make_null(parent,kind):
    p=copy.deepcopy(parent);p['id']=parent['id']+'_null'+kind;p['null']=kind;p['inherited_equalities']=parent.get('detected',detector(parent['cipher'])['eq']);p['detected']=p['inherited_equalities']
    truth=copy.deepcopy(read(G/'answers'/(parent['id']+'.json')));pt=truth['source']['pt'];r=random.Random(p['solver_seed']+874009)
    if kind=='A':
        edges=[e for e in p['detected'] if pt[e[0]][e[1]]==pt[e[2]][e[3]] and e[3]>=4]
        if not edges:raise RuntimeError('no true equality endpoint for null')
        b,t,c,u=sorted(edges)[-1];pt[c][u]=(pt[c][u]+1)%p['A'];p['broken_equality']=[b,t,c,u]
    else:
        for b in pt:r.shuffle(b)
    truth['source']['source_hash']=digest(pt)
    p['cipher']=[PH.encrypt(truth['key'],b) for b in pt];write(G/'inputs'/(p['id']+'.json'),p);write(G/'answers'/(p['id']+'.json'),truth);return p

def controls():
    clock('controls_before');items=[];cases=[]
    for i in (0,1):
        p=read(G/'inputs'/f'info{i}.json');z=solve(p,'PEL',0,5,tag='control_full_'+str(i));items.append(z);cases.append(('full_key',z,False))
    parent=read(G/'inputs'/'info0.json');truth=read(G/'answers'/(parent['id']+'.json'));pt=truth['source']['pt']
    false=next([0,t,1,u] for t in range(10) for u in range(10) if pt[0][t]!=pt[1][u]);eq=parent['detected']+[false]
    z=solve(parent,'PEL',0,5,tag='control_false_equality',extra=dict(eq=eq));items.append(z);cases.append(('false_equality',z,True))
    z=solve(parent,'PEL',0,5,tag='control_book_leak',extra=dict(model=model_for(parent,leak=True)));items.append(z);cases.append(('book_leak',z,True))
    p=copy.deepcopy(parent);p['id']='control_delay2';p['cipher']=[delay_encrypt(truth['key'],b,2) for b in pt];p['detected']=detector(p['cipher'])['eq'];write(G/'answers'/(p['id']+'.json'),truth)
    z=solve(p,'PEL',0,5);items.append(z);cases.append(('FIFO_off_by_one',z,True))
    # Exact saved K0P actions from the pinned bridge's real key generator,
    # +1 frame / independent read bank / IRREG reader / FIFO3 cell.
    p=copy.deepcopy(parent);p['id']='control_K0';p['outdomain']=True;p['fault_expected']=True
    path=ROOT/'results/k0_arc_bridge_20261102/generated/rehearsal/part0/packets.jsonl'
    with path.open() as f:
        saved=next(q for q in map(json.loads,f) if q['id']=='K0P_D3_IRREG_SB3L' and len(q['key']['read'])==27)
    k=saved['key'];assert k['S']==list(range(1,83))+[0] and k['d']==3 and k['kind']=='IRREG'
    p['D']=k['deck'];p['read']=k['read'];truth=copy.deepcopy(truth);truth['K0_key']=k
    def enc(body):
        D=k['deck'][:];q=[];out=[]
        for a in body:
            out.append(D[k['read'][(a+sum(x+1 for x in q))%27]]);old=q.pop(0) if len(q)==3 else None;action=k['S'] if old is None else k['actions'][old];D=[D[action[x]] for x in range(83)];q.append(a)
        return out
    p['cipher']=[enc(b) for b in pt];p['detected']=detector(p['cipher'])['eq'];write(G/'answers'/(p['id']+'.json'),truth)
    z=solve(p,'PEL',27,20);items.append(z);cases.append(('K0_action_packet',z,True))
    for i in (0,1):
        p=read(G/'inputs'/f'info{i}.json')
        for kind in ('A','B'):
            pn=make_null(p,kind)
            z=solve(pn,'PEL',0,5,tag=pn['id']+'_full');items.append(z);cases.append(('null'+kind+'_full',z,False))
            z=solve(pn,'PEL',2,20,tag=pn['id']+'_k2');items.append(z);cases.append(('null'+kind+'_k2',z,False))
    # Every solver output above exists before this deliberate illegal grading call.
    caught=False
    try:grade(items[0],None)
    except AssertionError:caught=True
    assert caught
    rows=seal_grade(items,'controls_outputs');out=[]
    for (name,item,fault),row in zip(cases,rows):
        errors=audit(item);label=verdict([row],errors=errors)
        assert (label=='FAILED_CONTROL')==fault,(name,label,errors)
        if name=='K0_action_packet':assert not row['pass'] and not row['readable']
        out.append(dict(case=name,expected_fault=fault,errors=errors,label=label,row=row))
    out.append(dict(case='preseal_grade',expected_fault=True,errors=['grading before seal'],label=verdict([],errors=['grading before seal']),caught=caught))
    # Real production propagation deletion: mutate one true image in the tiny
    # packet and compare the resulting full catalogue with the independent set.
    tiny=read(G/'answers'/'tiny0.json');key=tiny['key'];a=0;x,y=key['swaps'][0][0]
    cpp=(D/'solver874.cpp').read_text();needle='if(haslm){string path;'
    cpp=cpp.replace(needle,f'dom[{a}*N+{x}] &= ~bit({y});\n  '+needle)
    mp=G/'delete_legal_mutant.cpp';mp.write_text(cpp);binary=G/'delete_legal_mutant'
    subprocess.run(['clang++','-std=c++17','-O2',str(mp),'-o',str(binary)],check=True,env=os.environ.copy())
    ip=G/'outputs'/'tiny0_P_k1.txt';op=G/'outputs'/'delete_legal_mutant.json';subprocess.run([str(binary),str(ip),str(op)],check=True)
    z=read(op);expected={tuple(t) for t in read(G/'outputs'/'tiny0_P_k1.json')['all_T']};found={tuple(t) for t in z['all_T']};assert expected-found
    error=['propagation deleted legal key'];out.append(dict(case='delete_legal_key',expected_fault=True,errors=error,label=verdict([],errors=error),expected_keys=len(expected),found_keys=len(found),output=filepin(op)))
    write(D/'CONTROLS.json',dict(passed=True,cases=out,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),label_path='verdict() shared with final result',K0_qualification='exact K0P_D3_IRREG_SB3L saved bridge actions/frame/reader, applied to current control plaintext',K0_input=filepin(path)))
    checkpoint('controls_complete',passed=True,cases=len(out))
if __name__=='__main__':controls()
