"""Sealed puzzle calls, independent replay, source construction and scoring."""
from af1162_decode import *

def call(script,spec,cap,tag,score=True):
    inp=G/f'inputs/{tag}.json';out=G/f'outputs/{tag}.json'
    write(inp,spec);run=child(script,[inp,out],cap,tag)
    o=read(out) if run['returncode']==0 and out.exists() else dict(status='CAPPED',reason=run['monitor_receipt'].get('reason') or 'CHILD_ERROR')
    # Seal the raw selection before any answer-side comparison or language score.
    sealed=pin(out) if out.exists() else None
    replay=False
    if o.get('status')=='SAT' and script.endswith('decode.py'):
        physical_check(spec,o)
        ct=named_encode(spec['name'],o['key'],o['naming'],o['plaintext'])
        assert ct==spec['ciphertext']
        independent=[[o['naming'][g] for g in row] for row in independent_encode(spec['name'],o['key'],o['plaintext'])]
        assert independent==ct
        replay=True
        if score:
            import af1162_readability as lm
            o['A27_v3']=lm.score(o['plaintext'])
    compact={k:v for k,v in o.items() if k not in ('plaintext','key','naming','coordinates','actions','ciphertext','proof')}
    return dict(result=compact,output=sealed,input=pin(inp),child=run,exact_independent_reencryption=replay)

def load_result(row):
    return read(ROOT/row['output']['path']) if row.get('output') else row['result']

def unrun(reason):return dict(result=dict(status='UNRUN',reason=reason))

def run_source(name,seed,book,tag):
    key=key_draw(name,seed);N=naming_draw(seed)
    held=G/f'answers/{tag}_held.json';write(held,dict(seed=seed,book=book,name=name,key=key,naming=N))
    answer=G/f'answers/{tag}.json'
    spec=dict(name=name,grammar='G_NAT',book=book,key=key,seed=seed,seconds=415,output=str(answer))
    row=call('scripts/af1162_sourcesat.py',spec,420,tag+'_source',score=False)
    if row['result'].get('verdict')!='WITNESS':return dict(status='SOURCE_WALL',source=row,held=pin(held),seed=seed,book=book)
    w=read(answer);assert w['key']==key
    assert encode(name,key,w['plaintext'])==w['ciphertext']==independent_encode(name,key,w['plaintext'])
    rawct=w['ciphertext'];w['ciphertext']=[[N[g] for g in rr] for rr in rawct];w['naming']=N
    write(answer,w)
    ct=w['ciphertext'];row['named_packet']=pin(answer)
    return dict(status='READY',source=row,answer=pin(answer),held=pin(held),seed=seed,book=book)

def null_build(ct,seed,tag,cap=60):
    return call('scripts/af1162_nulls.py',dict(parent=ct,seed=seed),cap,tag,score=False)

def make_spec(name,ct,rung,answer=None,seconds=600,encoding='BITSET'):
    spec=dict(name=name,ciphertext=ct,encoding=encoding,seconds=seconds-2)
    if rung=='N0':spec['naming']=answer['naming'];spec['encoding']='BITSET'
    if rung in ('C24','C12'):
        length=int(rung[1:]);spec['crib']=[row[:length]+[None]*(len(row)-length) for row in answer['plaintext']]
    return spec

def grade(source,row):
    if row['result']['status']!='SAT':return dict(status=row['result']['status'],correct=None,total=1027,success=False)
    truth=read(ROOT/source['answer']['path']);o=load_result(row)
    correct=sum(a==b for a,b in zip(sum(truth['plaintext'],[]),sum(o['plaintext'],[])))
    assert row['exact_independent_reencryption']
    return dict(status='SAT',correct=correct,total=1027,success=correct>=1007,percentage=correct/1027,exact_reencryption=True,residual_equivalence_certified=True,certificate='Returned alternative plaintext and legal key re-encrypt all1027symbols exactly; source witness also independently replays.',plaintext_unique=True if correct==1027 else False)

def summarize(rows):return {s:sum(r['result']['status']==s for r in rows) for s in ('SAT','UNSAT','CAPPED','UNRUN')}
