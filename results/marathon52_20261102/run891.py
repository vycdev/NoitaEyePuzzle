from decision891 import *
from source891 import *
def machine_used():
 total=60+read(D/'FORECAST.json')['M1']['seconds']+sum(read(D/'FORECAST.json')[m]['seconds']for m in ['M2','M3','M4'])+read(D/'NULLS.json')['seconds']+read(D/'CONTROLS.json')['seconds']
 if(D/'PILOT.json').exists():total+=read(D/'PILOT.json')['seconds']
 return total
def run(stage):
 clock(stage+'_before');tic=time.monotonic();assert read(D/'CONTROLS.json')['passed'];freeze=read(D/'FREEZE.json')
 for path,h in freeze['pins'].items():assert sha(D/path)==h,('FROZEN_CODE_CHANGED',path)
 selected=read(D/'SELECTION.json')['selected'];n=128 if stage=='pilot'else 512;base=891400000 if stage=='pilot'else 891500000
 survivors=None
 if stage=='screen':survivors=read(D/'PILOT.json')['surviving_cells']
 remaining=2700-machine_used();assert remaining>0,'MACHINE_TOTAL_CAP';keybatch(n,base,stage+'_keys');rows=[];rejected=collections.Counter();rawattempts=collections.Counter();written=collections.Counter();source_summaries={};audits=[]
 with(G/(stage+'_packets.jsonl')).open('w')as pf,(G/(stage+'_rows.jsonl')).open('w')as rf:
  def emit(p):
   rows.append(p['row']);pf.write(canon(p)+'\n');rf.write(canon(p['row'])+'\n');written[p['row']['cell']]+=1
  for i in range(n):
   assert time.monotonic()-tic<remaining,'MACHINE_TOTAL_CAP'
   clockstage=stage+'_progress'
   A=27 if i%2==0 else 30;ks={m:key(base+i,A,m)for m in ['I_ARC','K_N1']}
   for law in selected:
    active=[m for m in ks if survivors is None or law+'__'+m in survivors]
    if not active:continue
    s=source(law,base+100000+selected.index(law)*1000000+i,i);rawattempts[law]+=s['attempts'];rejected[law]+=s['attempts']-1
    nsource=textnull(s,base+200000+i)if law.startswith('T')else s
    if law.startswith('T'):validate_pair(s,nsource)
    source_summaries.setdefault(law,[]).append(dict(index=i,depth=depths(s['pt']),null_depth=depths(nsource['pt']),forecast=forecast(s['pt']),attempts=s['attempts'],null_attempts=nsource.get('null_attempts',1)))
    for m in active:
     k=ks[m];p=machine_packet(s,k,m,law,i,stage)if law.startswith('M')else makepacket(s,k,m,law,i,stage)
     q=makepacket(nsource,k,m,law,i,stage);q['row']['cell']+='_NULL';q['row']['parent_hash']=p['row']['packet_hash'];q['row']['null_kind']='mechanism_disabled'if law.startswith('M')else'independent_fields';q['row']['null_source_geometry_equal']=geometry(s['pt'])==geometry(nsource['pt']);assert q['row']['null_source_geometry_equal']
     if law.startswith('T'):q['row'].update(null_source_changed=nsource['changed'],null_depth4plus_removed=nsource['depth4plus_removed'])
     p['source']=s;q['source']=nsource;emit(p);emit(q)
   # Independent512 REAL reference; pilot REAL is also fresh128.
   s=real_source('REAL',base+9000000+i,i)
   for m,k in ks.items():emit(makepacket(s,k,m,'REAL',i,stage))
   if i%32==31:
    rf.flush();pf.flush();clock(clockstage,n=i+1,rows=len(rows),seconds=time.monotonic()-tic,machine_seconds_prior=machine_used())
 groups={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})}
 surviving=[c for c,g in groups.items()if not c.startswith('REAL')and not c.endswith('_NULL')and g['S2_band']/g['n']>=.1]
 results=decide(rows,selected);z=dict(**results,groups=groups,seconds=time.monotonic()-tic,machine_seconds_prior=machine_used(),surviving_cells=surviving,stopped={c:'CANNOT_REACH'for c,g in groups.items()if not c.startswith('REAL')and not c.endswith('_NULL')and c not in surviving},source_rejected=dict(rejected),source_attempts=dict(rawattempts),packet_counts=dict(written),source_arithmetic={law:dict(n=len(v),depth4plus=[statistics.mean(sum(r['depth'][b][4:])for r in v)for b in range(5)],null_depth4plus=[statistics.mean(sum(r['null_depth'][b][4:])for r in v)for b in range(5)],forecast={m:dict(S2=statistics.median(sum(r['forecast'][m][:4])for r in v),bins=[statistics.median(r['forecast'][m][b]for r in v)for b in range(5)])for m in ['I_ARC','K_N1']})for law,v in source_summaries.items()})
 write(D/(stage.upper()+'.json'),z);write(G/(stage+'_source_arithmetic.json'),source_summaries);checkpoint(stage+'_complete',seconds=z['seconds'],label=z['label'],surviving_cells=surviving)
if __name__=='__main__':run(sys.argv[1])
