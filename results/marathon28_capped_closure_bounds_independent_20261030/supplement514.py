import json,time,resource
import count514 as c
key=('main',475100000,'SUM83_NULL');q=c.projections()[key]
def run():
 p=c.counter(q['S'],q['H'],375000);r=c.counter(q['S'],q['H'],125000,True,0)
 assert not p['exact'] and r['exact'] and p['states']+r['states']<=500000
 old=next(x for x in c.readlines(c.OLD/'census_main.jsonl') if (x['trial'],x['id'])==(key[1],key[2]));e=c.edges(q['S'],q['H']);w=old['graph']['witnesses'];assert len(w)==len({tuple(x) for x in w})==69
 for x in w:c.verify(x,e)
 L=len({tuple(x) for x in p['witnesses']}|{tuple(x) for x in w});assert L<=r['count']
 return {'L':L,'U':r['count'],'physical_states':p['states'],'relaxed_states':r['states'],'combined_cap':500000}
a=run();b=run();assert a==b
c.write(c.P/'SUPPLEMENT.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'result':a,'replayed_equal':True,'post_exposure':True,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
