from trails import *


def solve():
    start=time.process_time()
    books,_,_=sources()
    c=generate(books,'development',False)[1]
    wire=emit(c['plain'],(*KEYS[8],c['key'][2]))
    data=bytearray()
    for a,b in KEYS:
        for t in range(136):
            labels=audit.chart(a,b,t%41)
            data.extend(labels[(d-17*t)%82] for d in range(82))
    def run(method,rows):
        payload=bytearray(data)
        for row in rows:payload.extend([len(row),2,29]+row)
        args=[BULK/method]+(['partial'] if method=='assign' else [])
        raw=subprocess.check_output(args,input=payload).decode().splitlines()
        return raw[:-1],float(raw[-1])
    lines,native=run('assign',wire)
    stats=[]
    zeros=[]
    for i,line in enumerate(lines):
        section=line.split('|')[0].split()
        exact=section[0]!='partial'
        count=sum(int(x.split(':')[1]) for x in section if ':' in x)
        stats.append([i,exact,count])
        if exact and not count:zeros.append(i)
    print(stats,flush=True)
    tested=[]
    for method in ('trails','pruned'):
        check,cpu=run(method,[wire[i] for i in zeros])
        for r in check:assert r=='CAP' or r.split(' ',1)[1]=='|'
        tested.append([method,cpu,check])
    print(tested,flush=True)
    write(OUT/'last.json',dict(cpu=time.process_time()-start,native=native,
        stats=stats,empties=zeros,check=tested))


if __name__=='__main__':solve()
