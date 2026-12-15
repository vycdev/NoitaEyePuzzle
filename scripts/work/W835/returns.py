from common import *
from collections import Counter
import statistics

def run():
    rng=stream('X4')
    pairs=stream('pairs')
    cfg=list(settings())
    books=load_books()
    exe=build('returns')
    lines=[str(len(cfg))]
    for _,d,s,e,_ in cfg:lines.append(' '.join(map(str,[s,e,*d])))
    groups=[]
    for lang,(b,starts,meta) in books.items():
        def sample(n):
            i=rng.randrange(len(b)-n+1)
            return b[i:i+n]
        for k in range(1,5):
            for j in range(2000):
                text=sample(80)
                while True:
                    edit=sample(k)
                    if edit[0]!=text[20] and edit[-1]!=text[19+k]:break
                key=key_for(rng,len(meta['alphabet']))
                order={v//2:v%2 for v in key}
                flags=[]
                for v in key:
                    r=v//2
                    low=r if r%2 else r-1
                    if low not in order:order[low]=pairs.randrange(2)
                    flags.extend([v,order[low]])
                groups.append(lang+str(k))
                lines.append(' '.join(map(str,[j%12,k,len(key),*flags,*text,*edit])))
    t=time.perf_counter()
    res=subprocess.check_output([exe],cwd=TMP,input='\n'.join(lines)+'\n',text=True,timeout=240)
    laws='fair left right near far paired'.split()
    out={law:{} for law in laws}
    assert len(res.splitlines())==len(groups)
    for group,line in zip(groups,res.splitlines()):
        it=iter(map(int,line.split()))
        for law in laws:
            x,y,c,r=next(it),next(it),next(it),next(it)
            g=out[law].setdefault(group,{'same':Counter(),'different':Counter(),'merge':0,'rapid13':0})
            g['same' if c else 'different'][x]+=1
            g['merge']+=r
            g['rapid13']+=y<=4
    reference=json.loads((OUT/'controls.json').read_text())['X4']
    for group,d in out['fair'].items():
        for cat in ['same','different']:
            assert {str(k):v for k,v in d[cat].items()}==reference[group][cat]['hist']
    for law,rows in out.items():
        h=sum([r['same']+r['different'] for r in rows.values()],Counter())
        print(law,statistics.median(h.elements()),sum(h[k] for k in range(1,5)),
              sum(r['rapid13'] for r in rows.values()),sum(r['merge'] for r in rows.values()))
    save('returns',dict(rows=out,seconds=time.perf_counter()-t))
if __name__=='__main__':run()
