"""Generate one representative per permutation orbit under singleton renaming."""
from itertools import product,permutations
from replay import read
import io


def reps(words,pairs):
    options = [sorted(set(''.join(z) for z in permutations(w))) for w in words.split()]
    return [''.join(t) for t in product(*options) if all(''.join(t).index(a)<''.join(t).index(b) for a,b in pairs)]


def packet():
    buf = io.StringIO()
    for x in read():
        print(len(x),*x,file=buf)
    a = reps('SEEK THE END',['SK'])
    b = reps('TELEPORT',['LP'])
    c = reps('YOUR REWARD',['YU','WA'])
    assert [len(a),len(b),len(c)]==[216,5040,2160]
    for words in [a,b,c]:
        print(*words,file=buf)
    return buf.getvalue(),a,b,c
