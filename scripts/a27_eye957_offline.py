#!/usr/bin/env python3
"""Offline provisioning and one frozen946 shard, engineering evidence only."""
import argparse
import a27_eye957_common as own

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--rule',required=True,choices=['H2','T1','H3','B2'])
    p.add_argument('--root',required=True)
    a=p.parse_args()
    from pathlib import Path
    import shutil,socket,urllib.request,time
    started=time.monotonic()
    base=Path(a.root).resolve()
    assert base.is_relative_to(own.G.resolve()),'OWNED_GENERATED_ONLY'
    for n in ['books','tmp','cache']: (base/n).mkdir(parents=True,exist_ok=True)
    source=own.G/'books'
    cfg0=own.read(own.ROOT/f'results/a27_speed_20261102/GATE_CONFIG_{a.rule}.json')
    names={f'{prefix}{bid}.{suffix}'for bid in cfg0['books']+[11,84]for prefix,suffix in [('pg','txt'),('text','txt'),('seq','npy')]}|{'lm27.npy','lex27.json'}
    for name in sorted(names):
        f=source/name
        if f.is_file(): shutil.copyfile(f,base/'books'/name)
    original_socket=socket.socket
    attempts=[]
    def blocked(*args,**kwargs):
        attempts.append('network_attempt')
        raise RuntimeError('PYTHON_NETWORK_DISABLED')
    class OfflineSocket(original_socket):
        connect=blocked
        connect_ex=blocked
    socket.socket=OfflineSocket
    socket.create_connection=blocked
    socket.getaddrinfo=blocked
    urllib.request.urlopen=blocked
    own.G=base
    from a27_eye957_slot import bootstrap
    common=bootstrap(a.rule,base)
    from a27_speed946_longjob import verify,ensure_runtime,work
    from a27_speed946_native import Engine,words
    from a27_speed946_collect import physical
    from a27_speed946_filler import natural
    rule=a.rule
    verify(rule)
    cfg=own.read(common.R/f'GATE_CONFIG_{rule}.json')
    ensure_runtime(cfg)
    seed=957100000+1000*['H2','T1','H3','B2'].index(rule)
    key=common.sample(27,seed+1)
    plaintext=natural(27,cfg['books'][0],seed)['plaintext']
    ciphertext=physical(plaintext,key,rule)
    labels,stats=Engine().labels(ciphertext,27,rule)
    inp=base/'OFFLINE_INPUT.json'
    own.save(inp,dict(A=27,rule=rule,ciphertext=ciphertext,labels=labels,supplied=None))
    fixed=key['w'][:2]+[-1]*4
    hi=words(27,labels,fixed)
    task=dict(case='OFFLINE_ENGINEERING_ONLY',rule=rule,fixed=fixed,domain=27,input=str(inp),input_sha256=own.sha(inp),lo=0,hi=hi,chunk_id=0,cap=1200,acceptance=cfg['acceptance'])
    result=work(task)
    assert not result['incomplete'] and result['result']['stats']['tested']==hi
    assert not attempts
    own.save(base/'OFFLINE_SHARD.json',result)
    receipt=dict(rule=rule,label='OFFLINE_ONE_SHARD_PASS',networking='socket connect/DNS/create_connection and urllib urlopen denied before frozen imports',network_attempts=attempts,seed=seed,shard_sha256=own.sha(base/'OFFLINE_SHARD.json'),tested_words=hi,accepted_keys=len(result['result']['hits']),seconds=time.monotonic()-started,not_gate_credit=True,root=str(base.relative_to(own.ROOT)))
    own.save(own.R/f'OFFLINE_{rule}.json',receipt)
    own.charge('offline_'+rule,receipt['seconds'])
    own.checkpoint('offline_'+rule+'_complete',receipt=receipt)

if __name__=='__main__':main()
