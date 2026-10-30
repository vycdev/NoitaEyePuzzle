"""LATE_DESCRIPTIVE: complete both directions of the common-null band census.
No verdict, rank, kill, allocation or threshold consumes this table.
"""
from analysis741 import *
from controls739 import primitive,adapt,coherent
import copy

def census(rs):
 by={(r['id'],r['trial']):r for r in rs};out=[]
 for a in ['K0',*ARMS]:
  tt=sorted(t for id,t in by if id==a+'_NULL')
  if not tt:continue
  bins=collections.defaultdict(collections.Counter);av=[];nv=[]
  for t in tt:
   x,y=by[a,t],by[a+'_NULL',t];A=45<=x['S2']<=95;N=45<=y['S2']<=95;z=bins[A,N];z['n']+=1;z['arm_only_corner']+=bool(x['group_corner']) and not y['group_corner'];z['null_only_corner']+=bool(y['group_corner']) and not x['group_corner'];z['both_corner']+=bool(x['group_corner']) and bool(y['group_corner']);z['neither_corner']+=not x['group_corner'] and not y['group_corner'];av.append(x['S2']);nv.append(y['S2'])
  out.append(dict(arm=a,n=len(tt),originalS2=qs(av),nullS2=qs(nv),cells=[dict(original_in_band=x,null_in_band=y,**bins[x,y]) for x,y in itertools.product((False,True),repeat=2)]))
 return dict(table_status='LATE_DESCRIPTIVE',verdict_role=False,arms=out)

def render(z):
 out=['LATE_DESCRIPTIVE — no verdict/rank/kill consumer.','', '|Arm|Original band|Null band|n|Arm-only corner|Null-only corner|Both|Neither|','|---|---|---|---:|---:|---:|---:|---:|']
 for a in z['arms']:
  for c in a['cells']:out.append('|'+ '|'.join(map(str,[a['arm'],c['original_in_band'],c['null_in_band'],c.get('n',0),c.get('arm_only_corner',0),c.get('null_only_corner',0),c.get('both_corner',0),c.get('neither_corner',0)]))+'|')
 return '\n'.join(out)+'\n'

def run():
 clock('late_descriptive_null_band_before',True);good=next(r for r in primitive('CANDIDATE',ARMS[0]) if r['E']);rr=[]
 for t,(sa,sn) in enumerate(itertools.product((44,45,95,96),repeat=2)):
  for id,s2 in ((ARMS[0],sa),(ARMS[0]+'_NULL',sn)):
   p=copy.deepcopy(good);p['id']=id;p['trial']=t;p['lag_counts']=[0]*64;p['lag_counts'][0]=4;p['lag_counts'][4]=11
   for k in range(s2-15):p['lag_counts'][8+k%24]+=1
   p=adapt(p);coherent(p);rr.append(p)
 fixture=census(rr);c=collections.Counter()
 for q in fixture['arms'][0]['cells']:c.update({f:q.get(f,0) for f in ('arm_only_corner','null_only_corner','both_corner','neither_corner')})
 assert set(c.values())=={4} and sum(c.values())==16
 empty=G/'late_null_band_empty';empty.mkdir(exist_ok=False);files=[]
 for stage in ('pilot','main'):
  path=G/stage/'rows.jsonl'
  if not path.exists():continue
  rs=list(rows(path));z=census(rs);save(stage.upper()+'_NULL_BAND_CROSS.json',z);(D/(stage.upper()+'_NULL_BAND_CROSS.md')).write_text(render(z));zz=census(json.loads(json.dumps(rs)));save(stage.upper()+'_NULL_BAND_CROSS.json',zz,empty);(empty/(stage.upper()+'_NULL_BAND_CROSS.md')).write_text(render(zz));assert z==zz
  for suffix in ('.json','.md'):
   p=D/(stage.upper()+'_NULL_BAND_CROSS'+suffix);q=empty/p.name;assert load(p)==load(q) if suffix=='.json' else p.read_bytes()==q.read_bytes();files.append(pin(p))
 save('LATE_DESCRIPTIVE_TABLES.json',dict(status='LATE_DESCRIPTIVE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),reason='Complete both directions of arm/null corner discordance against both band states; supplements pretested NULL_COMMON table only',no_verdict_effect=True,fixture='16 primitive pairs cover44/45/95/96; each corner discordance/concordance count4',empty_rebuild_canonical=True,files=files));c=load(D/'CONTROL_CHECKLIST.json');c['late_descriptive']=['common-null two-direction band cross-census'];c['items'].append(dict(name='common-null two-direction band cross-census',role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt='LATE_DESCRIPTIVE_TABLES.json',no_verdict_effect=True));save('CONTROL_CHECKLIST.json',c);clock('late_descriptive_null_band_checkpoint',True)
if __name__=='__main__':run()
