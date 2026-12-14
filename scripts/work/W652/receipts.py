"""Portable contradiction indices, cross-panel examples, reproducibility manifest."""
from test652 import *
import base64,zlib

def main():
    start=time.monotonic()
    report={}
    for tag in ('EN','FI','ENclean'):
        result=json.loads((O/'main.json').read_text())[tag]
        runs=book(tag[:2],tag=='ENclean')
        panels=[];allsets=[[],[]]
        for p,x in enumerate(paths()):
            n=len(x)-1
            opts=list(choices(runs,n))
            primary=dict(choices(book('EN'),n)) if tag=='ENclean' else {}
            codes=[(n,-1,-1)]+list(edges(x))
            code={h:i for i,h in enumerate(codes)}
            assert len(codes)<=256
            raw=array('h')
            raw.frombytes((D/(tag+names[p]+'.bin')).read_bytes())
            assert len(raw)==6*len(opts)
            streams=[]
            for m in range(2):
                block=raw[m*3*len(opts):(m+1)*3*len(opts)]
                stream=bytes(code[h] for h in zip(*[iter(block)]*3))
                comp=base64.b64encode(zlib.compress(stream,9)).decode()
                assert zlib.decompress(base64.b64decode(comp))==stream
                streams.append(comp)
                live=[]
                for b,(a,s) in zip(stream,opts):
                    h=codes[b]
                    if tag=='ENclean' and primary.get(a)!=s:
                        assert sorted_check(triples(x,s))[m]==h
                    if b:
                        i,j,d=h
                        assert (d==2)!=(s[i]==s[j])
                    else:
                        t=triples(x,s)
                        complete(t,m)
                        live.append((a,t))
                assert result['panels'][p][m]['starts']==[list(a) for a,t in live]
                allsets[m].append(live)
            panels.append(dict(codes=codes,streams=streams))
        conflicts=[]
        for m,sets in enumerate(allsets):
            for a,b in it.combinations(range(9),2):
                first=None;hist=Counter()
                for (u,s),(v,t) in it.product(sets[a],sets[b]):
                    i,j,d=sorted_check(s+t)[m]
                    assert j<len(s)<=i<len(s+t) and j>=0
                    hist[d]+=1
                    if first is None:first=[u,v,j,s[j],i-len(s),t[i-len(s)]]
                if first:conflicts.append([m,a,b,hist,first])
        report[tag]=dict(panels=panels,conflicts=conflicts)
    assert report.pop('ENclean')==report['EN']
    report['ENclean']='identical to EN'
    report['seconds']=time.monotonic()-start
    (O/'conflicts.json').write_text(json.dumps(report,separators=(',',':'))+'\n')

def manifest():
    files=[Path('data/derived/messages.json'),Path('data/derived/trigrams.csv'),
           Path('data/reference_texts/kalevala_english_pg5186.txt'),
           Path('data/reference_texts/kalevala_finnish_pg7000.txt'),
           Path('scripts/work/W532/prepare.py'),Path('scripts/corpus.py')]
    files+=sorted(f for f in D.iterdir() if f.suffix in ('.pool','.edits','.loc','.bin','.json','.two','.txt'))
    (O/'manifest.json').write_text(json.dumps({str(f):[f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()] for f in files},indent=1)+'\n')
if __name__=='__main__':main();manifest()
