"""Independent direct-state oracle for the cited five 25-cell operations."""
from __future__ import annotations
import json, random
from pathlib import Path

SEED=2026100607
TRACES=256
MESSAGES=8
TRIGRAMS=9

def direct(state, op):
    old=tuple(state); new=list(old)
    if op==0: # pivot: Lua cells 10<-3<-12<-19<-10
        new[9]=old[2]; new[2]=old[11]; new[11]=old[18]; new[18]=old[9]
    elif op==1: # up
        for i in range(1,10): new[15+i]=old[i-1]
        for i in range(2,9):
            new[i-1]=old[8+i-1]; new[8+i-1]=old[16+i-1]
        new[0]=old[16]; new[8]=old[24]
    elif op==2: # right
        new[0]=old[8]
        for i in range(2,10): new[i-1]=old[i-2]
        new[9]=old[15]
        for i in range(11,17): new[i-1]=old[i-2]
        new[16]=old[24]
        for i in range(18,26): new[i-1]=old[i-2]
    elif op==3: # down
        for i in range(1,10):
            new[i-1]=old[25-i]; new[25-i]=old[i-1]
        for i in range(1,4):
            new[9+i]=old[16-i]; new[16-i]=old[9+i]
        new[12]=old[12]
    elif op==4: # left
        for i in range(1,9): new[i-1]=old[i]
        new[8]=old[0]
        for i in range(10,16): new[i-1]=old[i]
        new[15]=old[9]
        for i in range(17,25): new[i-1]=old[i]
        new[24]=old[16]
    else: raise ValueError(op)
    return tuple(new)

def taps(count):
    return tuple(18 if i%3==1 else 2 for i in range(count))

def direct_trace(initial, trigrams):
    state=tuple(initial); out=[]
    for i, tri in enumerate(trigrams):
        for op in tri: state=direct(state,op)
        out.append(state[18 if i%3==1 else 2])
    return tuple(out)

def index_oracle(trigrams):
    origins=tuple(range(25)); out=[]
    for i,tri in enumerate(trigrams):
        for op in tri: origins=direct(origins,op)
        out.append(origins[18 if i%3==1 else 2])
    return tuple(out)

def run():
    rng=random.Random(SEED); opcheck=[]; traces=0; msg_count=0
    base=tuple(range(25))
    for op in range(5):
        for _ in range(8):
            state=tuple(rng.sample(range(1000),25)); got=direct(state,op)
            if sorted(got)!=sorted(state): raise AssertionError(f'op {op} not bijective')
            # State-specific and identity-state direct results must share the same index permutation.
            if tuple(state.index(v) for v in got)!=direct(base,op): raise AssertionError('state-dependent permutation')
        opcheck.append({'operation':op,'random_unique_states':8,'bijection_and_state_independence':True})
    taps9=taps(9)
    if taps9!=(2,18,2,2,18,2,2,18,2): raise AssertionError('wrong one-based ordinal tap schedule')
    for _ in range(TRACES):
        initial=tuple(rng.sample(range(0x10000,0x20000),25))
        other=tuple(rng.sample(range(0x20000,0x30000),25))
        for _m in range(MESSAGES):
            tris=[tuple(rng.randrange(5) for _ in range(3)) for _ in range(TRIGRAMS)]
            ix=index_oracle(tris)
            a=direct_trace(initial,tris); b=direct_trace(other,tris)
            if a!=tuple(initial[j] for j in ix) or b!=tuple(other[j] for j in ix): raise AssertionError('direct-state/index oracle mismatch')
            for i in range(len(ix)):
                for j in range(i):
                    if (a[i]==a[j]) != (ix[i]==ix[j]): raise AssertionError('distinct-state equality pattern mismatch')
            traces+=1; msg_count+=1
    # Duplicate contents deliberately defeat the converse equality=>same-cell implication.
    duplicate=('x',)*25
    duplicate_demo=direct_trace(duplicate,[(0,1,2),(3,4,0)])
    return {'status':'PASS_INDEPENDENT_DIRECT_STATE_CONTROLS','seed':SEED,'per_operation':opcheck,
            'trace_count':traces,'messages':msg_count,'trigrams_per_message':TRIGRAMS,
            'tap_sequence_zero_based':list(taps(9)),'ordinal_convention':'one-based ordinal i; offset=(i-1)*3; tap Lua slot19 iff (i-1)%3==1 else slot3',
            'identity_reduction':'For each fixed action stream, composition is a permutation P on cell indices independent of contents; every initial 25-tuple emits initial[P[tap_i]].',
            'distinct_initial_state':'Injective codebook: output equality iff source-cell index equality, and output symbols uniquely name cells.',
            'separate_reset_scope':'If each message has its own arbitrary initial permutation, each message gets its own stationary injective codebook; do not join codebooks across messages unless a common reset is an explicit premise.',
            'duplicate_state_counterexample':'All-equal reset contents erase address distinction; distinctness is required for symbol-equality equivalence.',
            'duplicate_demo_output':list(duplicate_demo),'actual_or_private_data_access':False}

if __name__=='__main__':
    result=run(); print(json.dumps(result,ensure_ascii=False))
    (Path(__file__).parent/'independent_controls_result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
