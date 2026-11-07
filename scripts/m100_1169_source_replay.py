"""Regenerate a frozen synthetic source from its actual seed and public book."""
from m100_1169_source import construct
from m100_1169_named import physical,naming_draw,key_draw
from m100_1169_common import *

def replay(path,output):
    expected=read(path);name=expected['name'];seed=expected['seed'];key=key_draw(name,seed);assert key==expected['key']
    new=G/f'replay_sources/{name}_{seed}.json';result=construct(name,expected['book'],key,seed,90,str(new))
    if result['verdict']!='WITNESS':return dict(status='CAPPED',source=result,original=pin(path))
    actual=read(new)
    for field in ('key','plaintext','windows','book','seed'):assert actual[field]==expected[field],(name,seed,field)
    sigma=expected.get('sigma',list(range(83)))
    if 'sigma' in expected:assert sigma==naming_draw(seed)
    assert physical(name,key,sigma,actual['plaintext'])==expected['ciphertext']
    return dict(status='PASS',name=name,seed=seed,original=pin(path),regenerated=pin(new),characters=sum(map(len,actual['plaintext'])),source_seconds=result['seconds'],rng_source_choices_reproduced=True)
if __name__=='__main__':write(sys.argv[2],replay(sys.argv[1],sys.argv[2]))
