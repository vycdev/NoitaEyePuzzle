#!/usr/bin/env python3
import json,math,collections,hashlib,time
from pathlib import Path
import physical196 as P
OUT=P.OUT

def compare(x,y,path='',err=None):
 if err is None:err=[]
 if isinstance(y,dict):
  for k,v in y.items():
   if k not in x:err.append([path+'/'+k,'missing'])
   else:compare(x[k],v,path+'/'+k,err)
 elif isinstance(y,list):
  if not isinstance(x,list) or len(x)!=len(y):err.append([path,'length'])
  else:
   for i,(a,b) in enumerate(zip(x,y)):compare(a,b,path+f'/{i}',err)
 elif isinstance(y,(int,float)) and not isinstance(y,bool) and isinstance(x,(int,float)) and not isinstance(x,bool):
  if not math.isclose(x,y,abs_tol=1e-9,rel_tol=1e-10):err.append([path,x,y])
 elif x!=y:err.append([path,x,y])
 return err

def finalize(rows):
 by={(q['score']['trial'],q['score']['id']):q for q in rows}; trials=sorted({s['score']['trial'] for s in rows}); table=[[0,0],[0,0]]; arms=['WH8','WH2','TB3'];floors={a:collections.Counter() for a in arms}; groups=[]
 for t in trials:
  a=by[t,'WH8']['score'];b=by[t,'WH2']['score'];x=int(a['hits']['triangle_agreements']);y=int(b['hits']['triangle_agreements']);table[y][x]+=1
  groups.append({'trial':t,'language':a['language'],'WH8':x,'WH2':y,'TB3':int(by[t,'TB3']['score']['hits']['triangle_agreements'])})
 for q in rows:
  s=q['score'];floors[s['id']].update(k for k,v in s['hits'].items() if v)
 gain,reverse=table[0][1],table[1][0];d=gain+reverse;p=sum(math.comb(d,k) for k in range(gain,d+1))/2**d
 s2=[q['score']['S2'] for q in rows if q['score']['id']=='WH8'];passed=p<=.05 and all(v>=4 for v in floors['WH8'].values()) and len(floors['WH8'])==6 and min(s2)<=66<=max(s2) and all(q['score']['doubles']==0 for q in rows)
 return {'table':table,'gain':gain,'reverse':reverse,'p':p,'WH8_hits':table[0][1]+table[1][1],'WH2_hits':table[1][0]+table[1][1],'floors':{k:dict(v) for k,v in floors.items()},'s2_WH8':[min(s2),max(s2)],'pilot_pass':passed,'groups':groups}

def main():
 # Finalizer fixture includes every contingency cell.
 rows=[]
 for t,(a,b) in enumerate([(0,0),(1,0),(0,1),(1,1)]):
  for arm,val in [('WH8',a),('WH2',b),('TB3',0)]: rows.append({'score':{'trial':t,'id':arm,'language':'en','hits':{k:bool(val) for k in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']},'S2':66,'doubles':0}})
 assert finalize(rows)['table']==[[1,1],[1,1]]
 rows=[json.loads(s) for s in open(OUT/'own_32.jsonl')]; historic=[json.loads(s) for s in open(P.ROOT/'pilot_scores.jsonl')];assert len(rows)==len(historic)==96
 errs=[]
 for i,(a,b) in enumerate(zip(rows,historic)):errs+=compare(a['score'],b,str(i))
 summary=finalize(rows); summary['comparison_errors']=errs;summary['historical_score_fields_compared']=True
 packets=[json.loads(s) for s in open(P.ROOT/'pilot_packets.jsonl')];pairs={(q['trial'],q['id']):q for q in packets};witness=[]
 for g in summary['groups']:
  if g['WH8']==g['WH2']:continue
  for arm in ('WH8','WH2'):
   rec=next(x for x in rows if x['score']['trial']==g['trial'] and x['score']['id']==arm);q=pairs[g['trial'],arm];timelines=[]
   for pt,ct in zip(q['pt'],q['S']):
    _,_,ticks,swaps=P.run(q['key'],pt,ct,True);timelines.append({'ticks':ticks,'swaps':swaps})
   passages=[]
   for h in rec['passages']:
    i,j=h['i'],h['j']; l,r=h['start'],h['end'];m=h['other_start']
    passages.append({'i':i,'j':j,'start':l,'other_start':m,'length':h['length'],'emitted_pairs':list(zip(q['S'][i][l:r],q['S'][j][m:m+r-l])),'i_handoffs':timelines[i]['ticks'],'j_handoffs':timelines[j]['ticks']})
   witness.append({'trial':g['trial'],'arm':arm,'passages':passages,'triangle_witnesses':rec['triangle_witnesses'],'handoffs':timelines})
 (OUT/'discordance_witnesses.json').write_text(json.dumps(witness,separators=(',',':'))+'\n')
 (OUT/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({'summary':{k:v for k,v in summary.items() if k not in ('groups','comparison_errors')},'errors':len(errs)}))
if __name__=='__main__':main()
