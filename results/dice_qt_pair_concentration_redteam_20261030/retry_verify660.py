"""Independent empty-storage reconstruction and replay of regenerated objects."""
import json,math,pathlib,time,sys
from consumers660 import reconstruct
from rebuild660 import rebuild,render
from redteam660 import counts,positions,slices,reduce
from physical660 import verify,null
from pipeline660 import P,G,AR,inputs
from retry660 import stamp

def separate_strata(rows):
 result={}
 for a in sorted({r['arm'] for r in rows}):
  for label in ('0','1-44','45-95','>95'):
   vals=[]
   for r in rows:
    if r['arm']!=a or r['status']!='OK':continue
    v=[x[0] for x in r['v']];n=sum(v);bucket='0' if n==0 else '1-44' if n<45 else '45-95' if n<=95 else '>95'
    if bucket==label:
     vals.append((None,None) if not n else (sum(sorted(v)[-2:])/n,(v[0]+v[34])/n))
   def quartile(i):
    v=sorted(x[i] for x in vals if x[i] is not None)
    return [v[math.ceil(len(v)*p)-1] for p in (.025,.5,.975)] if v else None
   result[a+'/'+label]={'n':len(vals),'undefined':sum(x[0] is None for x in vals),'T2_quantiles':quartile(0),'D2_quantiles':quartile(1)}
 return result

def main():
 label=sys.argv[1] if len(sys.argv)>1 else 'retry'; stamp('retry_independent_rebuild_start');t=time.monotonic();rows=json.loads((G/(label+'_main_rows.json')).read_text());groups=json.loads((P/(label.upper()+'_TABLES.json')).read_text());strata=json.loads((P/(label.upper()+'_S2_STRATA.json')).read_text());intervals=json.loads((P/(label.upper()+'_INTERVALS.json')).read_text());index=json.loads((G/(label+'_main_indices.json')).read_text());md=[];rebuilt={};recons={}
 for s in AR:
  rr=[r for r in rows if r['study']==s];n=128 if s=='dice' else 64;rebuilt[s]=rebuild(rr,AR[s],n);assert rebuilt[s]==groups[s];assert separate_strata(rr)==strata[s];md.append('# '+s+'\n'+render(rebuilt[s]))
  ii=[[(tuple(st),trial) for st,trial in draw] for draw in index[s]];vals=reconstruct(ii,rr,AR[s]);recons[s]={}
  for k,v in vals.items():
   finite=sorted(x for x in v if x is not None);actual={'undefined_draws':len(v)-len(finite),'ci95':None if len(finite)!=len(v) or not v else [finite[math.ceil(len(v)*.025)-1],finite[math.ceil(len(v)*.975)-1]]};assert actual==intervals[s][str(k)],(s,k,actual,intervals[s][str(k)]);recons[s][str(k)]=actual
 assert '\n'.join(md)==(P/(label.upper()+'_TABLE.md')).read_text()
 out=G/(label+'_rebuild_'+('pilot' if len(sys.argv)>2 else 'final'));out.mkdir(exist_ok=False);(out/'tables.json').write_text(json.dumps(rebuilt,sort_keys=True));(out/'intervals.json').write_text(json.dumps(recons,sort_keys=True));(out/'table.md').write_text('\n'.join(md))
 pop,_=inputs();n=0;orig=0;nulls=0
 for s in AR:
  data=G/('regen_'+label+'_main_'+s)/'packets.jsonl';packets=[json.loads(line) for line in data.open()];by=pop[s][1]
  for q in packets:
   assert q==by[q['trial'],q['id']];assert counts(q['S'],positions)==counts(q['S'],slices)
   if q['control']:null(q,by[q['trial'],q['parent_id']]);nulls+=1
   else:verify(q,s);orig+=1
   n+=1
 assert (n,orig,nulls)==(72,56,16)
 (P/(label.upper()+'_REBUILD_'+('PILOT' if len(sys.argv)>2 else 'FINAL')+'.json')).write_text(json.dumps({'status':'PASS','raw_pair_rows':len(rows)*36,'summary_all_language_book_and_strata':'PASS','markdown_bytes':'PASS','2000_draws_all_intervals':'PASS','regenerated_packets':n,'regenerated_original_physical_replay':orig,'regenerated_null_checks':nulls,'seconds':time.monotonic()-t},indent=2)+'\n');stamp('retry_independent_rebuild_end')
if __name__=='__main__':main()
