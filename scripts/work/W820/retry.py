from deepen import *


def retry():
    start=cpu()
    prior=json.load((OUT/'whole.json').open())['packets']['eyes']['results']
    pid,d,msgs=next(packets())
    kept={}
    for setting in MENU:
        for A in c.WIDTHS:
            key=label(setting)+'/'+str(A)
            if key not in prior or prior[key][4]!=-1:continue
            i,rule,mode=setting
            base,stop=PAIRS[i]
            B=d[base]
            tr=trace(B,rule,msgs)
            ev=events(tr,stop)
            kept[key]=[]
            for rows in (1,2,3,5,8,16):
                res,tab=deferred([(N,P,mode,83,83-A,ev)],rows,1000,300000000,1000,prog='whole')[0]
                kept[key].append([rows,res])
                print(key,rows,res,flush=True)
                if tab:replay_table(B,rule,mode,stop,tr,msgs,tab)
                if res[4]!=-1:break
    save('retry',dict(cpu=cpu()-start,results=kept))


if __name__=='__main__':
    retry()
