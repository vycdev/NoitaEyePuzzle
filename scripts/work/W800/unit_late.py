"""Small necessary test before resolving the remaining null cells."""
from delays import *

def unit(route):
    lib(route)
    orig=json.loads((OUT/'report.json').read_text())['widths']
    out=[]
    tic=time.process_time()
    for (tag,rows,decks),rec in zip(packets(),orig):
        assert tag==rec['tag']
        for idx,u in enumerate(rec['unit']):
            if u>=0:continue
            cell=CELLS[idx]
            t=time.process_time()
            code=[]
            for late in (True,False):
                left=50-(time.process_time()-tic)
                if left<.1:code.append(-1);break
                d=run_one(route,rows,decks,cell,min(left,8),lo=1,ranges=ranges(cell[1],late))
                code.append(d['status'])
                if d['status']!=1:break
            out.append(dict(tag=tag,index=idx,results=code,cpu=time.process_time()-t))
            print(route,tag,idx,code,round(time.process_time()-tic,3),flush=True)
    dump('late_unit_'+route+'.json',out)

if __name__=='__main__':unit(sys.argv[1])
