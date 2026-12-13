"""Descriptive coverage for arbitrary prefix/suffix placement after shuffling."""
from switch import *
SWITCH.switched_control.restype=None


def solve_null(xs,y,mod):
    total=hits=0
    for sizes in xs:
        n=sum(sizes)+len(sizes)-len(y)+1
        result=c.create_string_buffer(n)
        SWITCH.switched_control(sizes,len(sizes),y,len(y),mod,result)
        hits+=result.raw.count(1)
        total+=n
    return total,hits


if __name__=='__main__':
    t=perf_counter()
    first,last=map(int,sys.argv[1:])
    packet,_=eyes()
    original={lang:[list(map(len,run)) for run in book(lang)] for lang in LANGS}
    source=json.loads((OUT/'switch.json').read_text())['results']
    draws={}
    for i in range(first,last):
        data={}
        for lang in LANGS:
            r=rng('words-'+lang,i)
            runs=[list(run) for run in original[lang]]
            for run in runs:r.shuffle(run)
            xs=list(map(bytes,runs))
            for mod in (127,5):
                cell=lang+('-mod5' if mod==5 else '-exact')
                data[cell]=[]
                for y,row in zip(packet,source[cell]):
                    n,h=solve_null(xs,y,mod)
                    assert n==row['starts']
                    data[cell].append(h)
        draws[i]=data
        print(i,sum(sum(v) for v in data.values()),perf_counter()-t,flush=True)
        dump(f'switch_null_{first}_{last}.json',dict(draws=draws,seconds=perf_counter()-t))
