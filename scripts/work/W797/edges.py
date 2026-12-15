"""One complete set of 81 phase residues on both ends of each chunk."""
from robust import *

def audit():
    t0=time.monotonic()
    wire=f.inputs()
    results=[]
    for k,(lo,hi) in enumerate(CHUNKS):
        saved=decode((TMP/'forward'/f'{k}.bin').read_bytes())
        want=[w for w in saved if w>>5<lo+81 or w>>5>=hi-81]
        hits=[]
        for cell in range(4):
            B=f.DECKS[9 if cell<2 else 82]
            lit=Literal(B,wire)
            for h in it.chain(range(lo,lo+81),range(hi-81,hi)):
                data=rows_of(lit.read(h,cell%2),SEQ[:3])
                flags=[direct(r) for r in data]
                if any(flags[:2]):
                    hits.append(flags_word(h,cell,flags))
        assert want==sorted(hits)
        results.append(len(want))
    dump('edges',dict(cells=4*162*len(results),matches=results,seconds=time.monotonic()-t0))
    print(sum(results),time.monotonic()-t0)
if __name__=='__main__':
    audit()
