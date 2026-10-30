import json,hashlib,random,time,pathlib,gc,sys,os
from audit import Builder,actions,direct,inverse,dump,P,G
R=pathlib.Path(os.environ.get('AUDIT_PRODUCER',str(P.parent/'cycle3_sparse_trajectory_factorization_20261030')))
receipts=json.loads((R/'TIMING_RECEIPTS.json').read_text())['rows']
seals=json.loads((R/'MAIN_INPUT_SEAL.json').read_text())['packets']
outputs=json.loads((R/'OUTPUT_SEAL.json').read_text())['rows']
manifest=json.loads((R/'GENERATED_MANIFEST.json').read_text())['files']
def packet(seed,key):
    n=20;A=6;rng=random.Random(seed)
    rng.sample(range(n),n)
    for a in range(A):rng.choice(actions(n,a,A))
    prefix=[i%A for i in range(8)];shared=[rng.randrange(A) for _ in range(8)]
    words=[]
    for length,k in zip((40,48,56),(16,16,8)):
        base=(prefix+shared)[:k];words.append(base+[rng.randrange(A) for _ in range(length-k)])
    return {'n':n,'reads':[2*a for a in range(A)],'shuffle':[(i+1)%n for i in range(n)],'words':words,'cipher':direct(n,words,key['deck'],key['actions'])}
def blob(obj):return (json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()
for row in receipts:
    p=packet(row['seed'],row['output']['key']);b=blob(p);s=seals[str(row['seed'])]
    assert hashlib.sha256(b).hexdigest()==s['sha256'] and len(b)==s['bytes'],row['seed']
print('all packet seals match',flush=True)
if '--packets-only' in sys.argv:sys.exit()
result=[]
for row in receipts:
    t=time.monotonic();o=row['output'];key=o['key'];p=packet(row['seed'],key);n=p['n'];acts=key['actions'];deck=key['deck']
    assert o['status']=='SAT' and sorted(deck)==list(range(n)) and len(acts)==6
    for a,act in enumerate(acts):assert tuple(act) in actions(n,a,6)
    assert direct(n,p['words'],deck,acts)==p['cipher']==inverse(n,p['words'],deck,acts)
    b=Builder(n,6,p['words'],p['cipher'],row['arm']=='variant');model=b.extend(deck,acts);assert b.verify(model)
    assert len(b.rev)-1==o['variables'] and len(b.cl)==o['clauses'],(row['seed'],row['arm'],len(b.rev)-1,len(b.cl))
    result.append({'seed':row['seed'],'arm':row['arm'],'status':'SAT','packet_hash_match':True,'physical':True,'owned_full_assignment':True,'variables':len(b.rev)-1,'clauses':len(b.cl),'seconds':time.monotonic()-t,'producer_original_output_hash_verified':False,'producer_original_cnf_hash_verified':False})
    print(row['seed'],row['arm'],result[-1]['seconds'],flush=True)
    del b,model;gc.collect()
dump(P/'OWN_CERTIFICATE_SEAL.json',{'rows':result,'interpretation':'Owned CNF and full assignment verified; original output and original CNF hashes not reconstructed.'})
