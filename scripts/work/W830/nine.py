"""Follow-up 5 extension. Only the nine known deal positions are fixed."""
from anchors import *

def study(mode,which,seconds):
    models=menu()[0]
    if which!='all': models=[m for m in models if m.name.startswith(which+'.')]
    rows,_=old.common.messages()
    a=30
    _,starts,_=books()[a]
    rem=[seconds,seconds]
    data={}
    cache={}
    for tag,rr,head in packets(rows):
        if mode=='extra' and tag!='matched':continue
        if mode=='time' and (tag not in ('matched',) and not tag.startswith('labels')):continue
        if mode=='full' and tag!='full': continue
        if mode=='controls' and tag=='full':continue
        if mode in ('time','extra'):
            subset=starts[:32] if tag!='matched' else [starts[len(starts)*j//256] for j in range(256)]
        else:
            subset=starts if tag=='full' else starts[:1000]
        before=rem[:]
        saved={}
        for m in models:
            for f in (1,3):
                name=m.name+f'/c{f}'
                key=(m.b[74:],m.s,m.q,m.steps,rr[0][f:f+64],rr[6][f:f+64],len(subset))
                if key not in cache:
                    result=one(tag,rr,head,m,f,a,74,subset,rem,[0,1],mode in ('time','extra'),mode!='time')
                    cache[key]=result
                else:
                    assert tag=='matched' or tag.startswith('head')
                    result=cache[key]
                saved[name]=result
                if mode=='full':
                    (TMP/('nine_'+which+'_checkpoint.json')).write_text(json.dumps(
                        dict(cpu=[u-v for u,v in zip(before,rem)],cells=saved)))
                if mode in ('full','extra'):
                    print(name,[v[1] for v in result],rem,flush=True)
        data[tag]=dict(cpu=[u-v for u,v in zip(before,rem)],cells=saved)
        save('nine_'+mode+'_'+which,data)
        print(tag,data[tag]['cpu'],rem,flush=True)

if __name__=='__main__': study(sys.argv[1],sys.argv[2],float(sys.argv[3]))
