"""Independent equality-mask and physical-state audit; no census scanner/tracer."""
import itertools

def audit(packet,rows):
 k=packet['key'];read=k['read'];actions=k['actions'];texts=packet['pt'];outs=packet['S']; snapshots=[]
 for s,out in zip(texts,outs):
  d=k['deck'][:];hist=[];states=[];produced=[]
  for a in s:
   states.append((d[:],hist[-4:]));c=d[read[a]];produced.append(c);hist.append(c);d=[d[v] for v in actions[a]]
  assert produced==out;snapshots.append(states)
 expected={}
 for i,j in itertools.combinations(range(len(outs)),2):
  n=min(len(outs[i]),len(outs[j])); mask=[outs[i][z]==outs[j][z] for z in range(n)];fork=next((z for z,e in enumerate(mask) if not e),n)
  if fork==0 or fork==n:continue
  for scope,hi in [('lag64',min(n,fork+65)),('body',n)]:
   start=None
   for t in range(fork+1,hi+1):
    equal=t<hi and mask[t]
    if equal and start is None:start=t
    if not equal and start is not None:
     if t-start>=8:expected[(scope,i,j,start,t)]=(fork,start==fork+1,t==hi)
     start=None
 actual={(r['scope'],r['i'],r['j'],r['start'],r['stop']):r for r in rows};assert len(actual)==len(rows) and set(actual)==set(expected)
 for idx,r in actual.items():
  scope,i,j,start,stop=idx;fork,cl,cr=expected[idx];assert (r['fork'],r['clip_left'],r['clip_right'])==(fork,cl,cr)
  dl,ql=snapshots[i][start];dr,qr=snapshots[j][start]; inverse_l={face:site for site,face in enumerate(dl)};delta=[inverse_l[face] for face in dr];support=[z for z,v in enumerate(delta) if z!=v]
  assert r['delta']==delta and r['support']==support and r['deck_equal']==(dl==dr) and r['full_state_equal']==(dl==dr and ql==qr)
  eq=[texts[i][t]==texts[j][t] for t in range(start,stop)];assert eq==r['plaintext_equal']; assert r['relation']==('R4' if not all(eq) else 'R2' if dl==dr else 'R3')
  for t in range(start,stop):
   a=texts[i][t];b=texts[j][t];L=snapshots[i][t][0];R=snapshots[j][t][0];assert L[read[a]]==R[read[b]]==outs[i][t];w=r['witnesses'][t-start]; assert w[0:3]==[t,a,b] and dl[w[3]]==dr[w[4]]==w[6] and delta[w[4]]==w[3]
  if all(eq) and support:assert not(set(r['transported_right']) & set(support))
 return len(rows)
