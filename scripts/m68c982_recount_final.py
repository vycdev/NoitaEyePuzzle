"""Independent sealed-output recount; imports no puzzle search implementation."""
from m68c982_common import *
from m68c982_verify import reencrypt,cross972
from m68c982_nulls import null904

def main():
 boundary('4 independent recount begin');t=time.monotonic();calls=GEN/'CALLS982.jsonl';rows=[json.loads(s)for s in calls.read_text().splitlines()]if calls.exists()else[];counts=collections.Counter();cells={}
 for r in rows:
  inp=GEN/'calls'/(r['name']+'.in');out=GEN/'calls'/(r['name']+'.jsonl');assert sha(inp)==r['input_sha256']and sha(out)==r['output_sha256'];data=[json.loads(s)for s in out.read_text().splitlines()];summary=data[-1];hits=data[:-1]
  assert len(hits)==r['hits']==summary['hits'];assert r['exhaustive']==summary['exhaustive'];v=list(map(float,inp.read_text().split()));v=[int(x)if x.is_integer()else x for x in v];at=8
  for _ in range(6):at+=1+v[at]
  at+=83;ct=[];cr=[]
  for _ in range(9):n,k=v[at:at+2];at+=2;ct.append(v[at:at+n]);at+=n;cr.append(v[at:at+k]);at+=k
  assert at==len(v);assert list(map(len,cr))==SHAPES[next(c['S_star']for c in load(OUT/'FREEZE982.json')['order']if c['A']==r['A']and c['rule']==r['rule'])]
  for h in hits:
   assert reencrypt(h['text'],h['w'],h['q'],r['A'],r['rule'])==ct;assert all(b[:len(p)]==p for b,p in zip(h['text'],cr));cross972(ct,h,r['A'],r['rule'])
  counts['calls']+=1;counts['keys']+=len(hits);counts['caps']+=int(not r['exhaustive']);counts['empty']+=int(r['exhaustive']and not hits)
  c=cells.setdefault(r['cell'],collections.Counter());c[r['phase']+'_calls']+=1;c[r['phase']+'_keys']+=len(hits);c[r['phase']+'_caps']+=int(not r['exhaustive'])
 seals=[]
 for p in sorted((GEN/'seals').glob('*.json'))if(GEN/'seals').exists()else[]:
  s=load(p);actual={r['name']:r for r in rows if r['cell']==s['cell']and r['phase']==s['kind']};assert len(actual)==s['calls']==len(s['outputs'])
  for r in s['outputs']:assert all(actual[r['name']][k]==r[k]for k in['input_sha256','output_sha256'])
  seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
 nulls=[]
 for p in sorted((GEN/'nullcerts').glob('*.json'))if(GEN/'nullcerts').exists()else[]:
  cert=load(p);name=p.stem;parent=load(GEN/'packets'/(cert['parent']+'.json'));ct=parent['ciphertext'];saved=load(GEN/'packets'/(name+'.json'))['ciphertext'];pairs=parent.get('copy_pairs',[]);replayed,c=null904(ct,cert['seed'],pairs);assert replayed==saved
  assert c['null_sha256']==cert['null_sha256']and c['parent_sha256']==cert['parent_sha256']
  assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,saved));assert all(a[:n+1]==b[:n+1]for a,b,n in zip(ct,saved,OPEN));framing(saved)
  assert all(pattern(saved[b][s:s+n])==pattern(saved[d][u:u+n])for b,s,d,u,n in pairs);nulls.append(dict(name=name,seed=cert['seed'],sha256=sha(p),status='PASS'))
 # Recompute the gate decisions using only saved output bytes and answer files.
 grades=[]
 for p in sorted(p for p in OUT.glob('*_GATE982.json')if '_OWNER_GATE982'not in p.name):
  declared=load(p);name=declared['cell'];rs=[r for r in rows if r['cell']==name and r['phase']=='gate'];wrong=nullkeys=caps=recovered=0;mins=[];owner_good=0;wrongcaps=nullcaps=truthcaps=0
  for ap in sorted((GEN/'answers').glob(name+'_p*.json')):
   answer=load(ap);good=[];truthclosed=False
   for r in[r for r in rs if r['plant']==ap.stem]:
    hits=[json.loads(s)for s in(GEN/'calls'/(r['name']+'.jsonl')).read_text().splitlines()][:-1];caps+=int(not r['exhaustive'])
    if r['kind']=='null':nullkeys+=len(hits);nullcaps+=not r['exhaustive']
    elif r['entry_index']!=answer['hidden']:wrong+=len(hits);wrongcaps+=not r['exhaustive']
    else:good+=hits;truthclosed=r['exhaustive'];truthcaps+=not r['exhaustive']
   scores=[sum(a==b for a,b in zip(flatten(h['text']),flatten(answer['text'])))for h in good];mins.append(min(scores)if scores else 0);recovered+=bool(scores and min(scores)>=1007);owner_good+=bool(truthclosed and scores and min(scores)>=1007)
  assert [recovered,mins,wrong,nullkeys,caps]==[declared[k]for k in['recovered','correct_minimums','wrong_keys','null_keys','caps']]
  assert (declared['label']=='GATE_PASSES')==(recovered>=3 and wrong==nullkeys==caps==0 and len(rs)==12000);grades.append(declared)
  owner=load(OUT/(name+'_OWNER_GATE982.json'));assert [owner_good,wrongcaps,nullcaps,truthcaps,recovered]==[owner[k]for k in['recovered','wrong_caps','null_caps','truth_caps','plaintext_recovered']];assert(owner['label']=='GATE_PASSES')==(owner_good>=3 and wrong==nullkeys==wrongcaps==nullcaps==0)
 for rel,item in load(OUT/'PINS982.json')['files'].items():assert sha(ROOT/rel)==item['sha256'],rel
 charge('independent_recount_inclusive',time.monotonic()-t);save(OUT/'RECOUNT982.json',dict(status='PASS',search_imported=False,counts=dict(counts),cells={k:dict(v)for k,v in cells.items()},seals=seals,null_certificates=nulls,raw_gates=grades,owner_gate_labels={r['cell']:r['label']for r in load(OUT/'OWNER_GATES982.json')}));boundary('4 independent recount pass checkpoint')
if __name__=='__main__':main()
