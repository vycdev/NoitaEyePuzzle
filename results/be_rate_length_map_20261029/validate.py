import json,sys,collections,math,hashlib,pathlib,statistics
D=pathlib.Path(__file__).parent
P=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
O=[24,24,24,5,9,5,20,20,20]
def rows(p):return [json.loads(s) for s in open(p)]
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def tree(pt):return [lcp(pt[i],pt[j]) for i in range(9) for j in range(i+1,9)]
def count(S):
 C=[collections.Counter(a[o:]) for a,o in zip(S,O)];ns=[len(a)-o for a,o in zip(S,O)];N=sum(ns);c=sum(C,collections.Counter());bn=83*sum(x*x for x in c.values())-N*N
 cn=166*sum(sum(C[i][a]*C[j][a] for a in range(83)) for i in range(9) for j in range(i+1,9))-2*sum(ns[i]*ns[j] for i in range(9) for j in range(i+1,9))
 lag=[0]*32
 for i in range(9):
  for j in range(i+1,9):
   d=lcp(S[i],S[j]);end=min(len(S[i]),len(S[j]))
   if 0<d<end:
    for k in range(1,33):
     if d+k<end and S[i][d+k]==S[j][d+k]:lag[k-1]+=1
 return dict(b_num=bn,C6_num=cn,den=N,S2=sum(lag),early=sum(lag[:8]),lag=lag)
def checkmetric(r):
 x=count(r['S']);m=r['metrics'];assert all(x[k]==m[k] for k in x);assert m['E8']==(x['early']/x['S2'] if x['S2'] else None)
def reconstruct(base, edits):
 a=[s[:] for s in base];last=[[-1]*len(s) for s in a]
 for ix,e in enumerate(edits):
  if not e.get('active',True):continue
  for b in e['members']:
   for k,v in enumerate(e['tokens']):
    if e['at']+k<len(a[b]):a[b][e['at']+k]=v;last[b][e['at']+k]=ix
 return a,last
def validate(path,full):
 R=rows(path);bases={r['trial']:r for r in R if r['id']=='T0'};assert len(bases)==(32 if full else 8);checkgroups=set(list(bases)[:2]) if full else set(bases)
 for r in R:
  base=bases[r['trial']];assert tree(r['pt'])==P and tree(r['S'])==P
  assert all(all(0<=v<83 and (i==0 or v!=s[i-1]) for i,v in enumerate(s)) for s in r['S'])
  if r['trial'] in checkgroups:checkmetric(r)
  if r['id']=='cell':
   assert r['key_hash']==base['key_hash'] and r['baseline_hash']==base['source_hash']
   pt,last=reconstruct(base['pt'],r['edits']);assert pt==r['pt'];assert (not r['p'] and r['last']==[]) or last==r['last']
   assert r['changed']==sum(x!=y for a,b in zip(pt,base['pt']) for x,y in zip(a,b))
   assert r['attempts']==1+len(r['rejected'])
   for e in r['rejected']:assert tree(reconstruct(base['pt'],e)[0])!=P
   if r['p']==0:assert r['pt']==base['pt'] and r['S']==base['S'] and not r['edits']
 return R,bases
# Replay historical accepted plan independent of original source adapter and compare saved scalar results.
def replay():
 root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated')
 pk=rows(root/'pilot_packets.jsonl');sc=rows(root/'pilot_scores.jsonl');sel=[(i,r) for i,r in enumerate(pk) if r['id'] in ('TB3','TB6')][:4]
 for i,r in sel:
  b=next(x for x in pk if x['id']=='T0' and x['trial']==r['trial']);assert reconstruct(b['pt'],r['edits'])[0]==r['pt'];m=count(r['S']);q=sc[i]
  assert m['S2']==q['S2'] and m['early']/m['S2']==q['E8'] and abs(m['b_num']/m['den']-q['b'])<1e-9 and abs(m['C6_num']/m['den']-q['C6'])<1e-9
 return len(sel)
def controls():
 rr=rows(D/'generated/controls.jsonl');assert len(rr)==64
 for i in range(32):
  a,b=rr[2*i:2*i+2];checkmetric(a);checkmetric(b)
  assert b['metrics']['S2']-a['metrics']['S2']==b['expected_delta_S2']!=0
  assert b['metrics']['early']-a['metrics']['early']==b['expected_delta_early'] and b['metrics']['E8']!=a['metrics']['E8']
  assert all(all(v!=s[j-1] for j,v in enumerate(s) if j) for s in b['S'])
 return 32
if __name__=='__main__':
 mode=sys.argv[1];R,b=validate(D/'generated'/f'{mode}.jsonl',mode=='main');result={'mode':mode,'rows':len(R),'groups':len(b),'historical_replay_plans_and_scores':replay(),'injected_controls':controls(),'independent_recount_groups':2 if mode=='main' else 8,'all_plans_reconstructed':True,'rejections_checked':True}
 (D/f'{mode.upper()}_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n')
