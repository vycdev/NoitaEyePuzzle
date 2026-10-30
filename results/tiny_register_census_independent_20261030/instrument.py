import itertools,json,pathlib,sys,hashlib
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P));import oracle

def mul(p,q):return tuple(p[q[i]] for i in range(len(p)))
def lift(bank,t,p):
 n=len(bank);a=len(bank[0]);return sum(all(bank[h[s]][x]==p[bank[s][x]] and h[t[s][x]]==t[h[s]][x] for s in range(n) for x in range(a)) for h in itertools.permutations(range(n)))
def trees_equal(b,t,s,u,p):
 todo=[(s,u)];seen=set()
 for v,w in todo:
  if (v,w) in seen:continue
  seen.add((v,w))
  if any(p[b[v][x]]!=b[w][x] for x in range(len(b[0]))):return False
  todo.extend((t[v][x],t[w][x]) for x in range(len(b[0])))
 return True

def s3():
 h=(2,1,0,4,3);k=(2,0,1,3,4);ident=tuple(range(5));group=[ident]
 for p in group:
  for q in (h,k):
   r=mul(p,q)
   if r not in group:group.append(r)
 assert len(group)==6
 readers=(0,3,1);bank=[tuple(g[z] for z in readers) for g in group]; trans=[tuple(group.index(mul(g,q)) for q in (h,h,k)) for g in group]
 assert oracle.analyze(bank,trans,5)==(1,1,1,1,1,0,6)
 assert all(len(set(row))==3 for row in bank)
 assert all(bank[s][x] not in bank[trans[s][x]] for s in range(6) for x in range(3))
 assert all(lift(bank,trans,p)==1 for p in group)
 assert all(trans[s][0]==trans[s][1] and bank[s][0]!=bank[s][1] for s in range(6))
 assert all(trees_equal(bank,trans,trans[s][0],trans[s][1],ident) for s in range(6))
 pairs=[(p,q) for i,p in enumerate(group) for q in group[i+1:] if mul(p,q)!=mul(q,p)]
 return {'bank':bank,'transitions':trans,'maps':group,'noncommuting_pairs':len(pairs),'all_lift':True,'fork_rejoins':True}

def main():
 # Two-cycle, D4 disconnected example, alias and unused labels.
 cyclic=([(1,),(0,)],[(1,),(0,)])
 dis=([(0,1),(2,3),(1,0),(2,3)],[(1,1),(0,0),(3,3),(2,2)])
 alias=([(0,),(1,),(1,)],[(1,),(0,),(0,)])
 assert oracle.analyze(*cyclic,2)==(1,1,1,0,1,0,2)
 assert oracle.analyze(*dis,4)==(1,1,1,1,0,0,8)
 assert oracle.analyze(*alias,2)[:2]==(1,0)
 assert oracle.analyze(*cyclic,3)[0]==0
 assert dis[1][0][0]==dis[1][0][1] and dis[0][0][0]!=dis[0][0][1]
 assert sum(bool(lift(*dis,p)) for p in itertools.permutations(range(4)))<8
 # Finite-word match can extend a permutation but fail the full paired tree.
 accident=None
 for bank in itertools.product(list(itertools.permutations(range(3),2)),repeat=3):
  choices=[tuple(v for v in range(3) if bank[s][x] not in bank[v]) for s in range(3) for x in range(2)]
  for flat in itertools.product(*choices):
   t=[flat[i*2:i*2+2] for i in range(3)]
   for s in range(3):
    for u in range(s):
     for p in itertools.permutations(range(3)):
      if p[bank[s][0]]==bank[u][0] and not trees_equal(bank,t,s,u,p):accident=[bank,t,s,u,p];break
     if accident:break
    if accident:break
   if accident:break
  if accident:break
 assert accident
 # Serialize -> compare against independently recomputed oracle -> numerical prose -> empty rebuild.
 c,h=oracle.census(2,2,1);payload={'counts':c,'histogram':h,'witness':{'bank':cyclic[0],'transitions':cyclic[1]},'coverage':True,'group_order':2,'prose':f'{c[0]} tables; {c[3]} guaranteed'}
 def verify(d):
  fresh,hist=oracle.census(2,2,1);assert d['counts']==fresh and d['histogram']==hist
  w=d['witness'];v=oracle.analyze(w['bank'],w['transitions'],2);assert d['coverage']==bool(v[0]) and d['group_order']==v[-1]
  assert d['prose']==f'{fresh[0]} tables; {fresh[3]} guaranteed'
 path=P/'generated'/'instrument.json';path.write_text(json.dumps(payload));verify(json.loads(path.read_text()))
 mutations=[]
 for field in ('counts','coverage','group_order','prose','witness'):
  d=json.loads(path.read_text())
  if field=='counts':d[field][0]+=1
  elif field=='coverage':d[field]=False
  elif field=='group_order':d[field]+=1
  elif field=='prose':d[field]+=' altered'
  else:d[field]['transitions'][0][0]=0
  encoded=json.dumps(d);hashlib.sha256(encoded.encode()).hexdigest()
  try:verify(json.loads(encoded))
  except (AssertionError,IndexError):mutations.append(field)
 assert len(mutations)==5
 empty=P/'generated'/'empty_rehearsal';empty.mkdir(exist_ok=False);(empty/'report.json').write_text(json.dumps(payload));verify(json.loads((empty/'report.json').read_text()))
 out={'status':'PASS','semantic_mutations_rejected':mutations,'accidental_word_witness':accident,'cyclic':oracle.analyze(*cyclic,2),'disconnected':oracle.analyze(*dis,4),'s3':s3()}
 (P/'INSTRUMENT.json').write_text(json.dumps(out,indent=2)+'\n');print('instrument PASS')
if __name__=='__main__':main()
