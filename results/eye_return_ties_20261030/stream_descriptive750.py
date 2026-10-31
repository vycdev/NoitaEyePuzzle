from common750 import *
p=P/'descriptive750.py';s=p.read_text();s=s.replace("rows=list(stream(G/stage/'rows.jsonl'));paired", "rows=[{k:r[k] for k in ('trial','id','machine','w','control','language','book','site83')} for r in stream(G/stage/'rows.jsonl')];paired")
a=s.index("  for p in stream(G/stage/'packets.jsonl'):");b=s.index("  out[stage]=z",a)
new='''  z={}
  for p in stream(G/stage/'packets.jsonl'):
   runs=pairruns(p['S'],0,1);count=sum(h[2]>=13 for h in runs);exact=all((p['S'][0][t]==p['S'][1][t])==(t<24 or 28<=t<32 or 36<=t<49) for t in range(49))
   for lang in ('all',p['language']):
    k=p['id']+'/'+lang;v=z.setdefault(k,dict(n=0,w=p['w'],machine=p['machine'],control=p['control'],exact_first49_mask=0,E1W1_13run_blocks=0,E1W1_13run_count=0,estimator='NONE: plain counts only; no new13-run test or evidence rule'))
    v['n']+=1;v['exact_first49_mask']+=exact;v['E1W1_13run_blocks']+=count>0;v['E1W1_13run_count']+=count
'''
s=s[:a]+new+s[b:];p.write_text(s)
p=P/'verify_provenance750.py';s=p.read_text();s=s.replace("expected={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};checks=0;manifest={}","checks=0;manifest={}")
s=s.replace("for p in stream(path):", "for p,saved in zip(stream(path),stream(G/stage/'rows.jsonl'),strict=True):").replace("assert r==expected[p['trial'],p['id']]", "assert r==saved")
p.write_text(s)
