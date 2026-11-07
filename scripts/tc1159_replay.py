"""Regenerate synthetic inputs and independently replay selected puzzle keys.

No original Eye file is opened; a cached legality packet may be checked only.
"""
from tc1159_source import *
import argparse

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
    ap=argparse.ArgumentParser();ap.add_argument('--destination',type=Path);args=ap.parse_args()
    if args.destination:
        dest=args.destination.resolve();assert dest.is_relative_to(G) and not dest.exists();dest.mkdir(parents=True)
    else:dest=None;clock('stage5_replay_before');memory('stage5')
    checks=[];keys=chars=0;capsules=[]
    controls=read(R/'CONTROLS_E1_1159.json')
    for row in controls['packets']:
        i=row['case'];attempt=row['attempts'][-1];packet=read(ROOT/attempt['input']['path']);n=packet['n'];a=packet['a']
        key=uniform_key(1154000100+i,n,a);pt=[[0]*n,[1]+[0]*n,[0,1,1,0,1,0]*2]
        assert encode(pt,pulls(key['T'],n),key['q'],n,a)==packet['ciphertext']==physical(pt,key['T'],key['q'],n,a)==rotating(pt,key['T'],key['q'],n,a)
        expected_crib=pt if row['attempts'][-1]['crib']=='full' else [r[:2] if attempt['crib']=='two' else [] for r in pt]
        assert packet['crib']==expected_crib
        for tag in ('input','output'):assert pin(ROOT/attempt[tag]['path'])==attempt[tag]
        for k in read(ROOT/attempt['output']['path'])['keys']:
            assert legal(k['T'],n,a) and physical(k['plaintext'],k['T'],k['q'],n,a)==packet['ciphertext']==rotating(k['plaintext'],k['T'],k['q'],n,a)
            keys+=1;chars+=sum(map(len,k['plaintext']));capsules.append(dict(case=i,key=k))
        if dest:write(dest/f'control{i}.json',packet)
        checks.append(dict(kind='reduced_control',case=i,passed=True))
    f=read(R/'DECODER_FREEZE1159.json');res=read(R/'RESERVATIONS1159.json');plants=0;sourcechars=0
    for kind in ('pilot0','pilot1','structured0','structured1','gate0','gate1','gate2','gate3'):
        answer=G/f'answers/{kind}.json'
        if not answer.exists():continue
        truth=read(answer);meta=read(G/f'inputs/{kind}_meta.json');api=source_api();src=api['packet']('A27',meta['book'],meta['seed'],conditioned=False)
        assert src==truth['source'] and api['provenance'](src)==1027
        key=uniform_key(meta['seed']+10000)
        if meta['naming']=='BLOCK3':
            rng=random.Random(meta['seed']+20000);q=list(range(83))
            for lo in range(0,83,3):
                block=q[lo:lo+3];rng.shuffle(block);q[lo:lo+3]=block
            key['q']=q
        assert key==truth['key']
        ct=read(G/f'inputs/{kind}.json')['ciphertext']
        assert legal(key['T']) and ct==physical(src['plaintext'],key['T'],key['q'])==rotating(src['plaintext'],key['T'],key['q'],83,27)
        if dest:write(dest/f'{kind}.json',dict(ciphertext=ct))
        plants+=1;sourcechars+=1027;checks.append(dict(kind=kind,passed=True,characters=1027))
    # Every selected complete output, including TRAIN and any cached Eye output,
    # is checked without reading original Eye data or revealing new answers.
    selected=0
    for op in sorted((G/'outputs').glob('*.json')):
        if op.name.endswith(('_seal.json','_all_sealed.json','.progress.json')):continue
        try:r=read(op)
        except (ValueError,KeyError):continue
        if not isinstance(r,dict) or not r.get('keys'):continue
        ip=G/'inputs'/op.name
        if not ip.exists():continue
        packet=read(ip);n=packet.get('n',83);a=packet.get('a',27);disabled=packet.get('disable_no_double',False)
        for k in r['keys']:
            assert legal(k['T'],n,a,disabled=disabled)
            assert packet['ciphertext']==physical(k['plaintext'],k['T'],k['q'],n,a)==encode(k['plaintext'],pulls(k['T'],n),k['q'],n,a)==rotating(k['plaintext'],k['T'],k['q'],n,a)
            selected+=1
    nulls=0;randoms=0
    for request in sorted((G/'inputs').glob('*_request.json')):
        p=read(request);ct,cert=null_api()['null904'](p['parent'],p['seed'],p.get('pairs',[]))
        original=read(G/'outputs'/request.name.replace('_request.json','_build.json'))
        assert original['ciphertext']==ct and original['certificate']==cert;nulls+=1
    ef=read(R/'FREEZE1159.json') if (R/'FREEZE1159.json').exists() else None
    if ef:
        for i,seed in enumerate(ef['opening_conditioned_random_seeds']):
            p=G/f'inputs/conditioned_random{i}.json'
            if p.exists():assert read(p)['ciphertext']==random_packet(seed,True);randoms+=1
    for p in read(R/'STAGE0_1159.json')['historical_pins']:assert pin(ROOT/p['path'])==p
    children=[json.loads(x) for x in (R/'CHILDREN1159.jsonl').read_text().splitlines()];assert all(c['reaped'] for c in children)
    production=[c for c in children if 'child_memory_budget_MiB' in c]
    assert all(c['within_child_budget'] for c in production)
    for b in res['books']:
        assert hashlib.sha256((G/f'books/pg{b["book"]}.txt').read_bytes()).hexdigest()==b['raw_sha256']
        assert hashlib.sha256((G/f'books/A27_{b["book"]}.txt').read_bytes()).hexdigest()==b['normalized_sha256']
    receipt=dict(status='PASS',checks=checks,reduced_witness_capsule=capsules,reduced_keys=keys,reduced_reencrypted_cells=chars,synthetic_plants_regenerated=plants,synthetic_characters_regenerated=sourcechars,all_selected_keys_checked=selected,strict_nulls_regenerated=nulls,conditioned_randoms_regenerated=randoms,children_reaped=len(children),production_memory_budget_checked=len(production),production_peak_rss_bytes=max((c['peak_rss_bytes'] for c in production),default=0),Eye_original_reads=0,new_solver_calls=0,independent_methods=['pulled model','literal physical rotation and swaps','rotation-free shifted swap evaluation'])
    write(dest/'REPLAY1159.json' if dest else R/'REPLAY1159.json',receipt)
    if not dest:clock('stage5_replay_checkpoint',plants=plants,selected=selected,nulls=nulls)
    print(json.dumps({k:v for k,v in receipt.items() if k not in ('checks','reduced_witness_capsule')}),flush=True)

if __name__=='__main__':main()
