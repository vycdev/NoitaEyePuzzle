"""Recompute consumed unary domains only; certify deletion-minimal facts."""
from ud1100_checker import *

def historical_calls():
 out=[]
 for dirname,step in [('bs1094',1094),('m88_1098',1098)]:
  p=ROOT/f'generated/{dirname}/calls{step}.jsonl'
  for line in p.read_text().splitlines():
   c=json.loads(line);label=c['label']
   keep=(label.startswith('FAMILY_eye_') if step==1094 else '_eye_' in label)
   if keep:out.append(dict(step=step,call=c,kind='eye' if '_parent' in label else 'null'))
 assert len(out)==1995 and sum(r['kind']=='eye' for r in out)==399
 return out

def gate_calls():
 rows=[]
 for name in ['RESIST','FAMILY']:
  p=ROOT/f'results/banksweep_1094_20261106/{name}_GRADE1094.json';g=read(p)
  for r in g['rows']:
   i=r['case'] if 'case' in r else r['i']
   if name=='RESIST':label=f'RESIST_gate_plant{i}'
   else:
    pair=r.get('planted_pair',r.get('planted_member',r.get('member_pair')))
    if pair is None:pair=read(ROOT/'results/banksweep_1094_20261106/FAMILY_FREEZE1094.json')['plant_pairs'][i]
    label=f'FAMILY_gate_plant{i}_BANK_{pair[0]:02d}_{pair[1]:02d}'
   rows.append((1094,label))
 for name in ['REED16','ROTOR4','OFFSET4']:
  for r in read(ROOT/f'results/marathon88_1098_20261106/{name}_GRADE1098.json')['rows']:
   rows.append((1098,f'{name}_gate_plant{r["case"]}_k{r["planted_key"]:04d}'))
 allcalls={}
 for dirname,step in [('bs1094',1094),('m88_1098',1098)]:
  for line in (ROOT/f'generated/{dirname}/calls{step}.jsonl').read_text().splitlines():
   c=json.loads(line);allcalls[(step,c['label'])]=c
 return [allcalls[k] for k in rows]

def main():
 clock('stage1_before');pushed(R/'PINS1100.json');calls=historical_calls();checks=[];cores=[];mismatches=[]
 # Uniform sample of40 consumed parent-null member calls; seed fixed before reads.
 nulls=[r for r in calls if r['kind']=='null'];sample=random.Random(1100010000).sample(nulls,40);selected={r['call']['label'] for r in sample}
 for i,row in enumerate(calls):
  c=row['call'];ip=ROOT/c['input']['path'];op=ROOT/c['output']['path'];assert sha(ip)==c['input']['sha256'] and sha(op)==c['output']['sha256'];d=read(ip);m=d['recipe'];ct=d['ciphertext'];T=physical(m,ct);domains=unary(m,ct,T);old=read(op)['initial_domains'];same={str(y):sorted(v) for y,v in domains.items()}==old;empty=any(not v for v in domains.values());ok=same and empty and c['status']=='COMPLETE' and c['classes']==0
  checks.append(dict(label=c['label'],kind=row['kind'],input=c['input'],output=c['output'],same_domains=same,empty=empty));
  if not ok:mismatches.append(checks[-1]);break
  if row['kind']=='eye' or c['label'] in selected:
   cert=minimal_core(m,ct,T);cores.append(dict(label=c['label'],kind=row['kind'],member=m,core=cert,input=c['input']))
  if (i+1)%100==0:print('CHECKED',i+1,flush=True)
 plants=[]
 if not mismatches:
  for c in gate_calls():
   d=read(ROOT/c['input']['path']);domains=unary(d['recipe'],d['ciphertext']);ok=all(domains.values());plants.append(dict(label=c['label'],input=c['input'],nonempty=ok))
   if not ok:mismatches.append(plants[-1]);break
 cp=G/'stage1_checks.json';write(cp,dict(calls=checks,plants=plants));corepath=G/'stage1_cores.json';write(corepath,dict(cores=cores))
 summary=dict(status='CHECKER_MISMATCH' if mismatches else 'PASS',eye_members=sum(r['kind']=='eye' for r in checks),null_member_calls=sum(r['kind']=='null' for r in checks),gate_plants=len(plants),domain_agreements=sum(r['same_domains'] for r in checks),cores=len(cores),eye_cores=sum(r['kind']=='eye' for r in cores),null_cores=sum(r['kind']=='null' for r in cores),core_sizes=dict(collections.Counter(r['core']['size'] for r in cores)),core_types=dict(collections.Counter(r['core']['classification'] for r in cores)),checks=pin(cp),certificates=pin(corepath),mismatches=mismatches,naming_search=False,selector=False,checker=pin(ROOT/'scripts/ud1100_checker.py'))
 write(R/'CHECKER1100.json',summary);print(canon(summary),flush=True)
 if mismatches:clock('stage1_checker_mismatch');checkpoint('stage1 STOP checker mismatch');return
 # Inventory recurrence geometry before choosing the shared design-level fact.
 motifs=collections.Counter(tuple(r['core']['relative_clocks']) for r in cores if r['kind']=='eye');write(R/'CORE_ANATOMY1100.json',dict(motifs=[dict(relative_clocks=k,count=v) for k,v in motifs.most_common()],classification=summary['core_types'],smallest=sorted([dict(label=r['label'],core=r['core']) for r in cores if r['kind']=='eye'],key=lambda r:(r['core']['size'],r['label']))[:6],note='Each stored occurrence is one unary fact. Certificates prove UNSAT and give a legal site for every one-fact deletion. No naming search or source-language assumption.'))
 clock('stage1_domains_complete',eye=summary['eye_members'],nulls=summary['null_member_calls'],plants=len(plants))
if __name__=='__main__':main()
