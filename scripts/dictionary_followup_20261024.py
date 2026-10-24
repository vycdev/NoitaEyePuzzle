"""Bounded completion of the twenty retained keyword-XGAK settings.

Historical scripts/receipts stay immutable. All inputs are explicitly named.
Every setting is a child process with its own absolute deadline and timeout.
"""
from __future__ import annotations
import argparse, ctypes, hashlib, heapq, json, os, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/dictionary_key_sweep_20261024'
GEN = OUT / 'generated'
OLD = ROOT / 'results/dictionary_key_sweep_20261023'
DEADLINE = datetime(2026, 10, 24, 9, 34, 14, tzinfo=timezone.utc).timestamp()
# Leave fifteen minutes for final inspection, documentation and delivery.
COMPUTE_END = DEADLINE - 900

def utc(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name, value):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf8')
def load(name): return json.loads((OLD / name).read_bytes())
def guard():
    if time.time() >= COMPUTE_END: raise TimeoutError('Absolute research cutoff reached')

def selected():
    ids = load('SWEEP_TOTALS.json')['primary_menu_unvisited']
    configs = {c['id']: c for c in load('generated/CONFIGS.json')}
    assert len(ids) == 20
    return [configs[i] for i in ids]

def modules():
    import dictionary_key_sweep as base
    import dictionary_cipher_core as core
    base.setup()
    return base, core, core.np

# Imported lazily by the parent too; only the named public dependency directory.
sys.path.insert(0, str(OLD / 'generated/deps'))
from numba import njit
import numpy as np
import dictionary_cipher_core as core

@njit(cache=True)
def score(key, cfg, wires, lens, previous, models):
    """Exact old op2 score; memoize immutable Q_rank across message resets."""
    k = core.alphakey(key) if cfg[7] == 1 else key
    A = core.alphabet(cfg[6], key, cfg[7])
    D0 = core.derive(k, cfg[1])
    rankmap = np.full(83, -1, np.int64)
    for j in range(cfg[6]):
        rankmap[1+j if cfg[2] == 0 else 1+81*j//(cfg[6]-1)] = j
    actions = np.zeros((83, 82), np.int64)
    seen = np.zeros(83, np.int64)
    scores = np.zeros(2, np.float64)
    valid = 0
    for i in range(9):
        D = D0.copy()
        a = b = 30
        halted = False
        for t in range(lens[i]):
            token = -1
            if not halted:
                rank = core.find(D, wires[i,t])
                token = rankmap[rank]
                if token < 0: halted = True
                else:
                    if not seen[rank]:
                        actions[rank] = core.xgak_action(k, rank, cfg[3] == 1)
                        seen[rank] = 1
                    D[0], D[rank] = D[rank], D[0]
                    nxt = np.empty(83, np.int64)
                    nxt[0] = D[0]
                    for j in range(82): nxt[j+1] = D[actions[rank,j]]
                    D = nxt
            if token < 0:
                scores[0] -= 20; scores[1] -= 20; a = b = 30
            else:
                c = A[token]; valid += 1
                scores[0] += models[0,a,b,c]; scores[1] += models[1,a,b,c]
                a, b = b, c
    return max(scores[0], scores[1])/sum(lens), valid, True

@njit(cache=True)
def screen(flat, offsets, cfg, wires, lens, previous, models, target):
    heap = [(-1e101, -1, 0)]; heap.pop()
    above = equal = passing = 0
    for i in range(len(offsets)-1):
        s, v, ok = score(flat[offsets[i]:offsets[i+1]], cfg, wires, lens, previous, models)
        if s > target+1e-10: above += 1
        if abs(s-target) <= 1e-10: equal += 1
        if v == sum(lens): passing += 1
        item = (s, i, v)
        if len(heap) < 200: heapq.heappush(heap, item)
        elif item > heap[0]: heapq.heapreplace(heap, item)
    return heap, above, equal, passing

def synthetic(base, c, key):
    original, texts = base.synthetic(c, key)
    if c['frame'] == 'c0_metadata': return original, texts
    # body16 is explicitly a cold reset. Encrypt its suffix from that reset,
    # rather than accidentally decoding a carried full-message state cold.
    engine = base.old.Engine(base.cfgkey(c, key))
    messages = {}
    for name, text in zip(original, texts):
        body = text[15:]
        wire = engine.crypt([engine.A.index(x) for x in body], False, 0)
        messages[name] = [0]*16 + wire
        assert len(messages[name]) == len(original[name])
    return messages, texts

def control():
    guard()
    base, _, _ = modules()
    models = np.load(OLD/'generated/ngrams.npy')
    rng = np.random.default_rng(2026102401)
    comparisons = roundtrips = 0
    for c in selected():
        guard()
        v = np.array(c['vector'], np.int64)
        for word in ['AMBIDEXTROUSLY', 'NOITA', 'KOLMISILM\u00c4', 'A', 'BLACK_HOLE']:
            key = np.array(list(map(ord, word)), np.int64)
            msgs, _ = synthetic(base, c, word)
            wires, lens, prev = base.openings(msgs, c['frame'])
            expected = base.score_one(key, v, wires, lens, prev, models)
            got = score(key, v, wires, lens, prev, models)
            assert abs(expected[0]-got[0]) < 1e-12 and expected[1:] == got[1:]
            assert got[1] == sum(lens)
            comparisons += 1
            randomwire = rng.integers(0,83,(9,30),dtype=np.int64)
            expected = base.score_one(key,v,randomwire,lens,prev,models)
            got = score(key,v,randomwire,lens,prev,models)
            assert abs(expected[0]-got[0]) < 1e-12 and expected[1:] == got[1:]
            comparisons += 1
            engine = base.old.Engine(base.cfgkey(c,word))
            start = 1 if c['frame'] == 'c0_metadata' else 16
            for name, whole in msgs.items():
                tokens = engine.crypt(whole[start:],True,whole[start-1])
                assert engine.crypt(tokens,False,whole[start-1]) == whole[start:]
                roundtrips += 1
    save('PORT_CONTROLS.json',dict(utc=utc(),passed=True,score_validity_comparisons=comparisons,synthetic_full_roundtrips=roundtrips,seed=2026102401,Eye_reads=0,source_sha256=sha(Path(__file__)),change='Only cache immutable per-key/per-rank actions across nine resets. Cipher, alphabet, framing and score unchanged.'))
    print('PASS exact cached scores and full synthetic roundtrips',flush=True)

def chunked(base, keys, cfg, messages, target, label):
    wires,lens,prev = base.openings(messages,cfg['frame'])
    models=np.load(OLD/'generated/ngrams.npy');v=np.array(cfg['vector'],np.int64)
    top=[];above=equal=passing=0;begin=time.time();cpu=time.process_time()
    for lo in range(0,len(keys),25000):
        guard()
        flat,offs=base.pack(keys[lo:lo+25000])
        heap,a,e,p=screen(flat,offs,v,wires,lens,prev,models,target)
        above+=a;equal+=e;passing+=p
        top=heapq.nlargest(200,top+[(s,i+lo,k) for s,i,k in heap])
        save('generated/HEARTBEAT.json',dict(utc=utc(),config=cfg['id'],phase=label,completed=min(lo+25000,len(keys)),total=len(keys),wall_seconds=time.time()-begin,cpu_seconds=time.process_time()-cpu))
    return top,above,equal,passing,time.time()-begin,time.process_time()-cpu

def worker(id):
    guard();base,_,_=modules()
    controls=json.loads((OUT/'PORT_CONTROLS.json').read_bytes())
    assert controls['passed'] and controls['source_sha256']==sha(Path(__file__))
    c=next(c for c in selected() if c['id']==id)
    keypath=OLD/'generated/keys.txt'
    assert sha(keypath)==load('DICTIONARY_PROTOCOL.json')['keys']['sha256']
    assert sha(ROOT/'scripts/dictionary_cipher_core.py')==load('DICTIONARY_PROTOCOL.json')['core_sha256']
    keys=keypath.read_text('utf8').splitlines();assert len(keys)==1255247
    key='AMBIDEXTROUSLY';synthetic_messages,texts=synthetic(base,c,key)
    wires,lens,prev=base.openings(synthetic_messages,c['frame'])
    target,valid,ok=score(np.array(list(map(ord,key)),np.int64),np.array(c['vector'],np.int64),wires,lens,prev,np.load(OLD/'generated/ngrams.npy'))
    assert ok and valid==sum(lens)
    begin=utc();guard()
    top,above,equal,passing,wall,cpu=chunked(base,keys,c,synthetic_messages,target,'calibration')
    cal=dict(config=c,started_utc=begin,finished_utc=utc(),planted_key=key,rank=above+1,tied_score_keys=equal,complete_opening_keys=passing,enumerated_keys=len(keys),wall_seconds=wall,cpu_seconds=cpu,passed=above==0 and equal>0,Eye_reads=0,gate_credit=0,post_marker_lengths=[98,102,117,101,136,123,118,119,113],synthetic_frame='Full original tree for metadata; same lengths/tree suffix encrypted from the declared cold body16 reset otherwise.')
    save('CALIBRATION_'+id+'.json',cal)
    print(json.dumps({k:cal[k] for k in ['rank','tied_score_keys','wall_seconds','cpu_seconds','passed']}),flush=True)
    if not cal['passed']: return
    guard();p=ROOT/base.old.EYE;assert sha(p)==base.old.EYE_SHA
    messages={n:v['values'] for n,v in json.loads(p.read_bytes())['messages'].items()}
    begin=utc();top,_,_,passing,wall,cpu=chunked(base,keys,c,messages,-1e101,'Eye')
    rec=dict(config=id,family='keyword_xgak',started_utc=begin,finished_utc=utc(),nominal_keys=len(keys),supported_keys=len(keys),all_openings_valid_keys=passing,wall_seconds=wall,cpu_seconds=cpu,gate_credit=0)
    entries=[dict(config=id,key=keys[i],key_index=i,score=s,valid_slots=k) for s,i,k in sorted(top,reverse=True)]
    save('generated/TOP_'+id+'.json',dict(receipt=rec,top=entries))
    save('RESULT_'+id+'.json',rec);print(json.dumps(rec),flush=True)

def batch():
    guard();GEN.mkdir(parents=True,exist_ok=True)
    keepawake=False
    if os.name=='nt': keepawake=bool(ctypes.windll.kernel32.SetThreadExecutionState(0x80000001))
    save('PROTOCOL.json',dict(utc=utc(),start_utc='2026-10-24T06:34:14Z',hard_deadline_utc=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(),research_cutoff_utc=datetime.fromtimestamp(COMPUTE_END,timezone.utc).isoformat(),per_setting_timeout_seconds=1100,subprocess_poll_seconds=1,key_list_sha256=sha(OLD/'generated/keys.txt'),keys=1255247,configurations=selected(),selection='Best200 across these twenty settings under unchanged opening-first score; all complete opening hits included. Exact ties by config then spelling.',control='Each setting ranks the original planted AMBIDEXTROUSLY first over the complete primary list before its Eye access. Ties reported as numerical/spelling aliases, no original-key gate credit.',keepawake_request_succeeded=keepawake,script_sha256=sha(Path(__file__)),historical_receipts='read only; all new outputs in this dated directory',input_allowlist=['data/derived/messages.json','results/dictionary_key_sweep_20261023/generated/keys.txt','results/dictionary_key_sweep_20261023/generated/ngrams.npy','results/dictionary_key_sweep_20261023/generated/CONFIGS.json','results/dictionary_key_sweep_20261023/SWEEP_TOTALS.json','results/dictionary_key_sweep_20261023/DICTIONARY_PROTOCOL.json','named historical source files used by card_trick_key_sweep.setup'],original_key_gate_changed=False))
    statuses=[]
    try:
        for id in ['controls']+[c['id'] for c in selected()]:
            guard();begin=time.time();timeout=min(1100,COMPUTE_END-begin)
            print('START',id,utc(),'timeout',timeout,flush=True)
            with (GEN/(id+'.log')).open('w',encoding='utf8') as log:
                proc=subprocess.Popen([sys.executable,str(Path(__file__)),'controls' if id=='controls' else 'worker','--id',id],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    if time.time()>=min(begin+timeout,COMPUTE_END):
                        proc.kill();proc.wait();break
                    time.sleep(1)
            status=dict(config=id,started_utc=datetime.fromtimestamp(begin,timezone.utc).isoformat(),finished_utc=utc(),wall_seconds=time.time()-begin,returncode=proc.returncode,timeout_seconds=timeout)
            statuses.append(status);save('PROCESS_STATUS.json',statuses)
            print('END',json.dumps(status),flush=True)
            if proc.returncode!=0: break
            if id!='controls' and not (OUT/('RESULT_'+id+'.json')).exists(): break
    finally:
        if os.name=='nt': ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['batch','controls','worker']);p.add_argument('--id');a=p.parse_args()
    {'batch':batch,'controls':control,'worker':lambda:worker(a.id)}[a.mode]()
