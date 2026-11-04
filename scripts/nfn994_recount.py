"""Separate parser/recount: no production search or action-table generator import."""
from nfn994_common import *
from nfn994_physical import encrypt

def parse(p):
 tokens=p.read_text().split();pos=0
 def take():
  nonlocal pos
  z=tokens[pos];pos+=1;return z
 N,A,B,base=[int(take())for _ in range(4)];cap=float(take());limit,mode,fault,skip=[int(take())for _ in range(4)];dom=[]
 for _ in range(4):le=int(take());dom.append([int(take())for _ in range(le)])
 q=[int(take())for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  le,cl=int(take()),int(take());ct.append([int(take())for _ in range(le)]);crib.append([int(take())for _ in range(cl)])
 assert pos==len(tokens);return dict(n=A,dom=dom,q=q,ct=ct,crib=crib,cap=cap,mode=mode,fault=fault,skip=skip)

def source_text(ans):
 alpha=ans['alpha']
 if ans['kind']=='document':
  item=next(z for z in read(R/'SOURCES994.json')['sources']if z['id']==ans['source']);path=G/'sources'/(alpha+'_'+item['filename']);text=path.read_text();assert sha(path)==item['normalization'][alpha]['sha256']
 else:
  rng=random.Random(ans['seed']);rows=[]
  for _ in range(10000):
   lat=(rng.randrange(-90,91),rng.randrange(10000));lon=(rng.randrange(-180,181),rng.randrange(10000));year=rng.randrange(1900,2100);month=rng.randrange(1,13);day=rng.randrange(1,29);code=rng.randrange(1000000)
   rows.append(f'{lat[0]}.{lat[1]:04d} {lon[0]}.{lon[1]:04d} {year:04d} {month:02d} {day:02d} {code:06d}\n')
  raw=''.join(rows);text=''.join(c if c in'0123456789'else'|'for c in raw)if alpha=='D11'else''.join(c for c in raw if c in'0123456789')
 assert hashlib.sha256(text.encode()).hexdigest()==ans['source_normalized_sha256']
 for b,row in enumerate(ans['text']):
  for t,a in enumerate(row):
   group=ans['ids'][OFF[b]+t];pos=ans['origins'][str(group)];assert ALPH[alpha][a]==text[pos]
 return len(ans['text'])

def main():
 clock('stage5_recount_before');start=time.monotonic();calls=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()];witnesses=chars=mutants=0;classes=collections.Counter();statuses=collections.Counter();terminal_cells=0;null_checks=0;worst=[];aggregate=collections.defaultdict(collections.Counter)
 for rec in calls:
  name=rec['name'];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==rec['input_sha256']and sha(op)==rec['output_sha256'];data=parse(ip);rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];diag=rows[-2];hs=rows[:-2]
  for k in ['hits','nodes','words','exhaustive','status']:assert summary[k]==rec[k]
  assert len(hs)==summary['hits'];domain=math.prod(map(len,data['dom']))
  if summary['exhaustive']:assert summary['words']==domain-(data['fault']==2)
  for h in hs:
   assert all(x in d for x,d in zip(h['w'],data['dom']))
   if data['fault']==1:
    assert sorted(h['q'])!=list(range(83));mutants+=1;continue
   assert sorted(h['q'])==list(range(83));assert all(q<0 or q==h['q'][i]for i,q in enumerate(data['q']))
   assert all(b[:len(c)]==c for b,c in zip(h['text'],data['crib']))
   assert encrypt(rec['model'],h['w'],h['q'],h['text'],data['n'])==data['ct'];witnesses+=1;chars+=sum(map(len,h['text']))
  for b,t,occ,*counts in diag['deaths']:
   assert occ==1+data['ct'][b][:t].count(data['ct'][b][t]);assert all(x>=0 for x in counts);terminal_cells+=1
  assert not diag['cap_frontier']or len(diag['cap_frontier'])==len(data['ct'])
  for b,t in enumerate(diag['cap_frontier']):assert 0<=t<=len(data['ct'][b])
  stage=name.split('_')[0];classes[stage]+=1;statuses[summary['status']]+=1
  if stage=='ladder':
   kind='truth'if name.endswith('_truth')else'null';key=f"{rec['model']}_{rec['n']}_{kind}"
   for d in diag['deaths']:aggregate[key][tuple(d[:3])]+=sum(d[3:])
  keyword_diagnostic=None
  if stage in ['pilot','ladder','fallback','gate']and name.endswith('_truth'):
   parts=name.split('_');j=int(parts[1]);i=int(parts[-2]);ansstage='ladder'if stage=='fallback'else stage;answer=read(G/'answers'/f'{ansstage}_{j}_{i}.json');rank=0
   for val,domain_values in zip(answer['w'],data['dom']):rank=rank*len(domain_values)+domain_values.index(val)
   completed=summary['exhaustive']or rank<summary['words']-1
   if completed:assert any(h['w']==answer['w']and h['text']==answer['text']for h in hs),'Completed planted keyword skipped its legal plaintext witness'
   keyword_diagnostic=dict(planted_keyword_rank0=rank,position='completed'if completed else'not_reached'if rank>=summary['words']else'active_when_capped',report_only_after_seal=True)
  if stage in ['pilot','ladder','fallback','gate','eye']:
   death=sorted(diag['deaths'],key=lambda r:sum(r[3:]),reverse=True)
   worst.append(dict(name=name,model=rec['model'],n=rec['n'],status=summary['status'],keyword_frontier=keyword_diagnostic,keys=summary['hits'],seconds=rec['wall_seconds'],words=summary['words'],domain=domain,completed_keyword_lower_fraction=rec['completed_keyword_lower_fraction'],cap_frontier=diag['cap_frontier'],cap_frontier_label_occurrence=[None if t==len(data['ct'][b])else 1+data['ct'][b][:t].count(data['ct'][b][t])for b,t in enumerate(diag['cap_frontier'])],death_top=death[:3]))
 for rec in calls:
  name=rec['name'];parts=name.split('_');stage=parts[0]
  if stage not in ['pilot','ladder','fallback','gate']or not parts[-1].startswith('null'):continue
  j=int(parts[1]);i=int(parts[-2]);k=int(parts[-1][4:]);null_input=parse(G/'inputs'/(name+'.in'));parent_name='_'.join(parts[:-1]+['truth']);parent=parse(G/'inputs'/(parent_name+'.in'))['ct'];nu=null_input['ct']
  if stage in ['ladder','fallback']:cert=read(R/f'LADDER_NULL_CERTIFICATES_{j}.json')['rows'][2*i+k]
  else:cert=read(R/f'{stage.upper()}_{j}.json')['null_certificates'][2*i+k]
  assert cert['label']=='NULL_CERTIFIED'and digest(parent)==cert['parent_sha256']and digest(nu)==cert['null_sha256'];validate_framing(nu);perm=cert['permutation'];assert sorted(perm)==list(range(83))
  for b in range(9):
   assert collections.Counter(parent[b])==collections.Counter(nu[b]);assert parent[b][:OPEN[b]+1]==nu[b][:OPEN[b]+1];assert all(a!=z for a,z in zip(nu[b],nu[b][1:]))
  for b,t,c,u,le in PAIRS:assert pattern(nu[b][t:t+le])==pattern(nu[c][u:u+le])
  for h in cert['witnesses']:
   b,c=h['body_pair'];t,u=h['starts'];le=h['length'];left=nu[b][t:t+le];right=nu[c][u:u+le];assert pattern(left)==pattern(right)and le-len(set(left))==h['repeat_strength']and sum(a==z for a,z in zip(left,right))==h['literal']
   for body,offset in [(b,t),(c,u)]:
    assert nu[body][offset:offset+le]==[perm[y]for y in parent[body][offset:offset+le]]
    for border in [offset-1,offset+le]:
     if 0<=border<L[body]:assert nu[body][border]==parent[body][border]
  null_checks+=1
 seals=[]
 for p in sorted(R.glob('*SEAL*.json')):
  x=read(p)
  if 'outputs'not in x:continue
  for row in x['outputs']:assert sha(G/'outputs'/(row['name']+'.jsonl'))==row['sha256']
  seals.append(dict(file=p.name,outputs=len(x['outputs']),sha256=sha(p)))
 answers=0;answer_chars=0
 for p in sorted(R.glob('*_INPUTS_*.json')):
  for row in read(p)['rows']:
   ap=G/'answers'/(row['name']+'.json');assert sha(ap)==row['answer_sha256'];ans=read(ap);source_text(ans);assert ans['passages']==18 and ans['forks']==36;geometry(ans['text']);ct=encrypt(ans['model'],ans['w'],ans['q'],ans['text'],len(ALPH[ans['alpha']]));assert digest(ct)==row['ciphertext_sha256'];validate_framing(ct);answers+=1;answer_chars+=1027
 for row in read(R/'PINS994.json')['rows']:
  if not row.get('missing'):assert sha(ROOT/row['path'])==row['sha256']
 for row in read(R/'GENERATOR_LINEAGE994.json')['rows']:assert sha(ROOT/row['path'])==row['sha256']
 if(R/'FREEZE994.json').exists():
  frozen=read(R/'FREEZE994.json')
  assert sha(ROOT/frozen['stage2_evidence'])==frozen['stage2_sha256']
  for path,h in frozen['scripts'].items():assert sha(ROOT/path)==h
  assert sha(R/'NUMPORT994.md')==frozen['port_sha256']and sha(R/'SOURCES994.json')==frozen['sources_sha256']
 for row in read(R/'BUILD994.json')['tables']:assert sha(G/'tables'/f"{row['model']}_{row['n']}.actions")==row['sha256']
 assert sha(G/'engine')==read(R/'BUILD994.json')['binary_sha256']
 write(R/'DEATH_DIAGNOSTICS994.json',dict(indexing='body0..8,position0based,labeloccurrence1basedwithinbody',death_columns=['body','position','label_occurrence','invalid_reader','crib_mismatch','prefix_binding','empty_frontier'],rows=worst,aggregate_all_terminal_events={k:[dict(body=b,position=t,label_occurrence=o,events=count)for(b,t,o),count in v.most_common(12)]for k,v in aggregate.items()},scope='All recorded terminal events, not independent samples. Capped frontier is one visited leaf, not deepest reach or a population rejection.'))
 result=dict(status='PASS',calls=len(calls),by_stage=dict(classes),statuses=dict(statuses),physical_witnesses=witnesses,physical_characters=chars,intentionally_invalid_fault_witnesses=mutants,terminal_histogram_cells_checked=terminal_cells,independent_null_certificates_checked=null_checks,seals=seals,answers=answers,answer_characters=answer_chars,source_pins_preserved=True,all_own_outputs_accounted=True)
 write(R/'RECOUNT994.json',result);charge('separate_recount',time.monotonic()-start);clock('stage5_recount_checkpoint',calls=len(calls),witnesses=witnesses)
if __name__=='__main__':main()
