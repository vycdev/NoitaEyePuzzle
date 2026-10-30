from audit732 import *
import subprocess,sys,numpy as np
from source448 import Source
BASE_LENGTHS=[13,13,13,13,21,13,13,13,13]

def coefficient(n,a,state):
 g=n-a;k=state//100;nf=state%100//10;ng=state%10;nx=k-nf-ng;c=F(7836693,500000000)
 wf=2*(1-c)/F(n*(a-1));wg=2*(1-c)/F(n*(g-1)) if g>1 else F(0);wx=c/F(n)*(F(1,a)+F(1,g));z=1-a*wx
 return F(math.factorial(k),math.factorial(a)*math.factorial(g)*math.perm(max(a,g),k))*c**k*(1-c)**(min(a,g)-k)*F(1,g)**(a-k)*(wf/z)**nf*(wg/z)**ng*(wx/z)**nx/math.comb(n,a)

def parameters(n=9,A=3,k=1,arm='SHARED'):
 p=json.loads((FAST/'SOURCE_DESIGN.json').read_text())['packet_parameters'];p.update(n=n,a=A,f=A,m=1,lengths=[v*k for v in BASE_LENGTHS],arm=arm)
 p['motif_lengths']=BASE_LENGTHS if arm=='TAIL' else p['lengths']
 return p

def source_probability(p,text):
 # Exact uniform-latent counterpart of the frozen source; independent tails
 # and motif start domains are explicitly part of the arm.
 a=p['a'];lens=p['lengths'];mlens=p.get('motif_lengths',lens);op=openings(p)
 if old.tree(text)!=p['prefix']:return F(0)
 forks={t:(g,ch) for t,g,ch in p['forks']}
 @functools.lru_cache(None)
 def bg(t,observed):
  independent=[i for i in observed if p.get('arm')=='TAIL' and t>=BASE_LENGTHS[i]]
  observed=tuple(i for i in observed if i not in independent);constant=F(1,a)**len(independent)
  if not observed:return constant
  def product(base,vals=None,parent=None):
   q=F(1)
   for i in observed:
    v=vals[parent[i]] if parent and i in parent else base
    if t<=op[i]:
     if text[i][t]!=v:return F(0)
    else:q*=F(22,25) if text[i][t]==v else F(3,25*(a-1))
   return q
  if t not in forks:return constant*sum((product(base) for base in range(a)),F(0))/a
  g,ch=forks[t];parent={i:j for j,child in enumerate(ch) for i in child}
  return constant*sum((product(base,vals,parent) for base in range(a) for vals in itertools.permutations(range(a),len(ch))),F(0))/(a*math.perm(a,len(ch)))
 before=F(1);choices={2:[[0,1,2]],3:[[3],[5]],4:[[4]],5:[[6],[7],[8]]}
 for t in range(6):
  if t not in choices:before*=bg(t,tuple(range(9)));continue
  before*=sum((bg(t,tuple(i for i in range(9) if i not in child))/a for child in choices[t] if len({text[i][t] for i in child})==1),F(0))/len(choices[t])
 if not before:return F(0)
 full={t:bg(t,tuple(i for i in range(9) if t<lens[i])) for t in range(6,max(lens))};base=math.prod(full.values());assert base>0
 mixture=F(0)
 m=3;starts=[range(6,mlens[i]-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
 for s1,s2 in itertools.product(*starts):
  mapping={};tokens=[[] for _ in range(m)]
  for b,s,off in zip((1,2),(s1,s2),p['motif_offsets']):
   for shift in (0,off):
    for j in range(m):mapping[b,s+shift+j]=j;tokens[j].append((b,s+shift+j))
  for child in (0,1,2):
   if any(len({text[b][t] for b,t in cells if (b,t)!=(child,6)})!=1 for cells in tokens):continue
   q=base/F(3*a**(m+1));removed=collections.defaultdict(set)
   for b,t in mapping:removed[t].add(b)
   removed[6].add(child)
   for t,rm in removed.items():q*=bg(t,tuple(i for i in range(9) if t<lens[i] and i not in rm))/full[t]
   mixture+=q
 return before*mixture/(len(starts[0])*len(starts[1]))

def make_packet(tag,n=9,A=3,k=1,arm='SHARED',wide=False):
 r=random.Random(tag);p=parameters(n,A,k,arm);key=old.make_key(p,r);op=openings(p);tables=Source(read('generated/language_model.json')).tables
 fold=None
 if wide:
  fr=read('WIDE_SOURCE_FREEZE.json');fold=fr['folds'][(tag-732400000)%len(fr['folds'])];seq=np.load(ROOT/fold['cache']);mapping=np.array(fold['maps'][str(A)]);seq=mapping[seq];seq=seq[int(.8*len(seq)):]
 def window(length):
  if wide:
   at=r.randrange(len(seq)-length+1);return seq[at:at+length].tolist()
  out=[];ctx=0
  for t in range(length):
   order=min(t+1,len(tables));probs=tables[order-1].reshape(-1,A)[ctx];u=r.random();x=0 if u<probs[0] else 1 if u<probs[0]+probs[1] else 2
   out.append(x);ctx=(ctx*A+x)%A**min(len(tables)-1,t+1)
  return out
 for attempt in range(10000):
  base=window(max(p['lengths']) if arm=='SHARED' else max(BASE_LENGTHS));text=[base[:min(length,len(base))] for length in p['lengths']]
  if arm=='TAIL':
   for i,length in enumerate(p['lengths']):text[i]=base[:BASE_LENGTHS[i]]+window(length-BASE_LENGTHS[i])
  for t,g,ch in p['forks']:
   vals=r.sample(range(A),len(ch))
   for child,v in zip(ch,vals):
    for b in child:text[b][t]=v
  for b in range(9):
   for t in range(op[b]+1,BASE_LENGTHS[b] if arm=='TAIL' else len(text[b])):
    if r.random()<.12:v=r.randrange(A-1);text[b][t]=v+(v>=text[b][t])
  m=r.randint(3,3);motif=window(m)
  for b,off in zip((1,2),p['motif_offsets']):
   s=r.randint(op[b]+1,p['motif_lengths'][b]-m-off)
   for at in (s,s+off):text[b][at:at+m]=motif
  for t,g,ch in p['forks']:
   child=r.randrange(len(ch));v=window(1)
   for b in ch[child]:text[b][t+1:t+2]=v
  if old.tree(text)==p['prefix']:break
 else:raise RuntimeError('source cap')
 ct=old.encode(key,text);assert ct==physical(key,text);assert all(ct[b][t]!=ct[b][t+1] for b in range(9) for t in range(len(ct[b])-1))
 packet=dict(tag=tag,params=p,ciphertext=ct);answer=dict(key=key,plaintext=text,source_attempts=attempt+1,fold=fold['book'] if fold else None)
 return packet,answer

def cat_canonical(rows):return canonical({''.join(map(str,r['plaintext'])):{str(k):int(v) for k,v in sorted(r['coefficients'].items())} for r in rows})
def enumerate_packet(packet,name,cap=300,score=True):
 p=packet['params'];n=p['n'];A=p['a'];ct=packet['ciphertext'];labels=[]
 for b in ct:
  for x in b:
   if x not in labels:labels.append(x)
 labels+=sorted(set(range(n))-set(labels));q=[[labels.index(x) for x in b] for b in ct]
 native=ROOT/f'generated/packets/{name}.native';native.parent.mkdir(parents=True,exist_ok=True);native.write_text(str(n)+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in q)+'\n');tsv=native.with_suffix('.tsv')
 before=time.monotonic();proc=subprocess.run([str(ROOT/'generated/enumerate732'),str(native),str(tsv),str(cap),str(A)],capture_output=True,text=True,check=True,timeout=cap+30);stats=json.loads(proc.stderr)
 if stats['capped']:return dict(complete=False,rows=[],stats=stats,seconds=time.monotonic()-before)
 terms=collections.defaultdict(collections.Counter);keys={}
 for line in tsv.read_text().splitlines():
  state,enc,count,ss,rr,pp=line.split('\t');state=int(state);text=tuple(map(int,enc));terms[text][state]+=int(count)
  if text in keys:continue
  s=list(map(int,ss.split(',')));rd=list(map(int,rr.split(',')));pairs=list(map(int,pp.split(',')));actions=[];ps=[]
  for a in range(A):
   u=s.copy();x,y=pairs[2*a:2*a+2];u[x],u[y]=u[y],u[x];actions.append(u);ps.append([[x,y]])
  keys[text]=dict(n=n,a=A,m=1,S=s,read=rd,F=sorted(rd),deck=labels,actions=actions,pairs=ps)
 rows=[]
 for text in sorted(terms):
  key=keys[text];assert physical(key,split(text,p['lengths']))==ct
  mass=sum((coefficient(n,A,s)*v for s,v in terms[text].items()),F(0));weight=mass*source_probability(p,split(text,p['lengths'])) if score else F(0)
  rows.append(dict(plaintext=list(text),coefficients=dict(terms[text]),key=key,class_mass=str(mass),A_weight=str(weight)))
 assert sum(sum(t.values()) for t in terms.values())==stats['complete_keys']
 return dict(complete=True,rows=rows,stats=stats,seconds=time.monotonic()-before,canonical_sha256=hashlib.sha256(cat_canonical(rows).encode()).hexdigest())

def run_case(tag,n,A,k,arm,stage,cap=300,wide=False):
 clock(f'{stage}_{tag}_before');before=time.monotonic();packet,answer=make_packet(tag,n,A,k,arm,wide);name=str(tag)
 save(f'generated/packets/{name}.input.json',packet);save(f'generated/packets/{name}.answer.json',answer)
 cat=enumerate_packet(packet,name,cap);save(f'generated/packets/{name}.catalogue.json',cat)
 row=metric(packet,answer,cat['rows'],cat['complete'],name);row.update(N=n,A=A,k=k,arm=arm,stage=stage,source_attempts=answer['source_attempts'],runtime=time.monotonic()-before,stats=cat['stats'],catalogue_canonical_sha256=cat.get('canonical_sha256'))
 save(f'generated/packets/{name}.metric.json',row);print(tag,stage,arm,k,'G',row['G'],'complete',row['complete'],'sec',round(row['runtime'],3),flush=True);return row

def summarize(rs):
 if not rs:return dict(attempted=0,complete=0,safe=0)
 n=len(rs);s=sum(r['gate_safe'] for r in rs);inc=sum(not r['complete'] for r in rs)
 return dict(attempted=n,complete=n-inc,incomplete=inc,safe=s,rate=s/n,interval95=interval(s,n),threshold=threshold(n),threshold_met=s>=threshold(n),truth_top=sum(r['truth_top'] is True for r in rs),widths=dict(collections.Counter(str(r['tie_width']) for r in rs)),beyond_root_packets=sum(any(x['beyond_root'] for x in r['rivals']) for r in rs),rivals=sum(len(r['rivals']) for r in rs),rival_diff_counts=dict(collections.Counter(str(x['differing_characters']) for r in rs for x in r['rivals'])),runtime=sum(r['runtime'] for r in rs))

def verdict(d):
 if not d['control']:return 'FAILED_CONTROL'
 arms=d['arms']
 if any(a['attempted']<32 for a in arms.values()):return 'ENUMERATOR_LIMITED'
 passed=[k for k,a in arms.items() if a['threshold_met']]
 if len(passed)==2:return 'GATE_SAFE_AT_LENGTH'
 if len(passed)==1:return 'GATE_SAFE_ONE_ARM'
 if any(10*a['beyond_root_packets']>a['attempted'] for a in arms.values()):return 'TIES_WIDEN'
 fails=sum(a['attempted']-a['safe'] for a in arms.values());inc=sum(a['incomplete'] for a in arms.values())
 if 2*inc>fails:return 'SOLVER_COST'
 return 'NONE'

def render_verdicts(rows):
 return '| fixture | verdict |\n| --- | --- |\n'+'\n'.join('| '+r['id']+' | '+verdict(r['data'])+' |' for r in rows)+'\n'
