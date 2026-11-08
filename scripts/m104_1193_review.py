"""Report-only frozen A27v3; no search or tuning."""
from m104_1193_readability import *
from m104_1193_model import *
if __name__=='__main__':
 x=read(sys.argv[1]);o=read(ROOT/x['output']['path']);check(o,x['config'],x['ct']);s=score(o['plaintext']);rng=random.Random(x['seed']);dec=[r.copy()for r in o['plaintext']]
 for row in dec:rng.shuffle(row)
 d=score(dec);write(sys.argv[2],dict(actual=s,unigram_shuffle=d,exact_reencryption=True,plaintext=[''.join(ABC[v]for v in row)for row in o['plaintext']],rule=RULE))
