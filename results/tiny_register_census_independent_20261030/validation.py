import hashlib,itertools,json,pathlib,sys
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P));import oracle,instrument
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/single_register_commutation_20261030')
# Word-specific equality-kernel match followed by a mismatching extension.
def isomorph(v,w):return all((v[i]==v[j])==(w[i]==w[j]) for i in range(len(v)) for j in range(len(v)))
def emit(b,t,s,word):
 out=[]
 for x in word:out.append(b[s][x]);s=t[s][x]
 return out
found=None
for bank in itertools.product(list(itertools.permutations(range(3),2)),repeat=3):
 options=[tuple(v for v in range(3) if bank[s][x] not in bank[v]) for s in range(3) for x in range(2)]
 for flat in itertools.product(*options):
  t=[flat[i*2:i*2+2] for i in range(3)]
  for s in range(3):
   for u in range(s):
    for word in itertools.product(range(2),repeat=3):
     left=emit(bank,t,s,word);right=emit(bank,t,u,word)
     if isomorph(left[:2],right[:2]) and not isomorph(left,right):found={'bank':bank,'transitions':t,'states':[s,u],'word':word,'left':left,'right':right};break
    if found:break
   if found:break
  if found:break
 if found:break
assert found
supp=json.loads((source/'SUPPLEMENT.json').read_text());rep=supp['smallest_generated_S3']['representative'];b=rep['bank'];t=rep['transition'];v=oracle.analyze(b,t,6);assert v==(1,1,1,1,0,0,6);lift=sum(bool(instrument.lift(b,t,p)) for p in itertools.permutations(range(6)));assert lift==rep['group_maps_with_global_lift']==2
# Exercise the actual serialized cell -> translated comparison -> generated numeric prose
# -> empty rebuild, with recomputation from the literal oracle, not a stored digest.
c,h=oracle.census(2,4,2);producer=json.loads((source/'CENSUS.json').read_text());ref=next(r for r in producer['unrestricted'] if (r['states'],r['outputs'],r['inputs'])==(2,4,2));assert c[0]==ref['machines'] and h==ref['group_orders']
payload={'cell':[2,4,2],'counts':c,'histogram':h,'coverage':True,'order':2,'prose':f'{c[0]} tables, {c[3]} guarantees','bank':[[0,1],[2,3]],'transition':[[1,1],[0,0]]}
def validate(d):
 expected,hist=oracle.census(*d['cell']);assert d['counts']==expected and d['histogram']==hist
 assert expected[0]==ref['machines'] and hist==ref['group_orders']
 verdict=oracle.analyze(d['bank'],d['transition'],4);assert bool(verdict[0])==d['coverage'] and verdict[-1]==d['order'];assert d['prose']==f'{expected[0]} tables, {expected[3]} guarantees'
encoded=json.dumps(payload);validate(json.loads(encoded));mut=[]
for name in ('counts','coverage','order','prose','transition'):
 d=json.loads(encoded)
 if name=='counts':d[name][0]+=1
 elif name=='coverage':d[name]=False
 elif name=='order':d[name]+=1
 elif name=='prose':d[name]+=' wrong'
 else:d[name][0][0]=0
 changed=json.dumps(d);digest=hashlib.sha256(changed.encode()).hexdigest()
 try:validate(json.loads(changed))
 except AssertionError:mut.append(name)
assert len(mut)==5
path=P/'generated'/'empty_semantic_rebuild';path.mkdir(exist_ok=False);(path/'cell.json').write_text(encoded);validate(json.loads((path/'cell.json').read_text()))
out={'status':'PASS','finite_word_counterexample':found,'supplement_disconnected_s3':{'analysis':v,'global_lifts':lift},'actual_route_rehearsal':{'stage':'after original census freeze','semantic_rehash_mutations_rejected':mut,'empty_rebuild':True}}
(P/'VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
