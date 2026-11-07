"""Seed replay, independent physical replay, resources and owned bulk manifest.

Never opens original Eye input. Only already cached owned packets may replay.
"""
from tc2_1165_source import *
import importlib.metadata

def rotating(pt,T,q,n,a):
    out=[];rs=banks(n,a);tapes=[canonical_tape(p) for p in T]
    for row in pt:
        state=list(range(n));cipher=[]
        for t,x in enumerate(row):
            cipher.append(q.index(state[(rs[x]+t)%n]))
            for u,v in tapes[x]:
                u=(u+t+1)%n;v=(v+t+1)%n;state[u],state[v]=state[v],state[u]
        out.append(cipher)
    return out

def main():
    clock('stage5_replay_before');checks=[];plants=0;sourcechars=0
    for kind in ['pilot0','pilot1','gate0','gate1','gate2','gate3']:
        answer=G/f'answers/{kind}.json'
        if not answer.exists():continue
        truth=read(answer);meta=read(G/f'inputs/{kind}_meta.json');api=source_api();src=api['packet']('A27',meta['book'],meta['seed'],conditioned=False);key=uniform_key(meta['seed']+10000)
        assert src==truth['source'] and key==truth['key'] and api['provenance'](src)==1027
        ct=read(G/f'inputs/{kind}.json')['ciphertext'];assert ct==physical(src['plaintext'],key['T'],key['q'])==rotating(src['plaintext'],key['T'],key['q'],83,27)
        plants+=1;sourcechars+=1027;checks.append(dict(kind=kind,seed=meta['seed'],passed=True,characters=1027))
    selected=0;cells=0;prefixes=0
    for op in sorted((G/'outputs').glob('*.json')):
        if op.name.endswith(('_seal.json','.progress.json','_rawstatus.json')):continue
        data=read(op)
        if not isinstance(data,dict) or not data.get('keys'):continue
        if op.name.endswith('.prefix.json'):
            packet=data;prefixes+=1
        else:
            ip=G/'inputs'/op.name
            if not ip.exists():continue
            packet=read(ip)
        n=packet.get('n',83);a=packet.get('a',27);radius=packet.get('radius',2);disabled=packet.get('disable_no_double',False)
        for k in data['keys']:
            assert legal(k['T'],n,a,radius,disabled=disabled) and sorted(k['q'])==list(range(n))
            assert packet['ciphertext']==physical(k['plaintext'],k['T'],k['q'],n,a)==rotating(k['plaintext'],k['T'],k['q'],n,a)==encode(k['plaintext'],pulls(k['T'],n),k['q'],n,a)
            selected+=1;cells+=sum(map(len,k['plaintext']))
    nulls=0;randoms=0
    # Null requests are the source builder's owned solver inputs, not raw packets.
    for ip in sorted((G/'inputs').glob('*_build.json')):
        packet=read(ip)
        if 'parent' not in packet:continue
        old=read(G/'outputs'/ip.name);ct,cert=null_api()['null904'](packet['parent'],packet['seed'],packet.get('pairs',[]));assert old['ciphertext']==ct and old['certificate']==cert;nulls+=1
    ef=read(R/'FREEZE1165.json') if (R/'FREEZE1165.json').exists() else None
    if ef:
        from tc2_1165_eye import take
        for law,key in [('iid','iid_seeds'),('conditioned','conditioned_seeds')]:
            for i,seed in enumerate(ef[key]):
                full=random_packet(seed,law=='conditioned')
                for h in ef['horizons']:
                    p=G/f'inputs/{law}{i}_h{h}_request.json'
                    if p.exists():assert read(p)['ciphertext']==take(full,h);randoms+=1
    for pinrow in read(R/'STAGE0_1165.json')['pins']:assert pin(ROOT/pinrow['path'])==pinrow
    from tc2_1165_campaign import check_freeze
    check_freeze()
    for b in read(R/'RESERVATIONS1165.json')['books']:
        assert hashlib.sha256((G/f'books/pg{b["book"]}.txt').read_bytes()).hexdigest()==b['raw_sha256']
        assert hashlib.sha256((G/f'books/A27_{b["book"]}.txt').read_bytes()).hexdigest()==b['normalized_sha256']
    children=[json.loads(line) for line in (R/'CHILDREN1165.jsonl').read_text().splitlines()];assert all(c['reaped'] for c in children)
    maxrss=max(max(c['peak_rss_bytes'],c.get('wait4_ru_maxrss_bytes') or 0) for c in children)
    assert maxrss<=6*1024**3,('CHILD_MEMORY_CAP_EXCEEDED',maxrss)
    faults=sum(c['reason']=='MONITOR_FAULT' for c in children)
    statuses=collections.Counter();tags={}
    for c in children:
        if c['engine'] in ('E1','CNF','LINKS'):
            op=G/f'outputs/{c["tag"]}.json'
            if op.exists():tags[c['tag']]=read(op)['status']
    statuses.update(tags.values())
    versions={p:importlib.metadata.version(p) for p in ['numpy','scipy','python-sat','z3-solver','ortools']}
    result=dict(status='PASS',plants_regenerated=plants,source_characters=sourcechars,plant_checks=checks,returned_keys_independently_reencrypted=selected,returned_key_characters=cells,partial_prefix_witnesses_checked=prefixes,nulls_regenerated=nulls,random_horizon_packets_replayed=randoms,children_reaped=len(children),monitor_faults=faults,peak_child_rss_bytes=maxrss,solver_calls=len(tags),solver_statuses=dict(statuses),all_children_within6GiB=True,original_Eye_reads_in_replay=0,solver_calls_in_replay=0,versions=versions,methods=['pulled action tables','literal physical rotation and canonical swaps','independent rotating coordinates'])
    write(R/'REPLAY1165.json',result)
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append(pin(p))
    write(R/'GENERATED_MANIFEST1165.json',dict(root=str(G.relative_to(ROOT)),files=len(manifest),bytes=sum(p['bytes'] for p in manifest),entries=manifest,regeneration='Owner venv Python; stage0 downloads reserved public prose/builds nativehelper. Thenchecks count/E1/CNF, campaignfreeze/push/prepare, dispatchladder, optionalgate, eyefreeze/push/run, fallbackrun, replay. Existing named outputs are immutable except explicit resource-status corrections; use a fresh task-owned generated root for a fresh regeneration. No original Eye file is read by replay.'))
    clock('stage5_replay_checkpoint',plants=plants,keys=selected,solver_statuses=dict(statuses))
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
