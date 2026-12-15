"""Minimum local rejection subsets and verification of group comparisons."""
from groups import *

def check(route):
    data=packets()
    group=json.loads((OUT/('groups_'+route+'.json')).read_text())
    out=[]
    lib(route)
    for subset,cap in [(data[-1:],120),(data[:8],30)]:
        start=time.process_time()
        for tag,rows,decks in subset:
            a=time.process_time()
            vals=next(p['cases'] for p in group['packets'] if p['tag']==tag)
            # B with only own bars must imply success without bars in
            # the smaller late problem. B with all bars implies both.
            updated=[]
            for j in (10,11):
                for i,v in enumerate(vals[j]):
                    if v>=0:continue
                    if vals[0][i]==0 or (j==11 and vals[1][i]==0):ans=0
                    elif j==10 and vals[11][i]==1:ans=1
                    else:
                        spans,keep,legal=group['tests'][j]
                        ans=isolate(route,rows,decks,CELLS[i],spans,keep,legal,start+cap,2.)
                    vals[j][i]=ans
                    updated.append([j,i,ans])
            result=sets(route,rows,decks,False,start+cap,add_four=True)
            out.append(dict(tag=tag,resolved=updated,cases=vals,profile=result,cpu=time.process_time()-a))
            print(route,tag,result['checked'],result['rejected'],result['minimal'] if tag=='eyes' else '',
                  round(time.process_time()-start,3),flush=True)
    dump('core_sets_'+route+'.json',out)
if __name__=='__main__':check(sys.argv[1])
