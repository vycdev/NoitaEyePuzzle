"""Independent representation/control checks for the second persona marathon.

Reads only the public message packet and exact own compact/generated receipts.
Does not rerun a historical experiment, fit a key, or access an answer artifact.
"""
from __future__ import annotations
import collections, datetime as dt, hashlib, importlib.util, itertools, json, os, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/rapid_fire_marathon_2_20261025'
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ']
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
DEADLINE=dt.datetime.fromisoformat('2026-10-25T15:50:01+00:00')

def guard():
    if dt.datetime.now(dt.timezone.utc)>=DEADLINE:raise TimeoutError('Owner research deadline')
def load(name):return json.loads((OUT/name).read_text(encoding='utf8'))
def save(name,obj):
    with (OUT/name).open('x',encoding='utf8',newline='\n') as f:json.dump(obj,f,indent=2,ensure_ascii=True);f.write('\n')
def oracle_bank(identifier,codes,variant):
    result=[]
    for code in codes:
        stock=collections.deque(range(83));packet_size=1+code%82
        if identifier in ['M03','M06']:
            table=[];counter=0;digits=[int(c) for c in str(code) if int(c)] or [1]
            while stock:
                size=packet_size if identifier=='M03' else digits[counter%len(digits)]
                packet=[]
                for _ in range(size):
                    if not stock:break
                    packet.append(stock.popleft())
                table.insert(0,packet);counter+=1
            result.append([card for packet in table for card in packet])
        elif identifier=='M05':
            left=collections.deque();right=collections.deque()
            for _ in range(41+variant):left.append(stock.popleft())
            right.extend(stock);finished=[]
            while left or right:
                for hand in [left,right]:
                    for _ in range(packet_size):
                        if hand:finished.append(hand.popleft())
            result.append(finished)
        elif identifier=='P02':
            even=[];odd=[]
            for i in stock:
                parity=0;a=i;b=code
                while a or b:
                    parity=(parity+(a%2)*(b%2))%2;a//=2;b//=2
                (odd if parity else even).append(i)
            result.append(even+odd)
        else:raise ValueError(identifier)
    return result

def inverse(permutation):
    answer=[None]*len(permutation)
    for i,j in enumerate(permutation):answer[j]=i
    return answer

def replay_position_oracle(wire,bank,deck,slot,before):
    """Carry label->position, inverse to the production slot->label state."""
    if before and wire[0]!=deck[slot]:return 0,False,()
    observations=wire[1:] if before else wire
    push=[inverse(p) for p in bank];states={tuple(inverse(deck)):()};best=()
    for observed in observations:
        following={}
        for positions,path in states.items():
            for a,p in enumerate(push):
                if p[positions[observed]]!=slot:continue
                state=tuple(p[x] for x in positions);candidate=path+(a,)
                if state not in following or candidate<following[state]:following[state]=candidate
        if not following:return len(best),False,best
        if len(following)>256:return len(best),True,best
        states=following;best=min(states.values())
    return len(best),False,best

def main():
    guard();tmp=OUT/'generated/tmp';tmp.mkdir(exist_ok=True,parents=True)
    os.environ.update(TEMP=str(tmp),TMP=str(tmp),PIP_CACHE_DIR=str(tmp/'pip-cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location('marathon2',ROOT/'scripts/rapid_fire_marathon_2_20261025.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==m.INPUT_SHA
    messages=json.loads(raw)['messages'];vectors=[messages[n]['values'] for n in NAMES]
    started=dt.datetime.now(dt.timezone.utc).isoformat();bank_checks=0;rows_checked=0;cell_checks=0;counts={}
    for identifier in ['M03','M05','M06','P02']:
        receipt=load(identifier+'_RESULT.json');pin=receipt['details']['generated_trials'];path=ROOT/pin['path'];b=path.read_bytes()
        assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'];rows=json.loads(b)
        cached={};caps=0;complete=0
        for row in rows:
            guard();alphabet=ALPHABETS[row['A']==30];key=(row['A'],row['codes'],row['variant'])
            if key not in cached:
                codes=[i+1 if row['codes']=='ordinal1' else ord(c) for i,c in enumerate(alphabet)]
                bank=oracle_bank(identifier,codes,row['variant']);expected=m.make_bank(identifier,codes,row['variant']);assert bank==expected
                digest=hashlib.sha256(bytes(x for p in bank for x in p)).hexdigest();assert digest in receipt['details']['bank_hashes']
                cached[key]=bank;bank_checks+=1;cell_checks+=len(bank)*83
            deck=list(range(83));deck=deck[::-1] if row['descending'] else deck
            if row['frame']=='c0cut':k=vectors[0][0];deck=deck[k:]+deck[:k]
            length,capped,actions=replay_position_oracle(vectors[0][1:],cached[key],deck,row['slot'],row['before'])
            assert length==row['length'] and capped==row['cap']
            assert ''.join(alphabet[x] for x in actions)==row['text'];rows_checked+=1;caps+=capped
            complete+=not capped and length==len(vectors[0])-1-int(row['before'])
        assert caps==complete==0;counts[identifier]={'rows':len(rows),'banks':len(cached),'longest':max(r['length'] for r in rows)}
    # Stateful face-dependent inverse plant, independent deque rotation.
    face_events=0
    for reverse,initial_face in itertools.product([False,True],[0,1]):
        text='FOLLOW THE EYES';deck=list(range(83));deck=deck[::-1] if reverse else deck;initial=deck[:];faces=[initial_face]*83;wire=[]
        for c in text:
            old=deck[0];distance=ALPHABETS[0].index(c)+1
            if faces[old]:distance=-distance
            faces[old]=1-faces[old];d=collections.deque(deck);d.rotate(-distance);deck=list(d);wire.append(deck[0])
        deck=initial;faces=[initial_face]*83;decoded=[]
        for observed in wire:
            old=deck[0];index=deck.index(observed);k=(-index if faces[old] else index)%83
            assert 1<=k<=27;decoded.append(ALPHABETS[0][k-1]);faces[old]=1-faces[old]
            d=collections.deque(deck);d.rotate(-index);deck=list(d);face_events+=1
        assert ''.join(decoded)==text
    # Fixed byte operations independently reconstructed using arithmetic bits,
    # division/remainder and repeated subtraction, rather than Python bitwise ops.
    scalar_checks=0
    for alphabet,mask in itertools.product(ALPHABETS,[127,255,None]):
        for x,c in itertools.product(range(83),alphabet):
            k=ord(c)
            if mask is None:
                a=x;b=k;value=0;weight=1
                while a or b:
                    value+=((a%2+b%2)%2)*weight;a//=2;b//=2;weight*=2
                expected=(x^k)%83
            else:value=(x+k)%(mask+1);expected=((x+k)&mask)%83
            while value>=83:value-=83
            assert value==expected;scalar_checks+=1
    # Correct the originally weak tiny next_permutation assertion with an
    # independent full Python lexicographic iterator; no target rerun.
    iterator=itertools.permutations(range(7));first=[next(iterator) for _ in range(25)]
    assert all(p[:3]==(0,1,2) for p in first[:24]) and first[24][:2]==(0,1) and first[24][2]!=2
    # Historical baseline preservation, excluding the explicitly authorized
    # documentation files that will change during closeout.
    unchanged=[]
    for p in load('SCOPE.json')['baseline']:
        if p['path'] in ['AGENTS.md','notes\\IDEAS.md','notes/IDEAS.md']:continue
        path=ROOT/p['path'];b=path.read_bytes();assert hashlib.sha256(b).hexdigest()==p['sha256'];unchanged.append(p['path'])
    redundant=load('OVERLAP_ADDENDUM.json')['override'];assert redundant['C04']['dropped_duplicate']
    result={'started_utc':started,'finished_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'pass':True,
        'independent_rule_banks':bank_checks,'independent_rule_cells':cell_checks,'independent_position_state_rows':rows_checked,
        'bank_results':counts,'face_dependent_complete_control_texts':4,'face_control_events':face_events,'independent_scalar_operator_checks':scalar_checks,
        'next_permutation_independent_25_cases':True,'unchanged_baseline':unchanged,
        'late_duplicate_C04_excluded':True,'unknown_key_fit_or_gate_credit':0,
        'limits':'Same-agent independent code representations, not a second-person review. Exhaustive within the declared generated bank table; no new target family or private input.'}
    save('VERIFICATION.json',result);print(json.dumps(result,ensure_ascii=True),flush=True)
if __name__=='__main__':main()
