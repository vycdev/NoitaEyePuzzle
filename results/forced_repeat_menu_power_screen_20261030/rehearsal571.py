import json,random,statistics,subprocess,pathlib,datetime,sys
P=pathlib.Path(__file__).resolve().parent
OLD=P.parent/'cross_body_repeat_fixtures_menu_rehearsal_20261030/generated/final'
O=[24,24,24,5,9,5,20,20,20]
names=['cross16','cross24','cross32','cross40','cross48','cross_two_pairs','within_only','identity','551_32','551_36','551_40','551_44','551_48','551_52','551_identity']
keys=['coverage97','coverage300','coverage32','top1','top8','cross_same','long_fraction','long_short','same8','opportunity_ratio','long_count']
def canon(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def shuffle(p,seed):
 r=random.Random(seed);out=[];attempts=[]
 for i,b in enumerate(p):
  for attempt in range(1,10001):
   t=b[O[i]+1:];r.shuffle(t);a=b[:O[i]+1]+t
   if all(x!=y for x,y in zip(a,a[1:])):out.append(a);attempts.append(attempt);break
  else:raise RuntimeError('shuffle cap')
 return out,attempts
def norm(x,refs,key):return (x[key]-statistics.mean(r[key] for r in refs))/max(1,statistics.stdev(r[key] for r in refs))
def run():
 packets=[];items=[];maxatt=0
 for idx,name in enumerate(names):
  x=json.load(open(OLD/(name+'.json')));p=x['positive'];b=x['baseline'];packets.extend((b,p))
  for arm,source in enumerate((b,p)):
   for k in range(16):
    s,att=shuffle(source,561500+idx*100+(0 if x['kind']=='identity' else arm*16)+k);packets.append(s);maxatt=max(maxatt,max(att))
  items.append(x)
 text=''.join('9\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in p) for p in packets)
 proc=subprocess.run([str(P/'generated/scan571')],input=text,text=True,capture_output=True,check=True)
 rows=[dict(zip(keys,map(float,l.split()))) for l in proc.stdout.splitlines()];assert len(rows)==len(packets)
 result={};mismatches=[]
 for idx,x in enumerate(items):
  a=rows[idx*34:idx*34+34];base,pos=a[:2];bs=a[2:18];ps=a[18:34];table={}
  for key in keys[:8]:table[key]={'raw_rise':pos[key]-base[key],'z':norm(pos,ps,key),'detect':norm(pos,ps,key)>=2}
  for key,raw in [('top8_z','top8'),('top8_z_contrast','cross_same')]:table[key]={'raw_rise':norm(pos,ps,raw)-norm(base,bs,raw),'z':norm(pos,ps,raw),'detect':norm(pos,ps,raw)>=2}
  for key in table:
   if canon(x['table'][key])!=canon(table[key]):mismatches.append([x['id'],key,x['table'][key],table[key]])
  lz=norm(pos,ps,'long_count');bz=norm(base,bs,'long_count');result[x['id']]={'long_count_z':lz,'long_count_z_rise':lz-bz,'detect':lz>=2}
 for name in ['cross32','cross40','cross48','cross_two_pairs']:
  if not result[name]['detect']:mismatches.append([name,'long_count_z expected detect',result[name]])
 if result['within_only']['long_count_z']>0:mismatches.append(['within_only','expected <=0'])
 for name in ['identity','551_identity']:
  if result[name]['long_count_z_rise']!=0:mismatches.append([name,'identity expected zero'])
 out={'expected':'all ten original fixture tables exactly canonical-equal; long_count_z positive controls detect; within-only <=0; identity rises 0','fixture_results':result,'max_shuffle_proposals':maxatt,'original_table_mismatches':mismatches,'fixture_count':len(items),'status':'PASS' if not mismatches else 'FAILED_CONTROL'}
 (P/'CONTROLS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True));return not mismatches
if __name__=='__main__':sys.exit(0 if run() else 1)
