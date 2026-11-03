#!/usr/bin/env python3
"""Offline provisioning and one frozen946 shard, engineering evidence only."""
import argparse,os,concurrent.futures,multiprocessing
import a27_eye957_common as own

def worker_shard(task):
    from a27_speed946_common import G
    assert str(G)==os.environ['NOITA_EYE957_SLOT_ROOT'],'SPAWNED_WORKER_CACHE_ROOT'
    from a27_speed946_longjob import work
    output=work(task)
    output['worker_cache_root']=str(G)
    return output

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
        def connect(self,address):
            if self.family in (socket.AF_INET,socket.AF_INET6):blocked()
            return original_socket.connect(self,address)
        def connect_ex(self,address):
            if self.family in (socket.AF_INET,socket.AF_INET6):blocked()
            return original_socket.connect_ex(self,address)
    socket.socket=OfflineSocket
    socket.create_connection=blocked
    socket.getaddrinfo=blocked
    urllib.request.urlopen=blocked
    own.G=base
    from a27_eye957_slot_v2 import bootstrap
    # Refuse reads from the absent historical generated cache as well as networking.
    historical=own.ROOT/'results/a27_speed_20261102/generated'
    import builtins,os
    original_builtin=builtins.open
    def guarded_builtin(path,*args,**kwargs):
        if isinstance(path,(str,bytes,os.PathLike)):
            assert not Path(os.fsdecode(path)).resolve().is_relative_to(historical.resolve()),'HISTORICAL_GENERATED_CACHE_FORBIDDEN'
        return original_builtin(path,*args,**kwargs)
    builtins.open=guarded_builtin
    original_open=Path.open
    def guarded_open(path,*args,**kwargs):
        assert not path.resolve().is_relative_to(historical.resolve()),'HISTORICAL_GENERATED_CACHE_FORBIDDEN'
        return original_open(path,*args,**kwargs)
    Path.open=guarded_open
    os.environ['NOITA_EYE957_OFFLINE_TEST']='1'
    common=bootstrap(a.rule,base)
    from a27_speed946_longjob import verify,ensure_runtime,work
    from a27_speed946_native import Engine,words
    from a27_speed946_collect import physical
    from a27_speed946_filler import natural
    rule=a.rule
    verify(rule)
    cfg=own.read(common.R/f'GATE_CONFIG_{rule}.json')
    ensure_runtime(cfg)
    seed=957104000+1000*['H2','T1','H3','B2'].index(rule)
    key=common.sample(27,seed+1)
    plaintext=natural(27,cfg['books'][0],seed)['plaintext']
    ciphertext=physical(plaintext,key,rule)
    labels,stats=Engine().labels(ciphertext,27,rule)
    inp=base/'OFFLINE_INPUT.json'
    own.save(inp,dict(A=27,rule=rule,ciphertext=ciphertext,labels=labels,supplied=None))
    fixed=key['w'][:2]+[-1]*4
    hi=words(27,labels,fixed)
    task=dict(case='OFFLINE_ENGINEERING_ONLY',rule=rule,fixed=fixed,domain=27,input=str(inp),input_sha256=own.sha(inp),lo=0,hi=hi,chunk_id=0,cap=1200,acceptance=cfg['acceptance'])
    with concurrent.futures.ProcessPoolExecutor(max_workers=1,mp_context=multiprocessing.get_context('spawn')) as pool:
        result=pool.submit(worker_shard,task).result()
    assert result['worker_cache_root']==str(base)
    assert not result['incomplete'] and result['result']['stats']['tested']==hi
    assert not attempts
    from a27_eye957_v3collect import Readability
    from a27_speed946_readability import features_v3,accepts_v3,RULE
    from a27_speed946_collect import physical
    scorer=Readability(own.ROOT)
    features=scorer.features(plaintext)
    production=features_v3(plaintext,27)
    assert all(production[k]==v for k,v in features.items())
    assert scorer.accepts(features)==accepts_v3(features,RULE,27)
    for hit in result['result']['hits']:
        independent=scorer.features(hit['plaintext'])
        assert all(hit['features'][k]==v for k,v in independent.items()) and scorer.accepts(independent)
        assert physical(ciphertext,hit['key'],rule,True)==hit['plaintext']
        assert physical(hit['plaintext'],hit['key'],rule)==ciphertext
    own.save(base/'OFFLINE_SHARD.json',result)
    receipt=dict(rule=rule,label='OFFLINE_ONE_SHARD_AND_COLLECTOR_PASS',historical_generated_cache='Path.open and builtin open denied',independent_v3_agrees=True,spawned_worker=True,worker_cache_root_verified=True,collector_sha256=own.sha(own.ROOT/'scripts/a27_eye957_v3collect.py'),networking='socket connect/DNS/create_connection and urllib urlopen denied before frozen imports',network_attempts=attempts,seed=seed,shard_sha256=own.sha(base/'OFFLINE_SHARD.json'),tested_words=hi,accepted_keys=len(result['result']['hits']),seconds=time.monotonic()-started,not_gate_credit=True,root=str(base.relative_to(own.ROOT)))
    own.save(own.R/f'OFFLINE_V2_{rule}.json',receipt)
    own.charge('offline_'+rule,receipt['seconds'])
    own.checkpoint('offline_'+rule+'_complete',receipt=receipt)

if __name__=='__main__':
    import time
    started=time.monotonic()
    try:main()
    except BaseException:
        own.charge('offline_v2_failed',time.monotonic()-started,failed=True)
        raise

if __name__=='__mp_main__':
    from a27_eye957_slot_v2 import bind_worker
    bind_worker()
