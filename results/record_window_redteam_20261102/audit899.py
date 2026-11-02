"""Step899 partial independent audit. Explicitly cannot certify undefined CMm5.
No original observer/source/return code is imported or called.
"""
from __future__ import annotations
import collections, ctypes, datetime, hashlib, json, math, os, pathlib, time
from rebuild899 import late5, floor
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'
L=ctypes.CDLL(str(G/'observer899.dylib'))
I=ctypes.c_int
for name in ['literal_map','returns899','depths899']:
 getattr(L,name).argtypes=[ctypes.POINTER(I)]*3

def pack(pt):
 vals=[x for s in pt for x in s]
 return (I*len(vals))(*vals),(I*len(pt))(*map(len,pt))

def source(pt):
 a,n=pack(pt);o=(I*6)();L.literal_map(a,n,o)
 M,R,J,largest,unused,conf=map(int,o)
 d=(I*5)();L.depths899(a,n,d)
 return {'MAPW':M>=12 and largest<=5 and unused>=2 and bool(conf) and 327<=R<=399 and 100<=J<=122,
         'text_M':M,'text_R':R,'text_J':J,'text_largest':largest,'deep4plus':list(d)}

def observe(pt):
 a,n=pack(pt);o=(I*82)();L.returns899(a,n,o)
 lag=list(o)[:64];bins=[sum(lag[l-1:h]) for l,h in [(1,4),(5,8),(9,16),(17,32),(33,64)]]
 s2=sum(lag[:32]);yes,why=late5(s2,bins);g=list(o)[64:75]
 return {'S2':s2,'bins':bins,'lag':lag,'gap_counts':g,'doubles':o[75],
         'LATE5':yes,'first_fail':why,'JOINT51':yes and 2<=g[0]<=8 and 3<=g[1]<=15 and 18<=g[2]<=34}

def checkpoint(stage,machine=0,**rest):
 now=datetime.datetime.now(datetime.timezone.utc)
 row={'utc':now.isoformat(),'stage':stage,'charged_awake_seconds':(now-datetime.datetime(2026,11,2,11,43,tzinfo=datetime.timezone.utc)).total_seconds(),'machine_seconds':machine,**rest}
 if row['charged_awake_seconds']>=10800:raise RuntimeError('awake cap')
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')

def cross():
 checkpoint('STAGE1A_PARTIAL_BEFORE')
 t=time.monotonic();groups={};first=[];fields=collections.Counter();total=0;unexpected={}
 rowsfile=G/'cross_rows.jsonl'
 with rowsfile.open('w') as out:
  for stage in ['study','untouched']:
   path=P.parent/'record_window_20261102'/'generated'/f'{stage}_packets.jsonl'
   for line_number,line in enumerate(path.open(),1):
    p=json.loads(line);expected=p['row'];s=source(p['pt']);o=observe(p['S']);o.update(s);o['joint_map_late']=o['MAPW'] and o['LATE5']
    key=(stage,expected['cell']);g=groups.setdefault(key,{'n':0,'events':collections.Counter(),'expected_events':collections.Counter(),'field_disagreements':collections.Counter(),'first_fail':collections.Counter(),'language':collections.defaultdict(lambda:collections.Counter())})
    g['n']+=1;total+=1;g['first_fail'][o['first_fail']]+=1
    for k in ['MAPW','LATE5','JOINT51','joint_map_late']:
     g['events'][k]+=int(o[k]);g['expected_events'][k]+=int(expected[k]);g['language'][expected['language']][k]+=int(o[k])
    g['language'][expected['language']]['n']+=1
    for k,v in o.items():
     if k not in expected:unexpected[k]=True;continue
     if v!=expected[k]:
      fields[k]+=1;g['field_disagreements'][k]+=1
      if len(first)<16:first.append({'file':str(path.relative_to(P.parent.parent)),'line':line_number,'stage':stage,'cell':expected['cell'],'index':expected['index'],'field':k,'new':v,'saved':expected[k]})
    out.write(json.dumps({'stage':stage,'cell':expected['cell'],'index':expected['index'],'language':expected['language'],**o},separators=(',',':'))+'\n')
    if total%2048==0:print(f'cross {total}: {dict(fields)}',flush=True)
 checkpoint('STAGE1A_PARTIAL_CHECKPOINT',time.monotonic()-t,packets=total)
 result={'status':'PARTIAL_NOT_A_COMPLETED_CROSS_OBSERVER','reason':'CMm5 exact original algebra and named-map exceptions not specified in permitted pre-rebuild prose; no complete observer instantiated','packets':total,'machine_seconds':time.monotonic()-t,'fields_checked':list(o),'disagreements':dict(fields),'first_differences':first,'cells':{f'{a}/{b}':v for (a,b),v in groups.items()},'not_recomputed':['CMm5'],'no_legacy_source_or_observer_code_read':True,'no_observer_bug_label_credit':True}
 (P/'CROSS_OBSERVER.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='cells'},indent=2),flush=True)

if __name__=='__main__':cross()
