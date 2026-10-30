import json,collections,statistics,pathlib
p=pathlib.Path(__file__).parent
s=json.loads((p/'generated/rebuild/summary.json').read_text());rows=s['rows'];pairs=s['pairs'];med=statistics.median
out={'signature_bits':{'1':'inherited','2':'added','4':'incidental equal four-gram with distinct roots','8':'unequal accepted alignment','16':'no witness'},'groups':{},'paired':{}}
for domain,col in [('all','cells'),('post','post')]:
 for dose in [0,5,10,20]:
  for kind in ['overall','language','book']:
   groups=collections.defaultdict(list)
   for r in rows:
    if r['level']==dose:groups['all' if kind=='overall' else r['language'] if kind=='language' else f"{r['language']}:{r['book']}"] .append(r)
   for name,rs in groups.items():
    c=collections.Counter()
    for r in rs:c.update({k:int(v) for k,v in r[col].items()})
    out['groups'][f'{domain}:{dose}:{kind}:{name}']={'packets':len(rs),'signatures':dict(sorted(c.items(),key=lambda x:int(x[0]))),'raw_sum':sum(c.values())}
 for dose in [5,10,20]:
  for kind in ['overall','language','book']:
   groups=collections.defaultdict(list)
   for r in pairs:
    if r['level']==dose:groups['all' if kind=='overall' else r['language'] if kind=='language' else f"{r['language']}:{r['book']}"] .append(r)
   for name,rs in groups.items():
    trans=collections.Counter()
    for r in rs:trans.update(r[domain]['trans'])
    out['paired'][f'{domain}:{dose}:{kind}:{name}']={'groups':len(rs),'transitions':dict(sorted(trans.items())),'retained':sum(r[domain]['retained'] for r in rs),'entered':sum(r[domain]['entered'] for r in rs),'exited':sum(r[domain]['exited'] for r in rs),'delta':sum(r[domain]['delta'] for r in rs),'window_entered':sum(r['windows_entered'] for r in rs),'window_exited':sum(r['windows_exited'] for r in rs)}
(p/'PARTITION_ENTRY_EXIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
ends=[json.loads(x) for x in (p/'generated/rebuild/endpoints.jsonl').read_text().splitlines()]
w=[]
for r in ends:
 for coord,flag in r['allpositions'].items():
  if flag==16:w.append({'trial':r['trial'],'level':r['level'],'body_position':coord,'post':coord in r['positions']})
(p/'UNRESOLVED.json').write_text(json.dumps({'all_count':len(w),'post_count':sum(x['post'] for x in w),'first_10':w[:10]},indent=2)+'\n')
summary=[]
for dose in (0,5,10,20):
 rr=[r for r in rows if r['level']==dose]; pp=[r for r in pairs if r['level']==dose];zero={r['trial']:r for r in rows if r['level']==0};sm=lambda r,b:sum(v for k,v in r['post'].items() if int(k)&b)
 summary.append({'dose':dose,'post_raw_median':med(r['raw'] for r in rr),'post_corrected_median':med(r['corrected'] for r in rr),'inherited_median':med(sm(r,1) for r in rr),'added_median':med(sm(r,2) for r in rr),'inherited_added_overlap_median':med(sum(v for k,v in r['post'].items() if int(k)&3==3) for r in rr),'unresolved_post':sum(r['post'].get('16',0) for r in rr),'paired_raw_increment':med(r['post']['delta'] for r in pp) if pp else 0,'paired_corrected_increment':med(r['corrected_delta'] for r in pp) if pp else 0,'inherited_paired_change':med(sm(r,1)-sm(zero[r['trial']],1) for r in rr) if pp else 0,'entered_median':med(r['post']['entered'] for r in pp) if pp else 0,'exited_median':med(r['post']['exited'] for r in pp) if pp else 0})
(p/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
