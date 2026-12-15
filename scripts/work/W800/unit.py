"""Complete unfinished unit decisions within the original cumulative limits."""
from widths import *

def unit(route):
    original=json.loads((OUT/('widths_'+route+'.json')).read_text())
    cache={}
    out=[]
    for (tag,rows,decks),packet in reversed(list(zip(packets(),original['packets']))):
        assert tag==packet['tag']
        tic=time.process_time()
        values=[]
        for cell,record in zip(CELLS,packet['cases']):
            stop,frame,inv=cell
            key=('eyes' if tag.startswith('heads') else tag,cell,record['first_bad'])
            if key not in cache:
                status=record['unit']
                if status<0:
                    d=run_one(route,rows,decks,cell,25 if tag=='eyes' else 4,lo=1,ranges=all_runs(frame))
                    status=d['status']
                cache[key]=status
            values.append(cache[key])
        out.append(dict(tag=tag,status=values,cpu=time.process_time()-tic))
        if not tag.startswith('heads'):print(route,tag,values,out[-1]['cpu'],flush=True)
    dump('unit_'+route+'.json',list(reversed(out)))
if __name__=='__main__':unit(sys.argv[1])
