"""Independent report consumer; no imports from the first consumer."""
import json,collections,statistics,random,pathlib,hashlib,os
D=pathlib.Path(os.environ.get('CENSUS729_REBUILD_ROOT',pathlib.Path(__file__).resolve().parent));G=D/'generated'
roles=['K0','K0_NULL','PAIR_CAGE','PAIR_CAGE_NULL','PAIR_HINGE','PAIR_HINGE_NULL'];floors=['passages','extras','closures','noncommuting','triangle_agreements']; order=['doubles']+floors+['S2_low','S2_high','early','next']
def facts(r):
 h=r['lag_counts'];o=r['opportunities'];s=sum(h[0:32]);a=sum(h[0:4]);b=sum(h[4:8]);da=sum(o[0:4]);db=sum(o[4:8]);f=[r['doubles']!=0,r['passages']<18,r['extras']<13,r['closures']<69 or r['closure_status']=='UNKNOWN',r['noncommuting']<119,r['triangle_agreements']<25 or r['triangle_failures']>0,s<45,s>95,da==0 or 144*a>6*da,db==0 or 144*b<8*db]
 j=not any(f[1:6]);c=not any(f);e=c and r['R']>=363 and r['J']>=111 and r['M']>=252
 return dict(f=dict(zip(order,f)),joint=j,corner=c,E=e,S2=s,early_num=a,early_den=da,next_num=b,next_den=db)
def summary(rows):
 d=[facts(x) for x in rows];marg=collections.Counter();first=collections.Counter();comb=collections.Counter();onset=collections.Counter()
 for x in d:
  f=x['f'];marg.update(k for k in order if f[k]);first[next((k for k in order if f[k]),'pass')]+=1;comb[''.join(str(int(f[k])) for k in floors)]+=1
  if x['joint'] and not any(f[k] for k in ['doubles','S2_low','S2_high']):onset[str(int(f['early']))+str(int(f['next']))]+=1
 def q(k):
  v=sorted(r[k] for r in rows if r[k] is not None);return [v[0],statistics.median(v),v[-1]] if v else None
 return {'n':len(rows),'fail':dict(marg),'first':dict(first),'floor_combinations':dict(comb),'joint':sum(x['joint'] for x in d),'corner':sum(x['corner'] for x in d),'E':sum(x['E'] for x in d),'unknown':sum(x['closure_status']=='UNKNOWN' for x in rows),'capped':sum(x['closure_status']=='AT_LEAST' for x in rows),'conflicts':sum(x['triangle_failures']>0 for x in rows),'s2':[sum(x['S2']<45 for x in d),sum(45<=x['S2']<=95 for x in d),sum(x['S2']>95 for x in d)],'early_counts':[sum(x['early_num'] for x in d),sum(x['early_den'] for x in d)],'next_counts':[sum(x['next_num'] for x in d),sum(x['next_den'] for x in d)],'b':q('b'),'C6':q('C6'),'historical_b_corner':sum(r['b']>=110.904 and x['S2']<=66 for r,x in zip(rows,d)),'historical_triple':sum(r['b']>=110.904 and x['S2']<=66 and r['C6']>=32.5091324 for r,x in zip(rows,d)),'onset_failures_among_joint_band':{str(i)+str(j):onset[str(i)+str(j)] for i in (0,1) for j in (0,1)}}
def main():
 with (G/'primitives.jsonl').open() as f:rows=[json.loads(x) for x in f]
 by={(x['trial'],x['id']):x for x in rows};assert len(by)==len(rows);tr=sorted(t for t,a in by if a=='K0');matched=[t for t in tr if (t,'K0_NULL') in by];assert len(tr)==8192 and len(matched)==512
 scopes={'all':matched,'en':[t for t in matched if by[t,'K0']['language']=='en'],'fi':[t for t in matched if by[t,'K0']['language']=='fi']}
 for t in matched:scopes.setdefault('book_'+str(by[t,'K0']['book']['id']),[]).append(t)
 result={'full':{a:summary([by[t,a] for t in tr]) for a in roles[::2]},'matched':{},'transitions':{},'bootstrap':{}}
 for scope,ts in scopes.items():
  result['matched'][scope]={a:summary([by[t,a] for t in ts]) for a in roles};result['transitions'][scope]={};result['bootstrap'][scope]={};groups={}
  for t in ts:groups.setdefault((by[t,'K0']['language'],by[t,'K0']['book']['id']),[]).append(t)
  rng=random.Random(72920261030);samples=[[x for group in groups.values() for x in rng.choices(group,k=len(group))] for _ in range(2000)]
  for a in roles[::2]:
   n=a+'_NULL';trans={};boot={}; facts_by={(t,z):facts(by[t,z]) for t in ts for z in (a,n)}
   for ev in ['joint','corner']+order:
    def val(t,z):
     x=facts_by[t,z];return x[ev] if ev in ('joint','corner') else x['f'][ev]
    pairs=[(val(t,a),val(t,n)) for t in ts];trans[ev]={str(i)+str(j):sum(p==(bool(i),bool(j)) for p in pairs) for i in (0,1) for j in (0,1)}
    delta={t:int(val(t,a))-int(val(t,n)) for t in ts};draw=sorted(sum(delta[t] for t in sample)/len(ts) for sample in samples);boot[ev]={'difference':sum(delta.values())/len(ts),'percentile95':[draw[50],draw[1949]]}
   result['transitions'][scope][a]=trans;result['bootstrap'][scope][a]=boot
 original=json.loads((D/'CENSUS.json').read_text());assert result==original
 raw=json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n';assert raw==(D/'CENSUS.json').read_text()
 
 # Rebuild every visible Markdown cell from the independently reconstructed values.
 lines=['|Role|n|joint|corner|E|floor failures P/X/C/NC/T|S2 below/inside/above|early / next failures|first failures|','|---|---:|---:|---:|---:|---|---|---|---|']
 for role in roles[::2]:
  for label,x in [(role+' full',result['full'][role])]:
   f=x['fail'];cells=[label,x['n'],x['joint'],x['corner'],x['E'],'/'.join(str(f.get(k,0)) for k in floors),'/'.join(map(str,x['s2'])),str(f.get('early',0))+'/'+str(f.get('next',0)),json.dumps(x['first'],sort_keys=True,separators=(',',':'))];lines.append('|'+'|'.join(map(str,cells))+'|')
 for role in roles[::2]:
  for a in (role,role+'_NULL'):
   x=result['matched']['all'][a];f=x['fail'];cells=[a+' matched',x['n'],x['joint'],x['corner'],x['E'],'/'.join(str(f.get(k,0)) for k in floors),'/'.join(map(str,x['s2'])),str(f.get('early',0))+'/'+str(f.get('next',0)),json.dumps(x['first'],sort_keys=True,separators=(',',':'))];lines.append('|'+'|'.join(map(str,cells))+'|')
 lines+=['','|Role|Event|00|01|10|11|Original minus null; block bootstrap 95%|','|---|---|---:|---:|---:|---:|---|']
 for role in roles[::2]:
  for ev in ('joint','corner','early','next'):
   t=result['transitions']['all'][role][ev];b=result['bootstrap']['all'][role][ev];cells=[role,ev,*[t[str(i)+str(j)] for i in (0,1) for j in (0,1)],str(b['difference'])+' '+str(b['percentile95'])];lines.append('|'+'|'.join(map(str,cells))+'|')
 assert '\n'.join(lines)+'\n'==(D/'TABLES.md').read_text()
 (D/'REBUILD.json').write_text(json.dumps({'status':'PASS','independent_consumer':'rebuild729.py','all_json_fields':'canonical byte equality','all_table_markdown_fields':'byte equality','resamples':2000,'primitives_sha256':hashlib.sha256((G/'primitives.jsonl').read_bytes()).hexdigest()},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
