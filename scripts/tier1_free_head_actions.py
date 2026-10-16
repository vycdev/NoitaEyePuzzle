#!/usr/bin/env python3
"""75: arbitrary head-feedback actions; exact relative graph projection only."""
import argparse
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_free_head_actions_20261016'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {PACK:'d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?']
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [98,102,117,101,136,123,118,119,113]
MASKS = [98,24,24,15,15,15,20,20,20]
EN = 'THESE ARE THE SECRETS OF THE WORLD THE EYES SEE THE LIGHT AND THE DARK THE WORDS ARE HIDDEN IN THE BOOK READ THEM AND REMEMBER THE WAY HOME '
FI = 'T\u00c4M\u00c4 ON MAAILMAN SALAISUUS SILM\u00c4T N\u00c4KEV\u00c4T VALON JA PIMEYDEN SANAT OVAT KIRJASSA LUE NE JA MUISTA TIE KOTIIN '
DEADLINE = datetime(2026,10,16,14,15,tzinfo=timezone.utc)


def sha(raw): return hashlib.sha256(raw).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def save(name, value):
    path=OUT/name; assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def load(path, inputs):
    raw=(ROOT/path).read_bytes(); assert sha(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)})
    return json.loads(raw)


class Differences:
    def __init__(self): self.parent={}; self.weight={}; self.size={}
    def find(self,x):
        if x not in self.parent:
            self.parent[x]=x; self.weight[x]=0; self.size[x]=1
        if self.parent[x]!=x:
            p,w=self.find(self.parent[x]); self.weight[x]=(self.weight[x]+w)%82; self.parent[x]=p
        return self.parent[x],self.weight[x]
    def add(self,x,y,delta):
        rx,px=self.find(x); ry,py=self.find(y); delta%=82
        if rx==ry: return (px-py)%82==delta
        w=(delta-px+py)%82
        if self.size[rx]>self.size[ry]: rx,ry,w=ry,rx,(-w)%82
        self.parent[rx]=ry; self.weight[rx]=w; self.size[ry]+=self.size[rx]
        return True
    def difference(self,x,y):
        rx,px=self.find(x); ry,py=self.find(y)
        return (px-py)%82 if rx==ry else None


def returns(cards):
    previous={}; rows=[]
    for t,a in enumerate(cards,1):
        if a in previous:
            s=previous[a]; assert s<t-1
            rows.append({'s':s,'u':t,'A':a,'previous_head':cards[t-2], 'delta':(a-cards[t-2])%82})
        previous[a]=t
    return rows


def action_gate(text,cards):
    d=Differences(); equations=[]
    for ret in returns(cards):
        left,right=text[ret['u']-1],text[ret['s']]
        row={**ret,'left':left,'right':right}; equations.append(row)
        if not d.add(('L',left),('L',right),ret['delta']):
            return {'status':'INCONSISTENT_ACTION_CYCLE','equations':equations,'conflict':row}
    letters=sorted(set(text))
    for i,a in enumerate(letters):
        for b in letters[:i]:
            if d.difference(('L',a),('L',b))==0:
                return {'status':'FORCED_LETTER_COLLISION','equations':equations,'letters':[a,b]}
    return {'status':'PARTIAL_ACTION_DIFFERENCES','equations':equations,
            'active_letters':len(letters),'components':len({d.find(('L',a))[0] for a in letters})}


def project(streams,source,head,alphabet):
    if any(cards[0]==head for cards in streams): return {'status':'INITIAL_HEAD_REPEAT'}
    d=Differences(); events=[]; slots=[('X',a) for a in range(83) if a!=head]
    for m,cards in enumerate(streams):
        seen={}
        for t,a in enumerate(cards,1):
            node=('R',m,t); events.append(node); prev=head if t==1 else cards[t-2]
            if a in seen: other=('R',m,seen[a]+1); delta=(a-prev)%82
            elif a==head: other=('R',m,1); delta=(head-prev)%82
            else: other=('X',a); delta=(-prev)%82
            if not d.add(node,other,delta): return {'status':'EVENT_CYCLE'}
            seen[a]=t
    for t,ch in enumerate(source,1):
        if not d.add(('R',0,t),('L',ch),0): return {'status':'SOURCE_CYCLE','at_c':t}
    for nodes,label in ((slots,'INITIAL_SLOT_COLLISION'),([('L',ch) for ch in alphabet],'LETTER_COLLISION')):
        seen={}
        for node in nodes:
            value=d.find(node)
            if value in seen: return {'status':label,'nodes':[list(seen[value]),list(node)]}
            seen[value]=node
    counts=defaultdict(set)
    for node in events:
        root,p=d.find(node); counts[root].add(p)
    bound=max(map(len,counts.values()),default=0)
    if bound>len(alphabet): return {'status':'ACTION_SUPPORT_BOUND','required':bound}
    meaning={d.find(('L',ch)):ch for ch in set(source)}
    arrays=[]
    for m,cards in enumerate(streams):
        arrays.append([meaning.get(d.find(('R',m,t))) for t in range(1,len(cards)+1)])
    spans=[]
    for m,array in enumerate(arrays):
        start=None
        for t in range(MASKS[m],len(array)+1):
            ch=array[t] if t<len(array) else None
            if ch is not None and start is None: start=t
            elif ch is None and start is not None:
                spans.append({'message':NAMES[m],'start_c':start+1,'end_c':t,'text':''.join(array[start:t])}); start=None
    return {'status':'CONDITIONAL_PROJECTION_ONLY','head':head,'component_action_bound':bound,
            'arrays':arrays,'spans':spans,'feasibility':'UNKNOWN: free component offsets and action membership not fitted'}


def encode(text,deck,actions):
    deck=list(deck); cards=[]; states=[]
    for ch in text:
        j=1+(deck[0]+actions[ch])%82
        deck[0],deck[j]=deck[j],deck[0]; cards.append(deck[0]); states.append(tuple(deck))
    return cards,states


def inverse_positions(cards,initial,actions,expected):
    deck=list(initial); position={a:i for i,a in enumerate(deck)}; inverse={v:k for k,v in actions.items()}
    output=[]; states=[]
    for a in cards:
        head=deck[0]; j=position[a]; assert j!=0
        r=(j-1-head)%82; assert r in inverse
        output.append(inverse[r]); deck[0],deck[j]=a,head
        position[a],position[head]=0,j; states.append(tuple(deck))
    assert ''.join(output)==expected
    return states


def control_texts(source,alphabet,fi):
    prose=FI if fi else EN
    prose=''.join(ch for ch in prose if ch in alphabet)
    group=source[:15]+''.join(ch for ch in 'SALAINEN' if ch in alphabet)
    texts=[]
    for m,n in enumerate(LENGTHS):
        if m==0: text=source
        else:
            prefix=source[:24] if m in (1,2) else group[:20] if m>=6 else source[:15]
            offset=(m*13)%len(prose); tail=prose[offset:]+prose[:offset]
            text=(prefix+tail*8)[:n]
        assert len(text)==n and set(text)<=set(alphabet); texts.append(text)
    return texts


def prepare():
    assert datetime.now(timezone.utc)<DEADLINE
    inputs=[]; sources=load(PACK,inputs); controls=[]; events=0; good=0; cases=0
    for i,(seed,alphabet,src) in enumerate(zip(range(75300,75304),ALPHABETS,sources[:4],strict=True)):
        rng=random.Random(seed); deck=list(range(83)); rng.shuffle(deck)
        actions=dict(zip(alphabet,rng.sample(range(82),len(alphabet)),strict=True))
        texts=control_texts(src['text'],alphabet,i%2==1); streams=[]; return_count=0
        for text in texts:
            cards,states=encode(text,deck,actions); streams.append(cards)
            assert states==inverse_positions(cards,deck,actions,text)
            assert all(a!=b for a,b in zip([deck[0]]+cards,cards))
            assert encode(text,deck,actions)[0]==cards
            for ret in returns(cards):
                assert (actions[text[ret['u']-1]]-actions[text[ret['s']]])%82==ret['delta']; return_count+=1
            seen={}
            for t,a in enumerate(cards,1):
                prev=deck[0] if t==1 else cards[t-2]
                r=actions[text[t-1]]
                if a not in seen and a!=deck[0]: assert (deck.index(a)-1-r)%82==prev%82
                elif a==deck[0] and a not in seen: assert (r-actions[text[0]])%82==(deck[0]-prev)%82
                seen[a]=t
            events+=len(text)
        gate=action_gate(src['text'],streams[0]); assert gate['status']=='PARTIAL_ACTION_DIFFERENCES'
        hypotheses=[]; truth=None
        for head in range(83):
            result=project(streams,src['text'],head,alphabet); cases+=1
            if head==deck[0]: truth=result
            hypotheses.append(result['status'])
            if result['status']=='CONDITIONAL_PROJECTION_ONLY' and head==deck[0]:
                for m,array in enumerate(result['arrays']):
                    assert all(ch is None or ch==texts[m][t] for t,ch in enumerate(array))
        assert truth['status']=='CONDITIONAL_PROJECTION_ONLY'
        total=sum(len(s['text']) for s in truth['spans']); longest=max((len(s['text']) for s in truth['spans']),default=0)
        useful=total>=24 and longest>=12; good+=useful
        controls.append({'seed':seed,'alphabet':alphabet,'source':src['id'],'true_head':deck[0],
                         'status':'PASS','given_key_events':sum(map(len,texts)),'return_equations':return_count,
                         'source_action_components':gate['components'],'head_status_counts':dict(Counter(hypotheses)),
                         'correct_novel_characters':total,'longest_novel_span':longest,'usefulness_pass':useful})
    status='PASS' if good>=3 else 'STOP_USEFULNESS_GATE'
    generated=OUT/'generated'; generated.mkdir(parents=True,exist_ok=True)
    snapshot=generated/'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
    save('CONTROL.json',{'status':status,'timestamp':now(),'inputs':inputs,'controls':controls,
                         'given_key_state_events':events,'public_head_hypotheses':cases,'usefulness_passes':good,
                         'required_passes':3,'fitted_or_blind_full_key_recovery_credit':0,'Eye_payload_accesses':0})
    save('PREPARE.json',{'status':status,'timestamp':now(),'source_SHA256':sha(Path(__file__).read_bytes()),
                         'actual_source_guesses':24,'actual_cap_seconds':120})
    print((OUT/'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc)<DEADLINE
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['status']=='PASS'
    assert prep['source_SHA256']==sha(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
    inputs=[]; sources=load(PACK,inputs); packet=load(WIRE,inputs)['messages']
    streams=[packet[name]['values'][1:] for name in NAMES]; assert list(map(len,streams))==LENGTHS
    start=time.monotonic(); systems=[]; projected=[]; head_count=0
    for src in sources:
        gate=action_gate(src['text'],streams[0]); row={'source':src['id'],'gate':gate}
        if gate['status']=='PARTIAL_ACTION_DIFFERENCES':
            row['heads']=[]
            for head in range(83):
                result=project(streams,src['text'],head,ALPHABETS[-1]); head_count+=1
                row['heads'].append({k:v for k,v in result.items() if k not in ('arrays','spans')})
                if result['status']=='CONDITIONAL_PROJECTION_ONLY':
                    projected.append({'source':src['id'],**result})
        systems.append(row)
        assert time.monotonic()-start<120
    save('SYSTEMS.json',systems)
    bulk=OUT/'generated/PROJECTIONS.json.gz'; assert not bulk.exists()
    bulk.write_bytes(gzip.compress(json.dumps(projected,ensure_ascii=False).encode(),mtime=0))
    spans=[{'source':p['source'],'head':p['head'],**s} for p in projected for s in p['spans']]
    save('READING_SPANS.json',spans)
    save('RESULT.json',{'status':'NO_COMPATIBLE_SOURCE' if not projected else 'CONDITIONAL_RELAXATIONS_ONLY',
                        'timestamp':now(),'elapsed_seconds':time.monotonic()-start,'inputs':inputs,'sources':len(systems),
                        'source_gate_status_counts':dict(Counter(s['gate']['status'] for s in systems)),
                        'all_initial_decks_and_injective_letter_actions':True,'head_graph_hypotheses':head_count,
                        'conditional_relaxations':len(projected),'reading_spans':len(spans),
                        'full_key_or_plaintext_reencryption_credit':0,'fitted_solver_runs':0,'SIGNAL':False})
    print((OUT/'RESULT.json').read_text(encoding='utf-8'))


def bfs_gate(equations):
    graph=defaultdict(list)
    for eq in equations:
        a,b,delta=eq['left'],eq['right'],eq['delta']
        graph[a].append((b,(-delta)%82)); graph[b].append((a,delta))
    values={}; components={}; cycle=False
    for root in graph:
        if root in values: continue
        values[root]=0; components[root]=root; queue=deque([root])
        while queue:
            x=queue.popleft()
            for y,w in graph[x]:
                want=(values[x]+w)%82
                if y in values:
                    if values[y]!=want: cycle=True
                else: values[y]=want; components[y]=root; queue.append(y)
    collision=any(components[a]==components[b] and values[a]==values[b]
                  for a in values for b in values if a<b)
    return 'INCONSISTENT_ACTION_CYCLE' if cycle else 'FORCED_LETTER_COLLISION' if collision else 'PARTIAL_ACTION_DIFFERENCES'


def check():
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['source_SHA256']==sha(Path(__file__).read_bytes())
    inputs=[]; sources={s['id']:s['text'] for s in load(PACK,inputs)}
    cards=load(WIRE,inputs)['messages']['east1']['values'][1:]
    systems=json.loads((OUT/'SYSTEMS.json').read_bytes()); checked=0
    for system in systems:
        gate=system['gate']; assert gate['status']!='PARTIAL_ACTION_DIFFERENCES','Full-graph survivors require separate receipt inspection'
        text=sources[system['source']]; last={}
        for t,a in enumerate(cards,1):
            if a in last and any(eq['u']==t for eq in gate['equations']):
                eq=next(eq for eq in gate['equations'] if eq['u']==t)
                assert eq=={'s':last[a],'u':t,'A':a,'previous_head':cards[t-2], 'delta':(a-cards[t-2])%82,
                            'left':text[t-1],'right':text[last[a]]}
            last[a]=t
        assert bfs_gate(gate['equations'])==gate['status']; checked+=1
    save('ROOT_CHECK.json',{'status':'PASS','source_SHA256':sha(Path(__file__).read_bytes()),
                            'independent_BFS_source_certificates':checked,'new_key_source_trials':0})
    print((OUT/'ROOT_CHECK.json').read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=('prepare','actual','check'))
    {'prepare':prepare,'actual':actual,'check':check}[parser.parse_args().mode]()
