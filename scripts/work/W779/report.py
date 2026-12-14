"""Reproduce the prefix proof by lockstep support updates and summarize fork histograms."""
import hashlib
from common import *


def verify_horizons(wires,decks,mask):
    bank=keybank()
    index,space=np.indices((90,82))
    shape=(90,82)
    expected=json.loads((OUT/'proof.json').read_text())
    hist=np.zeros((9,3,H+1),'i8')
    for label,deck,frame,rows,(f,inv) in packets(wires,decks,mask):
        for p,row in enumerate(rows):
            seen=np.zeros((90,82,82),bool)
            seen[index,space,space]=True
            n=np.ones(shape,dtype='i4')
            b=np.zeros_like(n)
            count=np.zeros((3,H+1),'i4')
            for t,y in enumerate(row):
                x=(inv[b,y].astype('i4')-bank[index,t-b])%82
                new=~seen[index,space,x]
                for i,cap in enumerate((27,30,37)):
                    count[i,t+1]=np.count_nonzero(new & (n==cap))
                n+=new
                seen[index,space,x]=True
                b[x==space]=t+1
                if n.min()>37:
                    break
            assert np.all(count.sum(axis=1)==7380)
            assert [int(np.flatnonzero(c)[-1]) for c in count]==expected['per_packet'][label][p]
            hist[p]+=count
    for p,counts in enumerate(hist):
        for i,col in enumerate(counts):
            t=int(np.flatnonzero(col)[-1])
            assert [t,int(col[t])]==expected['summary'][K.PANELS[p]][i]
    return hist.tolist()


def summaries():
    rows=json.loads((OUT/'forks.json').read_text())['hist']
    record={}
    for tag,hist in rows.items():
        lang,mode,stop,frame,o=tag.split('/')
        reader='SD' if frame.startswith('c') else frame[-2:]
        for name in [lang+'/'+reader,lang+'/'+reader+'/'+mode,tag]:
            record.setdefault(name,np.zeros((4,41),dtype=int))
            record[name]+=hist
    return {name:[[int(v.sum()),int(np.searchsorted(v.cumsum(),v.sum()//2)+1),
                  int(v[:4].sum()),int(v[-1])] for v in table] for name,table in record.items()}


if __name__=='__main__':
    t0=time.process_time()
    w,d=init()
    counts=verify_horizons(w,d,masks())
    paths=['controls','trial','damage','switch','pairs','single','period','charts','free','outer','age','proof','report','common']
    files=[HERE/(p+'.py') for p in paths]
    for p in ['held','damage','switch','pairs','single','period','charts','free','outer','age']:
        files.extend([HERE/(p+'.cpp'),GEN/(p+'.dylib')])
    files.extend([ROOT/p for p in [
        'data/derived/messages.json','data/derived/trigrams.csv','results/work/W671/deck.json',
        'data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt',
        'scripts/work/W709/w709lib.py','scripts/work/W720/w720lib.py','scripts/work/W721/w721lib.py',
        'scripts/work/W735/w735lib.py','scripts/work/W773/w773lib.py']])
    manifest={str(p.relative_to(ROOT)):[p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()] for p in files}
    save('audit.json',dict(cpu=time.process_time()-t0,hist=counts,files=manifest,forks=summaries()))
    print('Audit CPU',time.process_time()-t0)
