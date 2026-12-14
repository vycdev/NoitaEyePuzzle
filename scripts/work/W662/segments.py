"""Enumerate all interior and prefix candidate segments for Euler counting."""
from draws import *
import subprocess


def main():
    cases=generate(samples.load_books(),'development',False)
    rows=[row for c in cases for row in c['wire']]
    raw=''.join(' '.join(map(str,[i,len(w),*w]))+'\n' for i,w in enumerate(rows))
    records=[]
    for args in ([],['reverse']):
        output=subprocess.check_output([str(BULK/'interior')]+args,input=raw,text=True).splitlines()
        stats=output.pop()
        assert stats.startswith('stats ')
        print(stats,len(output),flush=True)
        records.append(stats)
        if args:
            assert sorted(output)==paths
        else:
            paths=sorted(output)
            assert len(paths)==len(set(paths))
    with (BULK/'segments').open('w') as f:
        f.write('\n'.join(paths)+'\n')
    write(OUT/'segments.json',dict(stats=records,n=len(paths),file=pin(BULK/'segments')))


if __name__=='__main__':
    main()
