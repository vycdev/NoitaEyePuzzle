from join import *
from combinecheck import replay

def main():
    start=perf_counter()
    count=controls(replay)
    ref=json.loads((OUT/'join.json').read_text())
    y=eyes()[1][4]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plants(replay,lang,[extra(w) for w in vv])
        for d in (0,1):
            key=lang+str(d)
            block=[]
            for h,w in enumerate(vv,1):
                r=ref['rows'][key][h-1]
                if r[0]:
                    block.append(None)
                    continue
                t=replay(extra(w[::-1] if d else w),y,lambda *v:1)
                assert t[0]==0 and t[2:]==r[2:]==[0,r[3]]
                block.append(t)
                if h%10==0:print(key,h,sum(a[1] for a in block if a),flush=True)
            rows[key]=block
    save('joincheck',dict(elapsed=perf_counter()-start,tiny=count,plants=24,rows=rows))
if __name__=='__main__':
    main()
