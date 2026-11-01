"""B: quotient/remainder partitions and rank successor; does not import A."""
from collections import Counter
from domain849 import parameters, relation

def rank_setup(s,meter):
    meter.setup(s['N'])
    return {label:coordinate for coordinate,label in enumerate(s['names'])}

def emit(s,back,i,a,p):
    aa=s['A'][i]
    if a is None or a<0 or a>=aa: return None
    q=back.get(p,-1)
    count=1+(s['N']-1-a)//aa
    rank=((q//aa+1)%count) if q>=0 and q%aa==a else 0
    return s['names'][a+aa*rank]

def construct(s,meter,mutation='lawful'):
    assert mutation=='lawful'
    meter.add(constructed_bodies=1,physical_visits=1)
    meter.event('recipe',len(s['word']))
    if not parameters(s):
        return dict(spec=s,status='IMPOSSIBLE',out=[],states=[],decoded=[[],[]],merged=[],replay=[])
    back=rank_setup(s,meter); output=[]; state=[s['p']]; own=[s['p']]*2
    for voice,letter in s['word']:
        predecessor=own[voice] if s['feedback']=='own' else state[-1]
        label=emit(s,back,voice,letter,predecessor)
        output.append(label);state.append(label);own[voice]=label
        meter.event('constructor');meter.add(transitions=1)
    lists=[]
    for voice in range(2):
        sub=[output[k] for k,event in enumerate(s['word']) if event[0]==voice]
        lists.append([back[c]%s['A'][voice] for c in sub])
        meter.event('inverse',len(sub))
    counters=[iter(lists[0]),iter(lists[1])]; merged=[]; replay=[]; own=[s['p']]*2
    for voice,_ in s['word']:
        letter=next(counters[voice]);merged.append([voice,letter])
        previous=(own[voice] if s['feedback']=='own' else (replay[-1] if replay else s['p']))
        c=emit(s,back,voice,letter,previous);replay.append(c);own[voice]=c
        meter.event('replay');meter.add(transitions=1)
    return dict(spec=s,status='OK',out=output,states=state,decoded=lists,merged=merged,replay=replay)

def observe_body(b,meter):
    s=b['spec'];meter.add(physical_visits=1);e=Counter()
    if not parameters(s):
        e['impossible_record']+=int(b!=dict(spec=s,status='IMPOSSIBLE',out=[],states=[],decoded=[[],[]],merged=[],replay=[]))
        return dict(errors={k:v for k,v in e.items() if v},doubles=0)
    back=rank_setup(s,meter); previous=s['p']; own=[previous]*2; local_index=[0,0]; doubles=0
    e['status']+=int(b['status']!='OK');e['state']+=int(b['states']!=[previous]+b['out'])
    e['length']+=int(len(b['out'])!=len(s['word']))
    for k,(voice,letter) in enumerate(s['word']):
        c=b['out'][k] if k<len(b['out']) else None
        predecessor=own[voice] if s['feedback']=='own' else previous
        e['rule']+=int(c!=emit(s,back,voice,letter,predecessor))
        doubles+=int(c==previous)
        e['double']+=int(c==previous and s['feedback']=='global')
        j=local_index[voice]
        e['source']+=int(j>=len(b['decoded'][voice]) or b['decoded'][voice][j]!=letter)
        e['merged']+=int(k>=len(b['merged']) or b['merged'][k]!=[voice,letter])
        e['replay']+=int(k>=len(b['replay']) or b['replay'][k]!=c)
        previous=c;own[voice]=c;local_index[voice]+=1
        meter.event('observer');meter.add(transitions=1,pair_checks=1,label_charges=4)
    return dict(errors={k:v for k,v in e.items() if v},doubles=doubles)

def observe(r,meter):
    errors=[observe_body(b,meter) for b in r['bodies']]
    rel=relation(r,r['bodies'],meter)
    return dict(ok=not any(x['errors'] for x in errors) and rel,bodies=errors,relation_ok=rel)
