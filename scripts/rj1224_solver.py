"""Owned serial exact TC2 joint decoder adapter and independent certificate."""
from rj1224_law import *
def copy_tuples(cs):return [[c['i'],c['start'],c['j'],c['other_start'],c['length']] for c in cs]
def verify(packet,key):
    n=packet.get('n',83);a=packet.get('a',27);T=key['T'];q=key['q']
    assert legal(T,n,a,packet.get('radius',2),packet.get('disable_no_double',False))
    pt=decode(packet['ciphertext'],pulls(T,n),q,n,a);assert pt is not None
    assert physical(pt,T,q,n,a)==packet['ciphertext'];assert encode(pt,pulls(T,n),q,n,a)==packet['ciphertext']
    assert key['plaintext']==pt
    assert all(pt[i][s:s+k]==pt[j][t:t+k] for i,s,j,t,k in packet.get('copies',[]))
    if 'fixed_key' in packet:assert T==packet['fixed_key']['T'] and q==packet['fixed_key']['q']
    for b,row in enumerate(packet.get('crib',[])):
        for t,x in enumerate(row):assert x is None or x<0 or pt[b][t]==x
    return pt
def prepare(packet,cs,engine):
    p=dict(packet);p['copies']=copy_tuples(cs)
    if engine=='baseline':return p,None
    n=p.get('n',83)
    try:mm=extract(p['ciphertext'],cs)
    except ValueError:return p,dict(status='UNSAT',reason='PROVED_COPY_WINDOW_NONBIJECTION',keys=[],seconds=0,complete=True)
    audit=closure_audit(cs,mm,list(map(len,p['ciphertext'])),n)
    if audit['status']=='UNSAT':return p,dict(status='UNSAT',reason='PROVED_COPY_CHART_CLOSURE',certificate=audit['certificate'],keys=[],seconds=0,complete=True)
    links=[]
    for c,m in zip(cs,mm):
        for t in range(c['length']):links.append(dict(source=[c['i'],c['start']+t],target=[c['j'],c['other_start']+t],map=m))
    con=constraints(cs,mm,n)
    for s in con['segments']:
        if s['partial_map']:links.append(dict(source=s['source'],target=s['target'],map=s['partial_map']))
    p['transport_links']=links
    return p,None
def call(tag,packet,cs,engine,cap):
    assert engine in ('baseline','joint');clock('call:'+tag);disk('call:'+tag)
    p,early=prepare(packet,cs,engine);p['cap']=max(.1,cap-.8)
    ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag;write(ip,p)
    if early is not None:write(op,early);rec=dict(seconds=0,reason='EXACT_STRUCTURAL_PRECHECK',code=0)
    else:
        rec=run([str(G/engine),str(ip),str(op)],tag,cap)
        if not op.exists():
            progress=read(str(op)+'.progress.json') if Path(str(op)+'.progress.json').exists() else {}
            write(op,dict(status='CAPPED' if rec['reason']=='TIME_LIMIT' else 'ERROR',reason=rec['reason'],keys=[],seconds=rec['seconds'],progress=progress))
    out=read(op)
    write(G/f'outputs/{tag}.seal.json',dict(utc=utc(),input=pin(ip),output=pin(op),before_answer_read=True))
    for k in out['keys']:verify(p,k)
    row=dict(tag=tag,engine=engine,status=out['status'],seconds=out.get('seconds',rec['seconds']),keys=len(out['keys']),input=pin(ip),output=pin(op),resource=rec,progress=out.get('progress',{}))
    dump('CALL_'+tag,row);print(tag,out['status'],round(row['seconds'],3),len(out['keys']),flush=True)
    return out,row
