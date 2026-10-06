from __future__ import annotations
import hashlib, json, random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 25061006
TRACE_COUNT = 256
MESSAGES_PER_TRACE = 8
TRIGRAMS_PER_MESSAGE = 9
INITIAL_LITERAL = "abcdefghijklm opqrstuvxyz"

# Each tuple is new[0..24] = old[index]. Direct transcription of Lua's 1-based indices.
PERMS = {
    0: (0,1,11,3,4,5,6,7,8,9,2,10,18,12,13,14,15,17,16,18,19,20,21,22,23),
    1: None,
    2: None,
    3: None,
    4: None,
}

def lua_perms():
    out = {}
    p = list(range(25))
    p[9],p[2],p[11],p[18] = 2,11,18,9
    out[0] = tuple(p)
    p = list(range(25))
    for i in range(1,10): p[15+i] = i-1
    for i in range(2,9):
        p[i-1] = 8+i-1
        p[8+i-1] = 16+i-1
    p[0] = 16; p[8] = 24
    out[1] = tuple(p)
    p = list(range(25))
    p[0]=8
    for i in range(2,10): p[i-1]=i-2
    p[9]=15
    for i in range(11,17): p[i-1]=i-2
    p[16]=24
    for i in range(18,26): p[i-1]=i-2
    out[2] = tuple(p)
    p = list(range(25))
    for i in range(1,10):
        p[i-1]=25-i
        p[25-i]=i-1
    for i in range(1,4):
        p[9+i-1]=17-i-1
        p[17-i-1]=9+i-1
    p[12]=12
    out[3] = tuple(p)
    p = list(range(25))
    for i in range(1,9): p[i-1]=i
    p[8]=0
    for i in range(10,16): p[i-1]=i
    p[15]=9
    for i in range(17,25): p[i-1]=i
    p[24]=16
    out[4] = tuple(p)
    return out

# Correct transcription is constructed procedurally above to make 1-based index formulas auditable.
PERMS = lua_perms()

def apply(state, op):
    perm=PERMS[op]
    return tuple(state[j] for j in perm)

def apply_literal_lua(state, op):
    # Direct, independent 0-based transcription of the Lua cell assignments.
    old=tuple(state); new=list(old)
    if op == 0:
        new[9]=old[2]; new[2]=old[11]; new[11]=old[18]; new[18]=old[9]
    elif op == 1:
        for i in range(1,10): new[15+i]=old[i-1]
        for i in range(2,9):
            new[i-1]=old[8+i-1]; new[8+i-1]=old[16+i-1]
        new[0]=old[16]; new[8]=old[24]
    elif op == 2:
        new[0]=old[8]
        for i in range(2,10): new[i-1]=old[i-2]
        new[9]=old[15]
        for i in range(11,17): new[i-1]=old[i-2]
        new[16]=old[24]
        for i in range(18,26): new[i-1]=old[i-2]
    elif op == 3:
        for i in range(1,10):
            new[i-1]=old[25-i]; new[25-i]=old[i-1]
        for i in range(1,4):
            new[8+i]=old[16-i]; new[16-i]=old[8+i]
        new[12]=old[12]
    elif op == 4:
        for i in range(1,9): new[i-1]=old[i]
        new[8]=old[0]
        for i in range(10,16): new[i-1]=old[i]
        new[15]=old[9]
        for i in range(17,25): new[i-1]=old[i]
        new[24]=old[16]
    else:
        raise ValueError(op)
    return tuple(new)

def emit_array(initial, trigrams):
    state=tuple(initial); out=[]; taps=[]
    for idx, tri in enumerate(trigrams, 1):
        for op in tri:
            state=apply_literal_lua(state,op)
        tap=18 if (idx-1)%3==1 else 2
        taps.append(tap)
        out.append(state[tap])
    return tuple(out),tuple(taps)

def origin_indices(trigrams):
    # Independent form: carry the source-position identity at each current cell.
    origin=list(range(25)); emitted=[]; taps=[]
    for idx,tri in enumerate(trigrams,1):
        for op in tri:
            origin=[origin[j] for j in PERMS[op]]
        tap=18 if (idx-1)%3==1 else 2
        taps.append(tap); emitted.append(origin[tap])
    return tuple(emitted),tuple(taps)

def inverse_perm(perm):
    inv=[None]*25
    for dst,src in enumerate(perm): inv[src]=dst
    return tuple(inv)

def main():
    rng=random.Random(SEED)
    assert len(INITIAL_LITERAL)==25 and len(set(INITIAL_LITERAL))==25
    perm_checks=[]
    for op,p in sorted(PERMS.items()):
        assert sorted(p)==list(range(25))
        inv=inverse_perm(p)
        for _ in range(4):
            state=tuple(rng.sample(range(25),25))
            got=apply(state,op)
            restored=tuple(got[j] for j in inv)
            assert restored==state
        for _ in range(4):
            state=tuple(rng.sample(range(25),25))
            assert apply_literal_lua(state,op)==apply(state,op)
        perm_checks.append({"orientation":op,"permutation":list(p),"inverse_roundtrip_cases":4,"independent_lua_assignment_matches":4})
    # Exact tap schedule for a six-trigram boundary control, then longer full controls.
    six=[(0,1,2),(3,4,0),(1,2,3),(4,0,1),(2,3,4),(0,4,2)]
    expected_taps=(2,18,2,2,18,2)
    literal_out,literal_taps=emit_array(INITIAL_LITERAL,six)
    indices,six_taps=origin_indices(six)
    assert literal_taps==six_taps==expected_taps
    assert literal_out==tuple(INITIAL_LITERAL[i] for i in indices)
    trace_records=[]
    for ti in range(TRACE_COUNT):
        # A distinct synthetic shared 25-symbol assignment from 25 unique symbols.
        alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        initial=tuple(rng.sample(alphabet,25))
        messages=[]
        outputs=[]
        label_streams=[]
        per_message=[]
        for mi in range(MESSAGES_PER_TRACE):
            tris=[tuple(rng.randrange(5) for _ in range(3)) for _ in range(TRIGRAMS_PER_MESSAGE)]
            indices,taps=origin_indices(tris)
            emitted,taps2=emit_array(initial,tris)
            assert taps==taps2
            assert emitted==tuple(initial[i] for i in indices)
            # The same input must use same label stream under any initial state.
            alt=tuple(reversed(initial))
            alt_out,_=emit_array(alt,tris)
            assert alt_out==tuple(alt[i] for i in indices)
            messages.append([list(t) for t in tris]); outputs.append("".join(emitted)); label_streams.append(list(indices))
            per_message.append({"trigram_count":len(tris),"tap_sequence":list(taps),"emitted_label_indices":list(indices)})
        trace_records.append({"trace":ti,"initial_state":list(initial),"messages":messages,"outputs":outputs,"label_streams":label_streams,"checks":per_message})
    result={"status":"PASS_SYNTHETIC_SOURCE_TRANSCRIPTION_CONTROLS","source_url":"https://git.ignore.pl/noita-eyes/commit/?id=2eee005702d1be7e0391399f203cdbd9d7d5a42a","seed":SEED,"per_orientation":perm_checks,"literal_six_trigram":{"input":[list(t) for t in six],"literal_output":"".join(literal_out),"taps_zero_based":list(literal_taps),"independent_origin_indices":list(indices) if False else list(origin_indices(six)[0]),"expected_taps_zero_based":list(expected_taps)},"trace_count":TRACE_COUNT,"messages_per_trace":MESSAGES_PER_TRACE,"trigrams_per_message":TRIGRAMS_PER_MESSAGE,"literal_initializer":INITIAL_LITERAL,"initializer_interpretation":"source specifies a convenient literal reset for its demo; key-vs-example intent is not stated","trace_records":trace_records,"claims":{"all_updates_are_permutations":True,"arbitrary_initial_contents_change_symbols_but_not_emitted_label_indices":True,"shared_distinct_initial_mapping_is_stationary_injective_codebook":True,"no_puzzle_data_read":True}}
    raw=json.dumps(result,indent=2,ensure_ascii=False)+"\n"
    (HERE/"result.json").write_text(raw,encoding="utf-8",newline="\n")
    print(json.dumps({"permutations":len(perm_checks),"traces":TRACE_COUNT,"messages":TRACE_COUNT*MESSAGES_PER_TRACE,"trigrams_per_message":TRIGRAMS_PER_MESSAGE,"literal_taps":list(literal_taps),"status":result["status"]}))

if __name__=="__main__": main()


