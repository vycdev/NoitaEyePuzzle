from draws import *
import subprocess


def stream(book,band):
    return ''.join(f"{r} {len(book[r])} "+' '.join(map(str,book[r]))+'\n' for r in band)


def main():
    books=samples.audit_books()
    result=[]
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            book=books[lang]
            text=subprocess.check_output([BULK/'windows'],input=stream(book,band),text=True)
            hist=[]
            peaks=[None,None]
            live=[]
            for row in text.splitlines():
                if row.startswith('W'):
                    j,v,r,s,a,b=map(int,row.split()[1:])
                    x=list(book[r][s:s+98])
                    key=running.PAIRS[a]
                    alt=running.PAIRS[b]
                    wire=emit([x],(*key,x[0]))
                    y=audit.invert(wire,(*alt,x[0]))[0]
                    assert v==next((i for i in range(1,98) if (x[i]!=y[i] if j==0 else y[i]>=29)),0)
                    if v: peaks[j]=[v,r,s,a,b]
                    elif j: live.append([r,s,a,b])
                elif row.startswith('H'):
                    hist.append(list(map(int,row.split()[1:])))
                else: cpu=float(row.split()[1])
            count=sum(len(book[r])-97 for r in band)
            assert all(sum(h)==4032*count for h in hist) and len(live)==hist[1][0]
            print(lang,band.start,count,peaks,len(live),cpu,flush=True)
            result.append(dict(language=lang,band=band.start,windows=count,hist=hist,
                               peaks=peaks,survivors=live,cpu=cpu))
    write(OUT/'windows.json',result)


if __name__=='__main__':
    main()
