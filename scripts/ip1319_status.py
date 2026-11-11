"""Read only our own small receipts; never print puzzle plaintext."""
import datetime as dt,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];r=root/'results/idprior_1319_20261111';g=root/'generated/ip1319'
events=[json.loads(v) for v in (r/'CHILDREN.jsonl').read_text().splitlines()];active={}
for e in events:
    if e['event']=='launch':active[e['pid']]=e
    else:active.pop(e['pid'],None)
rows=[]
for e in active.values():
    if not e['tag'].startswith('call_'):continue
    tag=e['tag'][5:];log=g/'outputs'/f'{tag}.native.log';lines=log.read_text().splitlines() if log.exists() else []
    prior=g/'outputs'/f'{tag}.prior.json';pr=json.loads(prior.read_text()) if prior.exists() else None
    warm=g/'outputs'/f'{tag}.warm';start=None
    if warm.exists() and pr is not None:
        v=list(map(int,warm.read_text().split()));start=sum(v[43+j*43:43+(j+1)*43]==list(range(43)) for j in range(27))
    native=g/'outputs'/f'{tag}.native_output';endpoint=None
    if native.exists():
        toks=native.read_text().split();n,a=map(int,toks[2:4]);begin=14+n;endpoint=sum(list(map(int,toks[begin+j*n:begin+(j+1)*n]))==list(range(n)) for j in range(a))
    rows.append(dict(tag=tag,cap=e['cap'],start_identities=start,selected_identities=endpoint,prior_penalty=pr['penalty'] if pr else None,last=next((x for x in reversed(lines) if x.startswith('PROGRESS ')),'prefix initialization / prior rounding')))
done=json.loads((r/'DECODE.json').read_text()) if (r/'DECODE.json').exists() else None
if done is not None:done={**{k:v for k,v in done.items() if k!='rows'},'rows':[{k:x[k] for k in ('tag','characters','names','objective_gap','certificate','start')} for x in done['rows']]}
print(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),active=rows,decode=done)))
