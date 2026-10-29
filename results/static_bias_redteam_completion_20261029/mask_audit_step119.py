import json,pathlib
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/static_label_bias_20261029/generated')
out=[]
for fn,ident,trials in [('confirm_packets.jsonl','Hb-m20-L3',range(105200000,105200016)),('pilot_packets.jsonl','BASE-m20',range(105020000,105020008))]:
 for line in (base/fn).open():
  q=json.loads(line)
  if q['id']!=ident or q['trial'] not in trials:continue
  S=q['S']; rows=[]
  for i in range(9):
   for j in range(i+1,9):
    a,b=S[i],S[j];d=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    if d>=min(len(a),len(b)): continue
    start=d+1;end=min(d+33,len(a),len(b));ds=[t-d for t in range(start,end) if a[t]==b[t]]
    rows.append(dict(i=i,j=j,divergence=d,start=start,end=end,count=len(ds),distances=ds))
  v=q['values'];out.append({'id':ident,'trial':q['trial'],'rows_match':rows==v['rows'],'opportunities_match':sum(x['end']-x['start'] for x in rows)==v['opportunities32'],'rows':len(rows),'opportunities':sum(x['end']-x['start'] for x in rows),'b_mask_lengths':[len(s)-o for s,o in zip(S,[24,24,24,5,9,5,20,20,20])]})
pathlib.Path('results/static_bias_redteam_completion_20261029/MASK_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'n':len(out),'rows_match':sum(x['rows_match'] for x in out),'opportunities_match':sum(x['opportunities_match'] for x in out)}))
