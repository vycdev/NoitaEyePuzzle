"""Complete the separately qualified241fact envelope before ordered DFS."""
from rc1140_redteam import *
def chart_independent(body,n=83):
 row=list(range(n))
 if body:random.Random(1135000000+1000*n+body).shuffle(row)
 return row

def envelope_keys(keys,facts,n=83):
 charts=[chart_independent(b,n) for b in range(9)];inv=[{v:j for j,v in enumerate(c)} for c in charts];alive=[];rejected=[]
 for key in keys:
  k,u,v=key;ui=pow(u,-1,n);bad=[]
  for i,f in enumerate(facts):
   g,h,c,d=f['edge'];x=ui*(g-v)%n;y=ui*(h-v)%n
   if inv[c][x]==inv[d][y]:bad.append(i)
  if bad:rejected.append(dict(key=key,first_fact=bad[0],all_facts=bad))
  else:alive.append(key)
 return alive,rejected

def controls_chain():
 rows=[]
 for i in range(12):
  n=5+2*(i%2);A=2;cls=['FINITE','DECK'][i%2];mask=i%2;rng=random.Random(1140330000+i);key=[rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(5)] for _ in range(2)];ct=literal35(cls,mask,key,pt,n,A,switch=2)
  facts=[dict(edge=[ct[b][t],ct[b][t+1],0 if t<2 else b,0 if t+1<2 else b]) for b in range(2) for t in range(4)]
  keys=[[0,u,v] for u in range(1,n) for v in range(n)];actual,_=envelope_keys(keys,facts,n);expected=[]
  # Scalar literal name every site in each chart; explicitly enumerate all
  # unequal raw origin pairs, independent of inverse-chart comparisons.
  for kk in keys:
   _,u,v=kk;okay=True
   for f in facts:
    g,h,c,d=f['edge'];C0=chart_independent(c,n);C1=chart_independent(d,n)
    if not any((u*C0[x]+v)%n==g and (u*C1[y]+v)%n==h for x in range(n) for y in range(n) if x!=y):okay=False;break
   if okay:expected.append(kk)
  assert actual==expected and [0,*key] in actual,(i,actual,expected,key)
  rows.append(dict(case=i,seed=1140330000+i,n=n,A=A,chart_boundary=True,complete_keys_equal=True,true_key_kept=True))
 write(R/'CHAIN_REPAIR_CONTROLS1140.json',dict(status='PASS',fresh_reduced=rows,reason='The initial independent DFSsample omitted the preceding241fact envelope. Prefix-only survivors are not CORESCREEN2survivors. Complete conjunction replay uses the same complete DFSkey sets and independently rebuilt envelope; no scientific failure is regraded.'))

def main():
 clock('stage2_full_chain_repair_before');controls_chain();prior=read(R/'REDTEAM1140.json');write(R/'REDTEAM_PREFIX_ONLY1140.json',dict(**prior,qualification='INCOMPLETE_CHAIN_PROBE_ZERO_FULL_CHAIN_DISAGREEMENT_CREDIT'))
 leads=read(R/'RED_TEAM_DISAGREES1140.json');write(R/'REDTEAM_PREFIX_LEADS1140.json',leads);facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];allkeys=[[0,u,v] for u in range(1,83) for v in range(83)];allowed,reject=envelope_keys(allkeys,facts);assert len(allowed)==6640
 byid={r['id']:r for r in leads['designs']};rows=[];re_admitted=[];rejected_leads=[]
 for line in (G/'redteam_rows.jsonl').open():
  row=json.loads(line);row['prefix_only_keys']=row['returned_keys']
  if row['group'].startswith('CORESCREEN2'):
   keys=byid[row['id']]['keys'] if row['returned_keys'] else [];kept,rej=envelope_keys(keys,facts);row.update(returned_keys=len(kept),agreement=not kept,independent_pair_envelope_domain=6806,independent_pair_envelope_keys=len(allowed),pair_rejected=rej)
   if keys and not kept:rejected_leads.append(dict(id=row['id'],keys=keys,rejecting_facts=rej,full_chain_survivors=0))
   if kept:re_admitted.append(dict(row,keys=kept,status='RED_TEAM_DISAGREES'))
  rows.append(row)
 op=G/'redteam_full_chain_rows.jsonl';op.write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows));groups={g:dict(tested=sum(r['group']==g for r in rows),agreed=sum(r['group']==g and r['agreement'] for r in rows),disagreed=sum(r['group']==g and not r['agreement'] for r in rows)) for g in sorted({r['group'] for r in rows})}
 write(R/'RED_TEAM_DISAGREES1140.json',dict(status='NO_FULL_CHAIN_DISAGREEMENT',quarantined_prefix_only_leads=rejected_leads,re_admitted=re_admitted,historical_prefix_freeze=pin(R/'REDTEAM_PREFIX_LEADS1140.json'),reason='Both prefix-only keys[0,74,77]fail envelopefact4=[5,11,0,6]. Preserve the earlier provisional checkpoints; do not credit them as full-chain disagreements. Conservatively carry both designs into Stage3where the full chain decides them again.'))
 write(R/'REDTEAM1140.json',dict(status='RED_TEAM_DISAGREES' if re_admitted else 'AGREES',groups=groups,re_admitted=re_admitted,provisional_leads=rejected_leads,conservative_Stage3_carry=[dict(id=r['id'],family='DECK',mask=int(r['id'].split('_')[1],16)) for r in rejected_leads],details=pin(op),controls=pin(R/'REDTEAM_CONTROLS1140.json'),fresh_chain_controls=pin(R/'CHAIN_REPAIR_CONTROLS1140.json'),envelope=dict(total=6806,surviving=6640,rejecting_facts=dict(collections.Counter(r['first_fact'] for r in reject))),new_Eye_imports=0))
 clock('stage2_full_chain_complete',groups=groups);checkpoint('stage2 independently complete241fact and ordered DFSconjunction; quarantine prefix-only leads')
if __name__=='__main__':main()
