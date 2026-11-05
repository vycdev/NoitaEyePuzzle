from sp1083_source import *
def packet(ct):return str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
def run(ct,arm,label,cap=180,limit=4096,n=83,A=27,fixed=None,gauge=True,fixed_star=False):
 clock('before_call',arm=arm,label=label,cap=cap);ip=G/'inputs'/f'{label}.txt';op=G/'outputs'/f'{label}.json';data=packet(ct)
 if fixed_star:
  data=' '.join(str(pow((r[0]-s)%n,-1,n))for s,r in enumerate(fixed))+'\n'+data;args=[str(G/'star'),'FIXED',str(n),str(A),str(cap),str(limit),'0']
 elif fixed is None:args=[str(G/'star'),arm,str(n),str(A),str(cap),str(limit),str(int(gauge))]
 else:
  data='\n'.join(' '.join(map(str,row))for row in fixed)+'\n'+data;args=[str(G/'fixed'),'TABLE','free',str(cap),str(limit),str(n),str(A)]
 ip.write_text(data);tick=time.monotonic()
 with numerical_slot():
  try:p=subprocess.run(args,input=data,text=True,capture_output=True,timeout=cap+10,check=True);obj=json.loads(p.stdout)
  except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[])
 if fixed is not None:
  for w in obj['witnesses']:w['c']=[(row[0]-s)%n for s,row in enumerate(fixed)]
 write(op,obj);call=dict(arm=arm,label=label,n=n,A=A,cap=cap,storage_cap=limit,seconds=time.monotonic()-tick,status=obj['status'],classes=len(obj['witnesses'])if obj['status']=='COMPLETE'else None,saved_classes=len(obj['witnesses']),input=pin(ip),output=pin(op),binary=pin(Path(args[0])),search={k:obj[k]for k in ['nodes','star_candidates','hall_calls','leaves','max_depth','min_open_glyphs','last_depth','last_open_glyphs']if k in obj})
 with(G/'CALLS1083.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 print('CALL',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),call['search'],flush=True);return obj,call
