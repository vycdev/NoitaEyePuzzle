"""984physical card replay with only its CL-specific move generator replaced.

The historical984file stays unchanged. Its replay's position/read invariant is
identical; this new consumer supplies991's frozen action tables to that invariant.
"""
from fpm991_models import pull
def replay(model,word,naming,plaintext,ciphertext):
    assert sorted(naming)==list(range(83)) and len(plaintext)==len(ciphertext)
    moves={}
    for a in set(x for b in plaintext for x in b):
        p=pull(model,tuple(word),a);destination=[None]*83
        for site in range(83):destination[p[site]]=site
        assert sorted(destination)==list(range(83));moves[a]=destination
    count=0
    for text,observed in zip(plaintext,ciphertext):
        assert len(text)==len(observed);positions=naming[:]
        for letter,glyph in zip(text,observed):
            assert positions[glyph]==3*letter,'physical output or decoded reader differs'
            positions=[moves[letter][site]for site in positions];count+=1
    return count
