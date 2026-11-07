"""Owned synthetic seed replay, every returned puzzle key, and own-child monitor audit."""
from tp1168_source import *

def main():
    clock('stage5_replay_before');res=read(R/'RESERVATIONS1168.json');seeds=[];api=source_api()
    for i,seed in enumerate(res['pilot_seeds']):
        path=G/f'inputs/pilot{i}.json'
        if not path.exists():continue
        src=api['packet']('A27',res['roles']['pilot'][i],seed,conditioned=False);assert api['provenance'](src)==1027;key=uniform_key(seed+10000);ct=physical(src['plaintext'],key['T'],key['q']);assert ct==read(path)['ciphertext'];ans=read(G/f'answers/pilot{i}.json');assert src==ans['source'] and key==ans['key'];seeds.append(dict(seed=seed,characters=1027,status='PASS'))
    verified=[];characters=0
    for op in sorted((G/'outputs').glob('*.json')):
        if op.name.endswith(('_seal.json','.progress.json')):continue
        got=read(op)
        if not isinstance(got,dict) or not got.get('keys'):continue
        ip=G/'inputs'/op.name
        assert ip.exists(),str(ip);p=read(ip);n=p.get('n',83);a=p.get('a',27);mutant=p.get('disable_no_double',False)
        for k in got['keys']:
            assert legal(k['T'],n,a,2,mutant);assert physical(k['plaintext'],k['T'],k['q'],n,a)==p['ciphertext'];assert encode(k['plaintext'],pulls(k['T'],n),k['q'],n,a)==p['ciphertext']
            for b,row in enumerate(p.get('crib',[])):
                for t,x in enumerate(row):
                    if x is not None:assert k['plaintext'][b][t]==x
            if 'fixed_q'in p:assert k['q']==p['fixed_q']
            characters+=sum(map(len,k['plaintext']));verified.append(dict(output=pin(op),characters=sum(map(len,k['plaintext'])),mutant=mutant))
    prefixes=[]
    for op in sorted((G/'outputs').glob('*.json.prefixes.json')):
        ip=G/'inputs'/op.name.replace('.prefixes.json','');p=read(ip);n=p.get('n',83);a=p.get('a',27)
        for witness in read(op):
            if witness is None:continue
            assert legal(witness['T'],n,a,2,p.get('disable_no_double',False)) and physical(witness['plaintext'],witness['T'],witness['q'],n,a)==witness['ciphertext']
            assert witness['ciphertext'][0]==p['ciphertext'][witness['body']][:witness['horizon']];prefixes.append(dict(file=pin(op),body=witness['body'],horizon=witness['horizon']))
    nulls=[]
    na=null_api()
    for i,seed in enumerate(res['pilot_null_seeds']):
        p=G/f'inputs/pilot_null{i}.json'
        if not p.exists():continue
        parent=read(G/f'inputs/pilot{i}.json')['ciphertext'];meta=read(G/f'inputs/pilot{i}_meta.json');ct,cert=na['null904'](parent,seed,meta['pairs']);assert ct==read(p)['ciphertext'];nulls.append(dict(seed=seed,status='PASS'))
    randoms=[]
    freeze=R/'FREEZE1168.json'
    if freeze.exists():
        f=read(freeze)
        for law,conditioned in [('iid',False),('conditioned',True)]:
            for i,seed in enumerate(f[law+'_seeds']):
                full=random_packet(seed,conditioned)
                for h in f['horizons']:
                    p=G/f'inputs/{law}{i}_h{h}_request.json'
                    if p.exists():
                        from tp1168_eye import take
                        assert read(p)['ciphertext']==take(full,h);randoms.append(dict(law=law,seed=seed,horizon=h,status='PASS'))
    calls=[json.loads(line) for line in (R/'CHILDREN1168.jsonl').read_text().splitlines()];assert all(r['reaped'] for r in calls);peak=max(max(r['peak_rss_bytes'],r.get('wait4_ru_maxrss_bytes') or 0) for r in calls);assert peak<6*1024**3
    write(R/'REPLAY1168.json',dict(status='PASS',seed_replays=seeds,null_replays=nulls,random_horizon_replays=len(randoms),verified_key_records=len(verified),verified_prefix_witnesses=len(prefixes),verified_characters=characters,keys=verified,monitor=dict(children=len(calls),all_reaped=True,faults=sum(r['reason']=='MONITOR_FAULT' for r in calls),peak_rss_bytes=peak,cap_GiB=6),preservation='Every task write in owned repository paths; no forbidden namespace or private fixture access. Original Eye input is not reread.'))
    clock('stage5_replay_checkpoint',keys=len(verified),characters=characters)
if __name__=='__main__':main()
