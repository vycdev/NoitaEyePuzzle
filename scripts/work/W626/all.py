from flex import *
import flex as mod
anchors=[(-1,22),(-1,24),(1,44),(-1,24),(1,2),(-1,27),(1,33),(1,34),(1,4)]

def scan(name,call,verify=False):
    start=perf_counter()
    count=tests(call)
    yy=eyes()[1]
    rows={}
    if verify:ref=json.loads((OUT/'all.json').read_text())['rows']
    for lang in BOOKS:
        vv=verse(lang)
        plants(call,lang,vv)
        for k,(step,i) in enumerate(anchors):
            if k==4:continue
            y=yy[k][::step]
            for d in (0,1):
                key=lang+PANELS[k]+str(d)
                block=[]
                for h,words in enumerate(vv):
                    if perf_counter()-start>1200:break
                    w=words[::-1] if d else words
                    z=call(w,y[i:])
                    if z[0]==1:z.extend(call(w,y))
                    block.append(z)
                    if verify and z[0]!=-1 and ref[key][h][0]!=-1:
                        assert z[::2][:2]==ref[key][h][::2][:2]
                        if z[0]==1 and min(z[3],ref[key][h][3])>=0:assert z[3::2]==ref[key][h][3::2]
                rows[key]=block
                print(key,len(block),sum(r[1] for r in block),Counter((r[0],r[3] if len(r)>3 else 0) for r in block),round(perf_counter()-start,2),flush=True)
                save(name,dict(elapsed=perf_counter()-start,tiny=count,rows=rows))
if __name__=='__main__':
    mod.flexlib=CDLL(str(TMP/'all.dylib'))
    scan('all',run)
