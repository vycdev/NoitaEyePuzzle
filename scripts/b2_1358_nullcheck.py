"""Input-only replay of the newly planted shuffled-suffix practice control."""
from b2_1358_common import *
def main():
    p=read(G/'inputs/EN_a.json');q=read(G/'inputs/null.json')
    assert p['crib']==q['crib'] and p['readers']==q['readers']
    rng=random.Random(135800901);changed=[]
    for old,new,crib in zip(p['ciphertext'],q['ciphertext'],p['crib']):
        k=next((i for i,x in enumerate(crib) if x is None),len(crib))
        assert old[:k]==new[:k] and len(old)==len(new)
        assert collections.Counter(old[k:])==collections.Counter(new[k:])
        suffix=old[k:];rng.shuffle(suffix);assert suffix==new[k:]
        changed.append(sum(x!=y for x,y in zip(old[k:],new[k:])))
    assert all(changed)
    dump('NULL_INPUT_AUDIT',dict(status='PASS',seed=135800901,prefixes_exact=True,lengths_exact=True,suffix_multisets_exact=True,seed_replay_exact=True,changed_suffix_positions=changed,input=pin(G/'inputs/null.json'),source=pin(Path(__file__))))
if __name__=='__main__':main()
