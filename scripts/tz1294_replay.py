"""Independent physical replay and receipt audit for the lazy puzzle beam."""
from tz1294_run import *
defs(ROOT/'scripts/tb1291_replay.py',{'physical'},globals())

def run(record=False):
    if record:clock('audit_before')
    prot=read(R/'PROTOCOL.json')
    for p in prot['pins']:assert pin(ROOT/p['path'])==p
    for k in ('beam_binary','old_protocol','LM'):assert pin(ROOT/prot[k]['path'])==prot[k]
    oldbeam=read(ROOT/prot['old_protocol']['path'])
    for pp in oldbeam['pins']:assert pin(ROOT/pp['path'])==pp
    restored=read(R/'RESTORE.json')
    for p in restored['pins']:assert pin(ROOT/p['path'])==p
    for row in restored['language_tables']:assert pin(ROOT/row['table']['path'])==row['table']
    for row in restored['regenerated']:
        for k in ('input','answer'):assert pin(ROOT/row[k]['path'])==row[k]
    oldrestore=read(ROOT/'results/tcbeam_1291_20261111/v2/RESTORE.json')
    for new,old in zip(restored['regenerated'],oldrestore['regenerated']):
        assert new['tag']==old['tag']
        for k in ('input','answer'):
            assert new[k]['sha256']==old[k]['sha256'] and new[k]['bytes']==old[k]['bytes']
    assert [r['legal_set'] for r in read(R/'TOY.json')['rows']]==[83520,20880,5400]
    chars=0
    for j in range(6):
        n=29 if j<4 else 41;key,_=keygen(1291000000+j,n);rng=random.Random(1291001000+j)
        pt=[[rng.randrange(27) for _ in range(nn)] for nn in L]
        p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=[[None]*nn for nn in L],language='en')
        out=read(G/'tmp'/f'key{j}.json');assert out['plaintext']==pt
        chars+=physical(p,out['key'],out['plaintext'])
    seal=read(R/'SEAL_positive.json')
    for pp in seal['artifacts']:assert pin(ROOT/pp['path'])==pp
    p=read(G/'inputs/p29_fi_known50.json');ans=read(G/'answers/p29_fi_known50.json');out=read(G/'outputs/p29_fi_known50.json')
    row=grade(p,ans,out);saved=read(R/'POSITIVE.json')
    for k,v in row.items():assert saved[k]==v,(k,v,saved[k])
    prefixchars=0
    for pp in out.get('passes',[]):
        if 'output' not in pp:continue
        assert pin(ROOT/pp['output']['path'])==pp['output']
        candidate=read(ROOT/pp['output']['path'])
        if 'key' in candidate:prefixchars+=physical(p,candidate['key'],candidate['plaintext'])
    curves=[]
    for summary in saved['survival']:
        assert pin(ROOT/summary['bulk']['path'])==summary['bulk']
        curve=[json.loads(s) for s in (ROOT/summary['bulk']['path']).read_text().splitlines()]
        assert curve==read(R/Path(summary['bulk']['path']).name)
        assert len(curve)==summary['events']
        assert next((r for r in curve if not r['true_survives']),None)==summary['first_loss']
        assert all(r['true_rank']>0 if r['true_survives'] else r['true_rank']==-1 for r in curve)
        curves.append(dict(width=summary['width'],events=len(curve),first_loss=summary['first_loss']))
    if 'key' in out:physical(p,out['key'],out['plaintext'])
    life=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[r for r in life if r['event']=='launch'];reaps=[r for r in life if r['event']=='reap']
    assert sorted(r['pid'] for r in launches)==sorted(r['pid'] for r in reaps)
    assert all(r['reaped'] for r in reaps)
    if saved['max_first_use_branch'] is not None:assert saved['max_first_use_branch']<=29
    result=dict(status='PASS',known_key_cases=6,independent_physical_characters=chars,selected_prefix_characters=prefixchars,exact_toy_sets=[83520,20880,5400],frozen_pins_unchanged=True,seal_and_grade_equal=True,children_launched=len(launches),children_reaped=len(reaps),curves=curves,first_use_bound=saved['max_first_use_branch'],p83='UNCHANGED')
    if record:dump('REPLAY',result);clock('audit_after')
    print(json.dumps(result))

if __name__=='__main__':run('--record' in sys.argv)
