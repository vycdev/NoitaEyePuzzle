"""Independent position-forward witness replay and sealed receipt recount."""
from tone975_common import *
import math

def verify(p,x,txt=None):
 k=x['key'];r=k['read'];deck=k['D'];sw=k['swaps'];n=83;a=27
 assert sorted(deck)==list(range(n)) and len(set(r))==a
 assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
 assert all((q+1)%n not in r for q in r)
 X=sorted(r)[:14];Y=[q for q in range(n) if q not in r][:13]
 def family(row,letter):
  assert len(row)==6 and len(set(sum(row,[])))==12
  fam=p.get('family',0)
  if p.get('unstructured_kernel'):
   assert all(x in X and y in X for x,y in row[:3]) and all(x in Y and y in Y for x,y in row[3:]);return
  for side,part in [(X,row[:3]),(Y,row[3:])]:
   actual={frozenset(z) for z in part};found=False
   for u in range(len(side)):
    for v in range(4 if fam>=3 else 1):
     start=u+letter if fam==2 else u;order=list(range(6))
     if fam==3 and (letter&v).bit_count()%2:order=[0,2,1,4,3,5]
     if fam==4:
      turn=(letter+v*(letter//3))%5;roster=[0]+[1+(j+turn)%5 for j in range(5)];order=[roster[j] for pair in [(0,5),(1,4),(2,3)] for j in pair]
     want={frozenset((side[(start+order[2*j])%len(side)],side[(start+order[2*j+1])%len(side)])) for j in range(3)}
     if actual==want:found=True
   assert found
 for letter,row in enumerate(sw):family(row,letter)
 if p.get('family',0)==0 and not p.get('unstructured_kernel'):assert all({frozenset(q) for q in row}=={frozenset(q) for q in sw[0]} for row in sw)
 maps=[]
 for row in sw:
  m=list(range(n))
  for q,z in row:m[q],m[z]=m[z],m[q]
  maps.append(m)
 if txt:
  lines=Path(txt).read_text().splitlines();ii=list(map(int,lines[1].split()));rr=list(map(int,lines[2].split()));mm=list(map(int,lines[3].split()))
  assert all(q<0 or deck[q]==c for c,q in enumerate(ii));assert all(v<0 or r[j]==v for j,v in enumerate(rr));assert all(v<0 or maps[j//83][j%83]==v for j,v in enumerate(mm))
 plaintext=[];positions0=[deck.index(c) for c in range(n)]
 for tape in p['cipher']:
  positions=positions0[:];text=[];replayed=[]
  for t,glyph in enumerate(tape):
   choices=[j for j,q in enumerate(r) if q==positions[glyph]];assert len(choices)==1
   letter=(choices[0]-sum(q+1 for q in text[-3:]))%a;text.append(letter)
   # Independent push-position replay: rotate each named card then apply swap.
   for c in range(n):positions[c]=(positions[c]-1)%n
   if t>=3:positions=[maps[text[t-3]][q] for q in positions]
  assert text==x['plaintext'][len(plaintext)];plaintext.append(text)
 # Re-emit with an independently reconstructed inverse-position deck.
 for text,tape in zip(plaintext,p['cipher']):
  positions=positions0[:]
  for t,v in enumerate(text):
   s=(sum(text[max(0,t-3):t+1])+min(3,t))%a
   assert positions[tape[t]]==r[s]
   positions=[(q-1)%n for q in positions]
   if t>=3:positions=[maps[text[t-3]][q] for q in positions]
 assert all(v<0 or plaintext[b][t]==v for b,row in enumerate(p['crib']) for t,v in enumerate(row))
 for i,j,f in p.get('tree',[]):assert plaintext[i][:f]==plaintext[j][:f] and plaintext[i][f]!=plaintext[j][f]
 for h in p.get('passages',[]):assert plaintext[h['i']][h['start']:h['end']]==plaintext[h['j']][h['other_start']:h['other_end']]
 return sum(map(len,plaintext))

def main():
 boundary('stage6_recount_start');sources={}
 for p in G.rglob('*'):
  if p.is_file() and (p.name.startswith('solver') or p.name=='tone975_frontend.py'):sources[pin(p)['sha256']]=str(p.relative_to(ROOT))
 sources[pin(ROOT/'scripts/tone975_frontend.py')['sha256']]='scripts/tone975_frontend.py'
 rows=[];chars=0;issues=[]
 for sealpath in sorted((G/'outputs').glob('*.SEAL.json')):
  seal=read(sealpath);op=ROOT/seal['output']['path'];ip=ROOT/seal['input']['path'];assert pin(op)==seal['output'] and pin(ip)==seal['input'];x=read(op)
  solver=seal.get('binary',seal.get('solver'))
  if solver and solver['sha256'] not in sources:
   assert op.name.startswith('P_'),'Unpreserved formal executable'
   issues.append(dict(output=str(op.relative_to(ROOT)),issue='Engineering abort seal pinned stop-wrapper path; actual numerical binary retained in engineering_v1. No formal credit.'))
  valid=False;cc=0
  if x.get('key'):
   if ip.suffix=='.json':packet=read(ip);txt=None
   else:
    desc=read(op.with_suffix('.INPUT.json'));packet=read(ROOT/desc['packet']['path']);txt=ip
   cc=verify(packet,x,txt);chars+=cc;valid=True
  else:assert not x.get('plaintext'),op
  rows.append(dict(tag=op.stem,status=x['status'],key=valid,characters=cc,seal=pin(sealpath),output=pin(op)))
 for p in read(D/'PINS.json')['pins']:assert pin(ROOT/p['path'])==p
 # Recount every published grade against the independently replayed output.
 for file,field in [('CAP_RESULTS.json','rows'),('LADDER_RESULTS.json','rows'),('GATE_RESULTS.json','rows')]:
  if not (D/file).exists():continue
  for r in read(D/file).get(field,[]):
   if 'grade' not in r:continue
   p=read(ROOT/r['input']['path']);x=read(ROOT/r['output']['path']);g=r['grade'];assert g['valid']==bool(x.get('key'))
   if x.get('key'):
    verify(p,x)
    aid=r.get('answer_id',r.get('source',{}).get('answer_id'));ap=G/'answers'/f'{aid}.json'
    if not ap.exists():ap=ROOT/'results/struct_actions_970_20261103/generated/answers'/f'{aid}.json'
    ans=read(ap)['source']['pt'];correct=sum(u==v for aa,bb in zip(ans,x['plaintext']) for u,v in zip(aa,bb));assert correct==g['correct'];assert g['recovered']==(correct/g['total']>=.98)
 frames=[]
 for ap in sorted((G/'answers').glob('*.json')):
  aa=read(ap)
  if 'key' not in aa or not (G/'inputs'/ap.name).exists():continue
  pp=read(G/'inputs'/ap.name);pt=aa['source']['pt'];pp['crib']=pt;pp['unstructured_kernel']=aa.get('kernel',False)
  src=aa['source'];base=src['base'];assembled=[[-1]*len(row) for row in base]
  text=(G/'books'/f"text{src['book']}.txt").read_text()
  for w in src['windows']:
   values=[ABC.index(c) for c in text[w['offset']:w['offset']+w['length']]];b=w['body'];start=w['target_start']
   assert all(v<0 for v in assembled[b][start:start+w['length']]);assembled[b][start:start+w['length']]=values
  assert assembled==base
  lens=list(map(len,base));off=[sum(lens[:i]) for i in range(len(lens))];parent=list(range(sum(lens)))
  def root(q):
   while parent[q]!=q:parent[q]=parent[parent[q]];q=parent[q]
   return q
  def join(x,y):
   x,y=root(x),root(y);parent[max(x,y)]=min(x,y)
  for i,j,f in pp['tree']:
   for t in range(f):join(off[i]+t,off[j]+t)
  for h in pp['passages']:
   for t in range(-3,h['length']):join(off[h['i']]+h['start']+t,off[h['j']]+h['other_start']+t)
  fb=sum(base,[]);fp=sum(pt,[]);assert all(v==fb[root(q)] for q,v in enumerate(fp))

  verify(pp,dict(key=aa['key'],plaintext=pt))
  good=0
  for h in pp.get('passages',[]):
   u=pp['cipher'][h['i']][h['start']:h['end']];v=pp['cipher'][h['j']][h['other_start']:h['other_end']]
   assert all((u[x]==u[y])==(v[x]==v[y]) for x in range(len(u)) for y in range(x));good+=1
  assert good==18 and len(pp['tree'])==36
  frames.append(dict(packet=pp['id'],passages=good,forks=36))
 tie_recount=[]
 if (D/'LADDER_INPUT_CHECKS.json').exists():
  from tone975_ladder import discover
  for check in read(D/'LADDER_INPUT_CHECKS.json'):
   i=check['plant'];pp=read(G/'inputs'/f'L{i}.json');pt=read(G/'answers'/f'L{i}.json')['source']['pt'];hits=discover(pp['cipher']);total=correct=0
   for h in hits:
    for t in range(3,h['length']-3):total+=1;correct+=pt[h['i']][h['start']+t]==pt[h['j']][h['other_start']+t]
   assert check['tie_check']['detector_hits']==len(hits) and check['tie_check']['equalities']==total and check['tie_check']['correct']==correct
   tie_recount.append(dict(plant=i,hits=len(hits),equalities=total,correct=correct))
 tiny=read(D/'TINY.json');assert len(tiny['cases'])==20 and all(r['brute']==r['clock_dfs'] for r in tiny['cases'])
 for rr in tiny['cases']:
  ordered=rr['N']*math.comb(rr['N']-rr['A']-1,rr['A']-1);assert rr['all_key_text_tuples']==ordered*math.factorial(rr['N'])*rr['A']**rr['length']
 tuples=sum(r['all_key_text_tuples'] for r in tiny['cases']);assert tuples==8678400
 result=dict(status='RECOUNT_PASS',sealed_outputs=len(rows),witnesses=sum(r['key'] for r in rows),independent_replayed_characters=chars,rows=rows,engineering_seal_issues=issues,all_pins_preserved=True,tiny_cases=20,tiny_exhaustive_tuples=tuples,source_packets=len(frames),source_passage_checks=sum(r['passages'] for r in frames),source_fork_checks=sum(r['forks'] for r in frames),source_frames=frames,tie_recount=tie_recount,method='Independent card-position push replay, cyclic bank check, independent rank-stencil enumeration, crib/passage/fork checks and fixed-component checks; then recount published grading arithmetic.')
 write(D/'RECOUNT.json',result);write(D/'SHA_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],sources=[pin(p) for p in sorted((ROOT/'scripts').glob('tone975_*')) if p.is_file()]))
 write(D/'STAGE6.json',boundary('stage6_recount_complete'));print({k:result[k] for k in ['status','sealed_outputs','witnesses','independent_replayed_characters']},flush=True)
if __name__=='__main__':main()
