"""Serial, source-only pilot/main; no Eye loader. Each cell bounded to 45 minutes."""
import collections,json,pathlib,time,math,sys
import rebuild892 as r
from clock892 import clock,P
G=P/'generated'
CELLS=['C1','G3L','C1_NULL','G3L_NULL','PROSE','UNTOUCHED']
def write(name,x):(P/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def summary(rows,elapsed):
 out={'n':len(rows),'MAPW':sum(x['MAPW'] for x in rows),'minus_conf':sum(x['minus_conf'] for x in rows),'minus_RJ':sum(x['minus_RJ'] for x in rows),'minus_both':sum(x['minus_both'] for x in rows),'seconds':elapsed,'class_histogram':dict(sorted(sum((collections.Counter(x['metrics']['hist']) for x in rows),collections.Counter()).items(),key=lambda kv:int(kv[0]))),'languages':{}}
 for lang in ['en','fi']:
  rr=[x for x in rows if x['language']==lang];out['languages'][lang]={'n':len(rr),'MAPW':sum(x['MAPW'] for x in rr),'books':dict(collections.Counter(str(x['book']) for x in rr))}
 out['source_proposals']=sum(x.get('proposals',0) for x in rows);out['source_rejections']=sum(x.get('source_rejections',0) for x in rows);out['framing_retries']=sum(x.get('framing_retries',0) for x in rows);out['packing_rejections']=sum(x.get('packing_rejections',0) for x in rows)
 if out['source_proposals']:
  out['rejection_rate']=out['source_rejections']/out['source_proposals'];out['conditioning_price_bits']=-math.log2(1-out['rejection_rate'])
 else:out['rejection_rate']=None;out['conditioning_price_bits']=None
 out['per_block_class_histograms']='generated/'+rows[0]['namespace']+'/'+rows[0]['cell']+'.jsonl'
 return out

def cell_rows(cell,n,namespace,books):
 start=time.monotonic();rows=[];folder=G/namespace;folder.mkdir(exist_ok=True)
 parentfile=folder/(cell.removesuffix('_NULL')+'.jsonl')
 parents=(json.loads(line) for line in parentfile.open()) if cell.endswith('_NULL') else None
 with (folder/(cell+'.jsonl')).open('w') as f:
  for i in range(n):
   if time.monotonic()-start>=2700:raise TimeoutError('45-minute cell budget: '+cell)
   if cell.endswith('_NULL'):s=r.null(next(parents)['source'],namespace)
   else:s=r.generate('PROSE' if cell=='UNTOUCHED' else cell,i,namespace,books,untouched=cell=='UNTOUCHED')
   m,w=r.count(s['texts']);m['hist']={str(k):v for k,v in m['hist'].items()}
   row={'cell':cell,'namespace':namespace,'index':i,'language':s['language'],'book':s['book'],'metrics':m,'windows':w,'MAPW':r.passes(m),'minus_conf':r.passes(m,conf=False),'minus_RJ':r.passes(m,rj=False),'minus_both':r.passes(m,conf=False,rj=False),'source':s,**{k:s.get(k,0) for k in ['proposals','source_rejections','framing_retries','packing_rejections']}}
   rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
   if (i+1)%256==0:clock(namespace+'_progress',cell=cell,n=i+1,seconds=time.monotonic()-start)
 return rows,time.monotonic()-start

def power(n):
 import numpy as np
 from scipy.stats import binom
 # Exact enumeration under independent Bin(n,.08) and Bin(2048,.16), using
 # the same uncorrected pooled two-proportion test as the final consumer.
 x=np.arange(n+1);px=binom.pmf(x,n,.08);prob=0.
 for y,py in enumerate(binom.pmf(np.arange(2049),2048,.16)):
  pp=(x+y)/(n+2048);v=pp*(1-pp)*(1/n+1/2048)
  z=np.divide(x/n-y/2048,np.sqrt(v),out=np.zeros(n+1),where=v>0)
  prob+=py*px[abs(z)>2.5758293035489004].sum()
 return {'alternative':[.08,.16],'sizes':[n,2048],'alpha':.01,'two_sided_rejection_probability':float(prob),'method':'exact joint binomial summation using pooled z critical value'}

def run(namespace,n):
 clock(namespace+'_before',n=n);books=r.Books();tables={};allrows={}
 assert json.loads((P/'CONTROLS.json').read_text())['pass']
 for cell in CELLS:
  clock(namespace+'_cell_before',cell=cell);rows,elapsed=cell_rows(cell,n,namespace,books);tables[cell]=summary(rows,elapsed);allrows[cell]=rows
  clock(namespace+'_cell_complete',cell=cell,MAPW=tables[cell]['MAPW'],n=n,seconds=elapsed)
  write(namespace.upper()+'_CHECKPOINT.json',{'tables':tables})
 label=r.final_label(tables,pilot=namespace=='pilot')
 out={'status':'COMPLETE','namespace':namespace,'n':n,'tables':tables,'label':label,'comparisons':{k:r.two_proportion(tables[k]['MAPW'],n,*v) for k,v in r.REFERENCE.items()}}
 if namespace=='pilot':
  worst=max(v['seconds']*2048/n for v in tables.values());out['main_n']=1024 if worst>2700 else 2048;out['forecast_seconds_per_cell']={k:v['seconds']*out['main_n']/n for k,v in tables.items()};out['power']={str(nn):power(nn) for nn in [1024,2048]};write('PILOT.json',out)
 else:write('MAIN_TABLES.json',out)
 clock(namespace+'_complete',label=label)
 print(json.dumps({'label':label,'counts':{k:v['MAPW'] for k,v in tables.items()},'comparisons':out['comparisons']},indent=2))
 return out
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]))
