from study680 import *
def true_runs(pt,i,j,off):
 a,b=pt[i],pt[j];lo=max(0,-off);hi=min(len(a),len(b)-off);out=[];s=None
 for t in range(lo,hi+1):
  hit=t<hi and a[t]==b[t+off]
  if hit and s is None:s=t
  if not hit and s is not None:out.append((s,t));s=None
 return out

def main(destination=D):
 clock('stage2_before');arms=['R_6_3','R_6_2','R_4_3','R_8_0'];groups=collections.defaultdict(dict);trials=[]
 for p in rows(S/'generated/main/packets.jsonl'):
  t=p['trial']
  if t not in groups:
   if len(groups)>=512:break
   trials.append(t)
  groups[t][p['id']]=p
 assert len(groups)==512 and all(set(g)=={'K0',*arms} for g in groups.values())
 hist={a:{split:{f:collections.Counter() for f in ('overlapping_core','full_source_run','left_fringe','right_fringe','total_fringe','span')} for split in ('core_ge24','core_lt24')} for a in arms};out=[]
 for t in trials:
  g=groups[t];k=g['K0'];assert all(p['pt']==k['pt'] for p in g.values())
  cache={}
  for a in arms:
   E=edges(g[a]['H'])
   for h in k['H']:
    if not(edges([h])-E):continue
    ij=h['i'],h['j'],h['offset']
    if ij not in cache:cache[ij]=true_runs(k['pt'],*ij)
    rr=[(s,e) for s,e in cache[ij] if min(h['end'],e)>max(h['start'],s)]
    if rr:
     s,e=max(rr,key=lambda z:(z[1]-z[0],min(h['end'],z[1])-max(h['start'],z[0]),-z[0]));left=max(h['start'],s);right=min(h['end'],e);core=right-left;lf=left-h['start'];rf=h['end']-right;full=e-s
    else:core=full=0;lf=h['length'];rf=0
    split='core_ge24' if core>=24 else 'core_lt24';v=dict(overlapping_core=core,full_source_run=full,left_fringe=lf,right_fringe=rf,total_fringe=lf+rf,span=h['length'])
    for f,x in v.items():hist[a][split][f][str(x)]+=1
    out.append(dict(trial=t,arm=a,language=k['language'],split=split,**v))
 with (G/'anatomy680_rows.jsonl').open('w') as f:
  for r in out:f.write(json.dumps(r,sort_keys=True)+'\n')
 summary={a:{s:sum(hist[a][s]['span'].values()) for s in hist[a]} for a in arms}
 save('ANATOMY.json',dict(status='DESCRIPTIVE_GATES_NOTHING',trials=trials,blocks=512,languages=dict(collections.Counter(g['K0']['language'] for g in groups.values())),definition='K0 passage spans with at least one graph edge absent in paired arm. Select longest full maximal exact source run overlapping span; count its intersection as core and remaining left/right span as fringe. Histograms also show full run lengths. Shared spans may contribute multiple graph edges; this is not a Shapley or causal loss allocation.',counts=summary,histograms=hist),destination);clock('stage2_checkpoint')
if __name__=='__main__':main()
