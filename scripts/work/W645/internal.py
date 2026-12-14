"""Supply runo-separated flagged streams and the full panel payloads."""
from prepare import *
from replay import replay,source

if __name__=='__main__':
    sections=book()
    alternate=list(source())
    with (TMP/'fixed_input').open('w') as f:
        for i in range(96):
            rnd=Random(int.from_bytes(hashlib.sha256(f'W645|internal|{i}'.encode()).digest(),'big'))
            print(1,1,file=f)
            for n in (16,13):
                print(*[rnd.randrange(5) for _ in range(n)],file=f)
        eyes=read_eyes()
        for rule in RULES:
            print(len(sections),len(eyes),file=f)
            for section,words in zip(sections,alternate):
                t,_,_=tape(section,rule)
                x,_=replay(words,rule)
                assert code(t)==code(x)
                print(*code(t),file=f)
            for y in eyes:
                print(*y,file=f)
