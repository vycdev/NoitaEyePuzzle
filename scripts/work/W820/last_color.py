from color import *


def main():
    before=cpu()
    pid,d,msgs=next(packets())
    records=json.load((OUT/'color.json').open())['packets'][pid]['results']
    key,=[k for k,v in records.items() if v[1]!=v[2]]
    a,q,k=key.split('/')
    i,rule,mode=next(setting for setting in MENU if label(setting)==k)
    base,stop=PAIRS[i]
    B=d[base]
    tr=trace(B,rule,msgs)
    ev=events(tr,stop)
    tab=search([(N,P,mode,int(q),83-int(a),ev)],50000)[0][1]
    graph=conflicts(83,ev,tab,mode)
    res,cols=color([graph],10000000,30000)[0]
    validate(tab[1],ev,cols,B,rule,mode,stop,tr,msgs)
    print(key,res,cpu()-before)
    save('last_color',dict(code=key,results=res,cpu=cpu()-before))


if __name__=='__main__':main()
