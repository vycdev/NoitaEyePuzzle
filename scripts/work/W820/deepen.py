from defer import *


def deepen(prog,source,options,null_options=None):
    prev=json.load((OUT/(source+'.json')).open())['packets']
    output={}
    for pid,d,msgs in packets():
        if pid!='eyes' and not null_options:continue
        start=cpu()
        kept={}
        for setting in MENU:
            i,rule,mode=setting
            base,stop=PAIRS[i]
            B=d[base]
            for A in c.WIDTHS:
                key=label(setting)+'/'+str(A)
                old_rec=prev[pid]['results'].get(key)
                if old_rec is None or old_rec[4]!=-1:continue
                tr=trace(B,rule,msgs)
                ev=events(tr,stop)
                args=options if pid=='eyes' else null_options
                res,tab=deferred([(N,P,mode,83,83-A,ev)],*args,prog=prog)[0]
                kept[key]=res
                if pid=='eyes':print(key,res,flush=True)
                if tab:replay_table(B,rule,mode,stop,tr,msgs,tab)
        output[pid]=dict(cpu=cpu()-start,results=kept)
        print(pid,output[pid]['cpu'],c.Counter(v[4] for v in kept.values()),flush=True)
        save(prog,dict(options=options,null_options=null_options,packets=output))


if __name__=='__main__':
    prog=sys.argv[1]
    checks(prog)
    if prog=='whole':
        deepen(prog,'steady',(4,1000,300000000,1000),None)
    elif prog=='steady':
        deepen(prog,'price',(4,1000,100000000,100000),None)
    elif prog=='price':
        deepen(prog,'joint',(4,1000,100000000,100000),(3,300,1500000,1500))
    elif prog=='joint':
        deepen(prog,'tight',(24,22,30000000,4000),(20,17,1500000,500))
    else:
        deepen(prog,'defer',(24,20,10000000,1024),(20,14,1000000,128))
