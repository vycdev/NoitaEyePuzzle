"""Static Noita puzzle placement audit; no executable is run."""
from pathlib import Path
import datetime, json, time
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/eye_counter_retry_987_20261103'
GEN=OUT/'generated'
OLD=ROOT/'results/eye_counter_trace_20261103'
START=datetime.datetime.fromisoformat('2026-11-03T21:18:00+00:00')
def dump(path,obj):
 path.write_text(json.dumps(obj,indent=2,sort_keys=False)+'\n')
def pack_records(records):
 """Lossless compact receipt table; the presence mask preserves absent/null."""
 columns=list(dict.fromkeys(k for r in records for k in r));rows=[];dictionaries={}
 for k,column in enumerate(columns):
  values=[r[column] for r in records if column in r];unique=[];lookup={};indices=[]
  for v in values:
   key=json.dumps(v,sort_keys=True,separators=(',',':'))
   if key not in lookup:lookup[key]=len(unique);unique.append(v)
   indices.append(lookup[key])
  oldsize=sum(len(json.dumps(v,separators=(',',':'))) for v in values)
  newsize=len(json.dumps(unique,separators=(',',':')))+sum(len(str(i))+1 for i in indices)+len(column)+20
  if newsize<oldsize:dictionaries[str(k)]=unique
 lookups={k:{json.dumps(v,sort_keys=True,separators=(',',':')):j for j,v in enumerate(vs)} for k,vs in dictionaries.items()}
 for r in records:
  mask=sum(1<<k for k,c in enumerate(columns) if c in r)
  values=[]
  for k,column in enumerate(columns):
   if column not in r:continue
   value=r[column]
   if str(k) in lookups:value=lookups[str(k)][json.dumps(value,sort_keys=True,separators=(',',':'))]
   values.append(value)
  rows.append([mask,values])
 return dict(encoding='presence-mask-and-values-v1',columns=columns,dictionaries=dictionaries,rows=rows)
def unpack_records(table):
 if isinstance(table,list):return table
 if not isinstance(table,dict) or table.get('encoding')!='presence-mask-and-values-v1':return table
 out=[]
 for mask,values in table['rows']:
  keys=[(k,c) for k,c in enumerate(table['columns']) if mask&(1<<k)];assert len(keys)==len(values)
  out.append({c:table.get('dictionaries',{})[str(k)][v] if str(k) in table.get('dictionaries',{}) else v for (k,c),v in zip(keys,values)})
 return out
def load_census(build):
 o=json.loads((OUT/('CENSUS_'+build+'.json')).read_text())
 for key in ['accesses','range_copy_candidates','singleton_accesses','getter_calls']:
  o[key]=unpack_records(o[key])
 return o
def elapsed():
 m=json.loads((GEN/'clock_origin.json').read_text());return time.monotonic()-m['monotonic_origin']
def clock(stage,**kw):
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic(),elapsed_awake_seconds=round(elapsed(),3),**kw)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True)
 if row['elapsed_awake_seconds']>=12600:raise RuntimeError('3.5-hour task cap')
BUILDS={
 'october':dict(folder='oct2020',field=0xb8,slot=0xe5371c,getter=0x4371e0,ctor=0x5bc6d0,zero=0x5bc846,placement=0x5a8d40,test=0x5a8dc0,done=[0xe43994,0xe43982],done_stores=[0x97ae03,0x97aea0],reset=0x97ac70,size=0x198),
 'current':dict(folder='current',field=0xc0,slot=0x122374c,getter=0x439bb0,ctor=0x635c20,zero=0x635da6,placement=0x61fe80,test=0x61ff00,done=[0x120740e,0x120740d],done_stores=[0xb0a72f,0xb0a7d8],reset=0xb0a570,size=0x1a0)}
