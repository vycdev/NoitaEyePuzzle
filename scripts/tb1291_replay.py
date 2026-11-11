"""Read-only independent physical audit of the TCBEAM synthetic receipts."""
from tb1291_run import *

def physical(packet,key,text):
    """Push card locations; independent of the native pull-deck implementation."""
    n=packet['n'];a=packet['a'];bank=packet['readers']
    assert legal(key,n,a)
    reset=[None]*n
    for pos,glyph in enumerate(key['q']):reset[glyph]=pos
    push=[]
    for u in key['T']:
        v=[None]*n
        for r,image in enumerate(u):v[(image+1)%n]=r
        push.append(v)
    observed=[]
    for b,row in enumerate(text):
        positions=reset[:];out=[]
        for t,x in enumerate(row):
            glyph=packet['ciphertext'][b][t]
            assert positions[glyph]==bank[x]
            assert packet['crib'][b][t] in (None,x)
            out.append(glyph);positions=[push[x][r] for r in positions]
        observed.append(out)
    assert observed==[rr[:len(tt)] for rr,tt in zip(packet['ciphertext'],text)]
    return sum(map(len,text))

def run():
    record='--record' in sys.argv
    if record:clock('audit_before')
    prot=read(R/'PROTOCOL.json')
    for p in prot['pins']:assert pin(ROOT/p['path'])==p
    assert pin(G/'beam')==prot['beam_binary']
    for name in ('old_protocol','LM','domain_indices'):
        if name in prot:assert pin(ROOT/prot[name]['path'])==prot[name]
    restored=read(R/'RESTORE.json')
    for p in restored['pins']:assert pin(ROOT/p['path'])==p
    for row in restored['language_tables']:
        assert pin(ROOT/row['table']['path'])==row['table']
    for row in restored['regenerated']:
        for name in ('input','answer'):assert pin(ROOT/row[name]['path'])==row[name]
    assert [r['legal_set'] for r in read(R/'TOY.json')['rows']]==[83520,20880,5400]
    chars=0
    for j in range(6):
        n=29 if j<4 else 41;key,_=keygen(1291000000+j,n);rng=random.Random(1291001000+j)
        pt=[[rng.randrange(27) for _ in range(nn)] for nn in L]
        p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=[[None]*nn for nn in L],language='en')
        out=read(G/'tmp'/f'key{j}.json');assert out['plaintext']==pt
        chars+=physical(p,out['key'],out['plaintext'])
    seal=read(R/'SEAL_positive.json');assert pin(G/'outputs/p29_fi_known50.json')==seal['output']
    out=read(G/'outputs/p29_fi_known50.json');p=read(G/'inputs/p29_fi_known50.json');ans=read(G/'answers/p29_fi_known50.json')
    row=grade(p,ans,out);assert row==read(R/'POSITIVE.json')
    prefixes=0
    for r in out.get('passes',[]):
        if 'output' not in r:continue
        assert pin(ROOT/r['output']['path'])==r['output'];candidate=read(ROOT/r['output']['path'])
        if 'key' in candidate:prefixes+=physical(p,candidate['key'],candidate['plaintext'])
    if 'key' in out:physical(p,out['key'],out['plaintext'])
    life=[json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[r for r in life if r['event']=='launch'];reaps=[r for r in life if r['event']=='reap']
    assert sorted(r['pid'] for r in launches)==sorted(r['pid'] for r in reaps)
    assert all(r['reaped'] for r in reaps)
    # Process intervals can nest (idle Python controller, native numerical worker).
    # All numerical kernels and the known-prefix smoother are single-threaded.
    result=dict(status='PASS',known_key_cases=6,independent_physical_characters=chars,selected_prefix_characters=prefixes,exact_toy_sets=[83520,20880,5400],frozen_pins_unchanged=True,seal_and_grade_equal=True,children_launched=len(launches),children_reaped=len(reaps),historical_1283_receipts_preserved=True)
    if record:
        dump('REPLAY',result);clock('audit_after')
    print(json.dumps(result))

if __name__=='__main__':run()
