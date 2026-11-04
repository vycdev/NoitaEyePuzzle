"""Recount sealed puzzle calls and re-encrypt keys without using search counters as evidence."""
from rt1023_common import *
from rt1023_run import parse_old
import collections

def parse_ours(p):
    it=iter(Path(p).read_text().split());n,a,m=int(next(it)),int(next(it)),int(next(it))
    cap=float(next(it));limit,en,mode,bands=[int(next(it)) for _ in range(4)]
    domains=[[int(next(it)) for _ in range(int(next(it)))] for _ in range(2)]
    q=[int(next(it)) for _ in range(n)];ct=[];cr=[]
    for j in range(m):
        ll,kk=int(next(it)),int(next(it));ct.append([int(next(it)) for _ in range(ll)]);cr.append([int(next(it)) for _ in range(kk)])
    assert list(it)==[]
    return {'n':n,'a':a,'ct':ct,'cr':cr,'mode':mode,'cap':cap,'domains':domains,'q':q}

def literal_encrypt(n,a,w,q,text):
    """An explicit deck of glyphs; no position-card state from the grader."""
    deck0=[q.index(i) for i in range(n)];rs=readers(n,a);acts=[action(n,a,*w[:2],l) for l in range(a)];out=[]
    for body in text:
        deck=deck0[:];row=[]
        for l in body:
            row.append(deck[rs[l]]);deck=[deck[i] for i in acts[l]]
        out.append(row)
    return out

checkpoint('stage4_recount_start')
calls=[json.loads(l) for l in (GEN/'CALLS1023.jsonl').read_text().splitlines()]
assert len({r['name'] for r in calls})==len(calls)
statuses=collections.Counter();groups=collections.Counter();keys=0;characters=0;root_keywords=0;witness_rows=[]
for call in calls:
    assert sha(call['input']['path'])==call['input']['sha256']
    assert sha(call['output']['path'])==call['output']['sha256']
    rows=[json.loads(l) for l in Path(call['output']['path']).read_text().splitlines()];summary=rows[-1]
    witnesses=[r for r in rows if r['type']=='witness'];assert len(witnesses)==summary['keys']==call['keys']
    d=parse_ours(call['input']['path']);statuses[summary['status']]+=1
    groups['root_diagnostic' if d['mode'] else 'consumer_mode']+=1
    root_keywords+=sum(r['type']=='root' for r in rows)
    for w in witnesses:
        assert w['keyword'][0] in d['domains'][0] and w['keyword'][1] in d['domains'][1]
        pt,enc=physical(d['n'],d['a'],w['keyword'],w['q'],ct=d['ct'])
        assert all(t[:len(c)]==c for t,c in zip(pt,d['cr']))
        assert literal_encrypt(d['n'],d['a'],w['keyword'],w['q'],pt)==d['ct']
        keys+=1;characters+=sum(map(len,pt));witness_rows.append({'call':call['name'],'characters':sum(map(len,pt))})
eye=read(OUT/'CONTRA_MAP1023.json') if (OUT/'CONTRA_MAP1023.json').exists() else None
exposed=read(OUT/'EXPOSED1023.json');fresh=read(OUT/'FRESH1023.json')
negative_keys=sum(bool(r.get('negative_key')) for r in fresh['records'])
for source in [exposed,fresh]:
    for r in source['records']:
        if r.get('grade',{}).get('owner_pass'):
            assert r['grade']['certified'] and r['grade']['reencrypts'] and r['grade']['correct']>=.98*r['grade']['total']
            witness=next(z for z in map(json.loads,Path(r['call']['output']['path']).read_text().splitlines()) if z['type']=='witness')
            assert witness['seconds']<=300
            if source is exposed:
                answer=read(HIST/f"generated/answers/gate_A{r['A']}_p{r['plant']}.json")
                packet=read(HIST/f"generated/inputs/gate_A{r['A']}_p{r['plant']}_plant.json")
            else:
                answer=read(GEN/f"answers/fresh_{r['plant']}.json");packet=read(r['path'])
            decoded=physical(83,r['A'],witness['keyword'],witness['q'],ct=packet['ct'])[0]
            correct=sum(u==v for a,b in zip(decoded,answer['text']) for u,v in zip(a,b))
            assert correct==r['grade']['correct']
if eye:
    assert eye['all']['Eye']['entries']==220 and eye['all']['null']['entries']==120
    assert sum(r['language_evaluations'] for r in eye['all'].values())==0
pins=read(OUT/'PINS1023.json')['files'];pinchecks=[{'path':r['path'],'unchanged':sha(r['path'])==r['sha256']} for r in pins if not r.get('missing')]
assert all(r['unchanged'] for r in pinchecks)
serial_seconds=sum(r['wall_seconds'] for r in calls)
write(OUT/'RECOUNT1023.json',{'status':'PASS','calls':len(calls),'call_groups':dict(groups),'statuses':dict(statuses),'witnesses':keys,'reencrypted_characters':characters,'root_keyword_traces':root_keywords,'serial_call_wall_seconds':serial_seconds,'witness_rows':witness_rows,'historical_pin_checks':pinchecks,'original_witnesses':35,'original_witness_characters':21791,'fresh_passes':fresh['passes'],'exposed_passes':exposed['recoveries'],'negative_keys':negative_keys,'Eye_entries':220 if eye else 0,'null_entries':120 if eye else 0})
checkpoint('stage4_recount_complete',calls=len(calls),witnesses=keys,serial_call_minutes=serial_seconds/60)
