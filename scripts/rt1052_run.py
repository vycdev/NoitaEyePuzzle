"""Search boundary: serialize puzzle ciphertext, permitted cribs and public caps only."""
from rt1052_common import *
from rt1052_physical import accept,decode_legal
import resource
def call(name,p,engine='new',arm=2,enum=False):
    ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl'
    reused=name.startswith('control_') and ip.exists() and op.exists()
    if reused:assert ip.read_text()==encode(p,arm),'sealed control input changed'
    else:
        assert not ip.exists() and not op.exists(),('no retries',name)
        ip.write_text(encode(p,arm))
    model=MODELS/f'A{p["a"]}_order5.bin'
    if engine=='new':args=[str(G/'anneal'),str(model)if p['a']in [27,30]else'-']+(['enum']if enum else[])
    else:args=[str(P1),str(L3/f'results/language_naming_1013_20261104/generated/A{p["a"]}_N{p["n"]}.actions'),str(model)]
    before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
    if not reused:
        with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=p['cap']+25)
    elapsed=time.monotonic()-start;rows=[json.loads(s)for s in op.read_text().splitlines()];witnesses=[r for r in rows if r['type']=='witness'];summary=rows[-1]
    result=dict(name=name,engine=engine,arm=arm,cap=p['cap'],seed=p['seed'],input=pin(ip),output=pin(op),wall_seconds=elapsed,summary=summary,emissions=len(witnesses),witness_times=[w.get('seconds_at_emit')for w in witnesses],sealed_before_grading_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reused_sealed_control_only=reused)
    # This receipt is written before any key/text legality or answer comparison.
    write(G/f'outputs/{name}_seal.json',result)
    for w in witnesses:
        if 'text' not in w:w['text']=decode_legal(w['keyword'],w['q'],p['ct'],p['cr'],p['a'],p['n'])
        assert accept(w['keyword'],w['q'],w['text'],p),('FAILED_CONTROL_EXACT_ACCEPTANCE',name)
    result['independent_reencryptions']=len(witnesses)
    print(name,engine,summary.get('status'),len(witnesses),round(elapsed,3),flush=True)
    return result,witnesses
def grade(result,witnesses,p,answer):
    if not witnesses:return dict(result,exact=False,owner_pass=False,correct=0,total=sum(map(len,p['ct'])),time_to_key=None)
    w=witnesses[0];total=sum(map(len,p['ct']));correct=sum(a==b for aa,bb in zip(w['text'],answer['text'])for a,b in zip(aa,bb))
    assert accept(answer['w'],answer['q'],answer['text'],p)
    # Pair of explicit legal keys re-encrypting the same complete ciphertext is
    # the constructive equivalence certificate; uniqueness is not assumed.
    return dict(result,exact=correct==total,owner_pass=correct>=math.ceil(.98*total),correct=correct,total=total,equivalence_certified=True,exact_nine_body_reencryption=True,time_to_key=w.get('seconds_at_emit'),residuals=[dict(body=j,position=i,planted=a,selected=b)for j,(aa,bb)in enumerate(zip(answer['text'],w['text']))for i,(a,b)in enumerate(zip(aa,bb))if a!=b])
