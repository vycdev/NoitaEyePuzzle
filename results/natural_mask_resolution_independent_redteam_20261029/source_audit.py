"""Replay every prescribed edit, independently check draws and final geometry."""
import hashlib,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
ORIGIN=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OPEN=[24,24,24,5,9,5,20,20,20]; LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
FORKS=[(2,list(range(9))),(5,[3,4,5,6,7,8]),(9,[4,6,7,8]),(20,[6,7,8]),(24,[0,1,2])]
def rng(*tags):
 data=json.dumps([306000000,*tags],separators=(',',':')).encode(); s=int.from_bytes(hashlib.sha256(data).digest()[:4],'little')
 def below(n):
  nonlocal s
  s=(s+0x6d2b79f5)&0xffffffff
  t=((s^(s>>15))*(s|1))&0xffffffff
  t=(t^((t+(((t^(t>>7))*(t|61))&0xffffffff))&0xffffffff))&0xffffffff
  return ((t^(t>>14))*n)>>32
 return below
def books():
 data=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'];out=[]
 for b in data:
  raw=(ORIGIN/b['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256'];text=raw.decode('utf8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
  if m: text=text[m.end():]
  m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
  if m:text=text[:m.start()]
  text=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip();out.append((b,text))
 return out
BOOKS=books()
def audit(p):
 b,text=BOOKS[p['trial']%9]; assert p['book']['id']==b['book'] and p['language']==b['language'];abc=p['alphabet']; events=p['events']; assert len(events)==7
 for idx,(fork,members) in enumerate(FORKS):
  e=events[idx];r=rng('fork',p['trial'],idx);start=r(len(text)-47)
  assert (e['kind'],e['index'],e['fork'],e['members'],e['at'],e['start'])==('fork',idx,fork,members,fork+1,start)
  assert e['tokens']==[abc.index(c) for c in text[start:start+48]]
 for idx in range(2):
  e=events[5+idx];r=rng('extra',p['trial'],idx);start=r(len(text)-23);n=3 if r(4)==0 else 2;members=list(range(9))
  for j in range(8,0,-1):
   k=r(j+1);members[j],members[k]=members[k],members[j]
  members=members[:n];lo=max(OPEN[i] for i in members)+1;hi=min(LENGTHS[i] for i in members)-24;at=lo+r(hi-lo+1)
  assert (e['kind'],e['index'],e['members'],e['at'],e['start'])==('extra',idx,members,at,start)
  assert e['tokens']==[abc.index(c) for c in text[start:start+24]]
 pt=[s[:] for s in p['base_pt']];owner=[[-1]*len(s) for s in pt];ops=[]
 for index,e in enumerate(events):
  if e['kind']=='extra' and e['index']>=p['quota']:continue
  tokens=e['tokens'][:p['L']] if e['kind']=='fork' else e['tokens'];stat={'kind':e['kind'],'index':e['index'],'intended':len(e['members'])*len(tokens),'protected':0,'clipped':0,'applied':0,'changed':0}
  for i in e['members']:
   for k,v in enumerate(tokens):
    t=e['at']+k
    if t>=len(pt[i]):stat['clipped']+=1;continue
    if t<=OPEN[i]:stat['protected']+=1;continue
    stat['applied']+=1;stat['changed']+=pt[i][t]!=v;pt[i][t]=v;owner[i][t]=index
  ops.append((index,e,tokens,stat))
 assert pt==p['pt'] and [len(s) for s in pt]==LENGTHS
 for i in range(9): assert pt[i][:OPEN[i]+1]==p['base_pt'][i][:OPEN[i]+1]
 for index,e,tokens,stat in ops:
  positions=[(i,e['at']+k,v) for i in e['members'] for k,v in enumerate(tokens) if OPEN[i]<e['at']+k<len(pt[i])]
  stat['surviving']=sum(owner[i][t]==index for i,t,v in positions);stat['overwritten']=stat['applied']-stat['surviving'];stat['final_matching']=sum(pt[i][t]==v for i,t,v in positions)
  flags=[all(e['at']+k<len(pt[i]) and pt[i][e['at']+k]==pt[e['members'][0]][e['at']+k] for i in e['members']) for k in range(len(tokens))];stat['realized_all_equal']=sum(flags);stat['realized_prefix']=next((k for k,v in enumerate(flags) if not v),len(flags))
 lcp=[]
 for i in range(9):
  for j in range(i+1,9):
   k=0
   while k<min(len(pt[i]),len(pt[j])) and pt[i][k]==pt[j][k]:k+=1
   lcp.append(k)
 assert lcp==PREFIX
 inherited=[]
 for e in p['baseline_events']:
  i=e['body'];at=e['at'];tok=e['tokens'];inherited.append({'body':i,'at':at,'length':len(tok),'final_matching':sum(pt[i][at+k]==v for k,v in enumerate(tok)),'untouched':sum(owner[i][at+k]==-1 for k in range(len(tok)))})
 return {'trial':p['trial'],'cell':p['cell'],'book':b['book'],'language':b['language'],'ops':[s for _,_,_,s in ops],'inherited':inherited}
if __name__=='__main__':
 with open(sys.argv[1]) as src,open(sys.argv[2],'x') as dst:
  for line in src:dst.write(json.dumps(audit(json.loads(line)),separators=(',',':'))+'\n')
