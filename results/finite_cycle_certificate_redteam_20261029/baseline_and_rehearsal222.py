import itertools,json,hashlib
import audit222 as a,check_exports222 as c
P=c.BASE
fixture=c.maps_in(json.loads((P/'STRICT_WITNESS.json').read_text())['maps'])
inverses=[{v:k for k,v in m.items()} for m in fixture]
steps=list(itertools.permutations(range(4),2))
def walk(x,seq):
    for i,j in seq:
        if x not in fixture[j] or fixture[j][x] not in inverses[i]:return None
        x=inverses[i][fixture[j][x]]
    return x
zero=comm=0
for length in range(1,5):
 for seq in itertools.product(steps,repeat=length):
    if sum(a.K[j]-a.K[i] for i,j in seq)==0:
     for x in range(3):
      y=walk(x,seq)
      if y is not None:zero+=1;assert y==x
for i,j in steps:
 for k,l in steps:
  for x in range(3):
   y=walk(x,[(i,j),(k,l),(j,i),(l,k)])
   if y is not None:comm+=1;assert y==x
manifest=json.loads((P/'MANIFEST.json').read_text());results={}
for status in ('REFUTED','UNRESOLVED','MISMATCH','STOP'):
 name='generated/rehearsal_'+status+'.json';data=(P/name).read_bytes(); rec=manifest['ignored_bulk'][name];assert len(data)==rec['bytes'] and hashlib.sha256(data).hexdigest()==rec['sha256']; obj=json.loads(data); assert obj['status']==status
 if status=='REFUTED':c.check(fixture,3,obj['certificate']); state='verified against exported strict fixture maps'
 else:state='authenticated; original map arrows not exported, certificate not independently verified'
 results[status]=state
print(json.dumps({'baseline_strict_fixture':{'zero_word_defined_points':zero,'commutator_defined_points':comm,'obstructions':0},'rehearsals':results},indent=2))
