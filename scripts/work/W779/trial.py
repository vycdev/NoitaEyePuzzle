"""Run both primary menus on a packet with identical settings for controls."""
from common import *


def trial(name,wires,decks,mask):
    t0=time.process_time()
    bank=keybank()
    normal=(bank.astype(int)-bank[:,0,None])%82
    assert len({tuple(k) for k in normal})==90
    lengths={}
    settings=[]
    for i,word in enumerate(WORDS):
        for lang,dense in product(range(2),repeat=2):
            settings.append((chart(lang,word,dense),bank[i]))
    assert len({(tuple(sorted(x.items())),bytes(k)) for x,k in settings})==32
    skipped=[]
    full=[]
    decisions={}
    failures={}
    hists=np.zeros((2,83),dtype=int)
    for packet,deck,frame,rows,maps in packets(wires,decks,mask):
        if rows is None:
            skipped.append(packet)
            continue
        lengths[packet]=[]
        for j,(x,k) in enumerate(settings):
            vals=[]
            for p,(row,w) in enumerate(zip(rows,wires)):
                text=literal(row,*maps,x,k)
                enc=ranks(text,x,k,maps[0])
                assert enc==row[:len(text)]
                assert physical(deck,frame,w[:start(frame)],enc)==w[:start(frame)+len(text)]
                if len(row)==len(text):
                    full.append((packet,j,p,text))
                vals.append(len(text))
            lengths[packet].append(vals)
        stats=support(rows,maps,bank)
        decisions[packet]=stats[:,:,0].min(axis=1).tolist()
        failures[packet]=stats[:,:,1].max(axis=1).tolist()
        for grp,a in enumerate((stats[:8],stats[8:])):
            hists[grp]+=np.bincount(a[:,:,0].ravel(),minlength=83)
    ll=np.array(list(lengths.values())).reshape(-1,9)
    result=dict(cpu=time.process_time()-t0,skipped=skipped,full=full,
                joint=int(ll.min(axis=1).max()),total=int(ll.sum(axis=1).max()),
                single=int(ll.max()),prefixes=int(ll.sum()),legal=int(ll.size),
                hist=hists.tolist(),minima=[int(np.flatnonzero(hist)[0]) for hist in hists],
                max_first=max(map(max,failures.values())))
    if name=='eyes':
        save('literal.json',lengths)
        save('decision.json',dict(minimum=decisions,latest_first_failure=failures))
        save('eyes.json',result)
    return result


if __name__=='__main__':
    wires,decks=init()
    mask=masks()
    cases={}
    if sys.argv[1]=='controls':
        for name,w,d in nulls(wires,decks):
            value=trial(name,w,d,mask)
            cases[name]=value
            if len(cases)%10==1 or value['full']:
                print(name,value['cpu'],value['minima'],value['full'],flush=True)
        save('nulls.json',cases)
    else:
        assert sys.argv[1]=='eyes'
        assert len(json.loads((OUT/'nulls.json').read_text()))==115
        print(trial('eyes',wires,decks,mask))
