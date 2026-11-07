"""Exact native solver protocol; all calls timed, foreground, serial and reaped."""
from pc1166_model import *
def query(d,rung,ct,n=83,A=27,seconds=600,crib=None,dials=None,fixed_bank=None,injective=True,gauge=True,support=False):
    tokens=[n,A,d['period'],d.get('opening',49),d['mode'],int(rung[1]),int(injective),int(gauge),seconds,len(ct),int(support)]
    tokens+=list(bank(d['bank_recipe'],n,A))
    tokens += [len(dials) if dials is not None else 0]
    if dials is not None:
        for j,k in enumerate(dials):tokens += [j,k]
    tokens += [len(fixed_bank) if fixed_bank is not None else 0]
    if fixed_bank is not None:
        for a,x in enumerate(fixed_bank):tokens += [a,x]
    # Public calibration only: rank frequencies are a branching prior, not truth.
    order=' etaoinshrdlucmfwypvbgkjqxz'
    lm=read(R/'LANGUAGE1166.json') if A==27 and (R/'LANGUAGE1166.json').exists() else {}
    tokens += lm.get('frequencies',[float(27-order.index(ABC[a])) if A==27 else 1. for a in range(A)])
    for b,row in enumerate(ct):
        tokens += [len(row)]
        for t,g in enumerate(row):tokens += [raw(g,b,t,n,d.get('opening',49)),(crib[b][t] if crib is not None and t<len(crib[b]) else -1)]
    return ' '.join(map(str,tokens))
def verify(d,rung,ct,o,n=83,A=27,injective=True):
    if o['status']!='SAT':return
    assert legal_key(d,rung,o['key'],n,A,injective),o
    assert literal(d,o['key'],o['plaintext'],n,A)==ct
    assert encode(d,o['key'],o['plaintext'],n,A)==ct
    if rung=='R2':
        c=o['key']['bank'][0];o['key']=dict(bank=[(x-c)%n for x in o['key']['bank']],dials=[(x+c)%n for x in o['key']['dials']]);assert literal(d,o['key'],o['plaintext'],n,A)==ct
    o['literal_reencrypts']=True;o['legal_bank']=True

def batch(queries,tag,cap):
    inp=G/f'inputs/{tag}.native';out=G/f'outputs/{tag}.native.log';inp.write_text(str(len(queries))+'\n'+'\n'.join(q for q,_ in queries)+'\n');c=child([str(G/'solver')],cap,out,inp)
    lines=out.read_text().splitlines();rows=[]
    for line in lines:
        if line.startswith('{'):rows.append(json.loads(line))
    for o,(_,args) in zip(rows,queries):verify(**args,o=o)
    while len(rows)<len(queries):rows.append(dict(status='CAPPED' if c['outer_capped'] else 'ERROR',reason='Ownednativechilddidnotreturn',returncode=c['returncode']))
    return rows,c

def native(d,rung,ct,tag,seconds=600,**kw):
    q=query(d,rung,ct,seconds=seconds,**kw);args=dict(d=d,rung=rung,ct=ct,n=kw.get('n',83),A=kw.get('A',27),injective=kw.get('injective',True));rows,c=batch([(q,args)],tag,seconds+2);o=rows[0];o['call']=c;return o
