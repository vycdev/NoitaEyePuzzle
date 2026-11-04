"""Independent saved-call tally, physical witnesses and matched-null certificates."""
from cr1036_common import *
from cr1036_physical import physical
ctx={};definitions(ROOT/'scripts/cr1033_recount.py',['parse_many','pattern','lcp'],ctx)
parse_many=ctx['parse_many'];pattern=ctx['pattern'];lcp=ctx['lcp'];ctx.update(Path=Path)

def null_checks(parent,child,cert,seed,general=False):
 flat=sum(parent,[]);cf=sum(child,[]);off=[sum(L[:j])for j in range(9)];mask=[False]*1027;fixed=[False]*1027
 for j,n in enumerate(SHAPE):fixed[off[j]:off[j]+n+1]=[True]*(n+1)
 for h in cert['blocks']:
  for j,s in[(h['i'],h['s']),(h['j'],h['u'])]:
   for p in range(s,s+h['n']):mask[off[j]+p]=True
   for p in[s-1,s+h['n']]:
    if 0<=p<L[j]:fixed[off[j]+p]=True
 free=[p for p in range(1027)if not mask[p]and not fixed[p]]
 checks=dict(seed=cert['seed']==seed,lengths=list(map(len,child))==L,label_set=set(flat)==set(cf),histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child)),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2)),fixed=all(not f or x==y for f,x,y in zip(fixed,flat,cf)),blocks=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in cert['blocks']),changed=sum(x!=y for x,y in zip(flat,cf))>=30,free_changed=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10),builder_checks=all(cert['checks'].values()))
 if general:
  checks['adjacency_profile']=all([x==y for x,y in zip(p,p[1:])]==[x==y for x,y in zip(q,q[1:])]for p,q in zip(parent,child));checks['protected_literal']=all(not m or x==y for m,x,y in zip(mask,flat,cf))
 else:
  per=cert['permutation'];checks.update(all83=set(cf)==set(range(83)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),permutation=sorted(per)==list(range(83)),protected=all(not m or y==per[x]for m,x,y in zip(mask,flat,cf)),block_counts=all(h['n']-len(set(child[h['i']][h['s']:h['t']]))==h['rich']and sum(x==y for x,y in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]))==h['literal']for h in cert['blocks']))
 assert all(checks.values()),checks
 return checks

def main():
 clock('recount_before');controls=read(R/'CONTROLS1036.json');models=read(R/'PRICING1036.json')['admitted'];pilot=read(R/'PILOT1036.json');calls=[json.loads(s)for s in(G/'CALLS1036.jsonl').read_text().splitlines()];assert len(calls)==len({c['name']for c in calls});byname={c['name']:c for c in calls};packets=roots=0;inner=wall=0
 for c in calls:
  for f in ['input','output','table']:assert sha(c[f]['path'])==c[f]['sha256']
  ps=parse_many(c['input']['path']);out=[json.loads(s)for s in Path(c['output']['path']).read_text().splitlines()];assert len(ps)==c['packets']and len(out)==c['returned_packets']
  for p,o in zip(ps,out):
   assert len(set(o['survivor_ids']))==len(o['survivor_ids']);assert all(v//p['a']in p['domains'][0]and v%p['a']in p['domains'][1]for v in o['survivor_ids'])
   if o['status']=='ROOT_CENSUS':assert o['words']==math.prod(map(len,p['domains']))
   roots+=o['words'];inner+=o['seconds']
  packets+=len(out);wall+=c['wall_seconds']
 # Second consumer: direct deck pulls at emitted reader chart sites.
 truthchars=0;truths=0
 for m in models:
  tab=tablepath_for(m).read_bytes()
  for i in range(2):
   ans=read(G/f'answers/truth_{m}_{i}.json');w,q=ans['w'],ans['q'];text=ans['text'];decoded,enc=physical(m,83,27,w,q,ct=ans['ct']);assert decoded==text and enc==ans['ct']
   for body,ct in zip(text,ans['ct']):
    deck=list(range(83));out=[]
    for z in body:
     out.append(q.index(deck[3*z]));off=((w[0]*27+w[1])*27+z)*83;act=tab[off:off+83];deck=[deck[p]for p in act]
    assert out==ct
   truths+=1;truthchars+=sum(map(len,text))
 # Recompute pilot survival and selectivity from all frozen output files.
 seal=read(R/'PILOT_INPUT_SEAL1036.json');jobs=[j for k in ['null','plant']for j in seal['jobs']if j['kind']==k];outs={m:[json.loads(s)for s in Path(byname['pilot_'+m]['output']['path']).read_text().splitlines()]for m in models};pilotchecks=[]
 for c in pilot['cases']:
  at=next(i for i,j in enumerate(jobs)if j['kind']=='plant'and j['case']==c['case']);ans=read(G/f"answers/pilot{c['case']}.json");surv=27*ans['w'][0]+ans['w'][1]in outs[ans['model']][at]['survivor_ids'];dead=sum(not outs[m][at]['survivor_ids']for m in models if m!=ans['model']);assert surv==c['true_root_survives']and dead==c['other_variants_killing_opening'];pilotchecks.append(dict(case=c['case'],true_root_survives=surv,other_dead=dead))
 for r in pilot['null_rates']:
  ns=[o for j,o in zip(jobs,outs[r['model']])if j['kind']=='null'];assert sum(bool(o['survivor_ids'])for o in ns)==r['surviving_entries']and r['LOW_POWER']==(r['rate']>.25)
 nulls=0;general=0
 for j in seal['jobs']:
  if j['kind']!='null':continue
  ans=read(G/f"answers/pilot{j['case']}.json");p=read(j['path']);cert=read(j['certificate']['path']);isgen=cert['status']=='CERTIFIED_GENERALIZED_SYNTHETIC';null_checks(ans['ct'],p['ct'],cert,1036230000+4*j['case']+j['null'],isgen);nulls+=1;general+=isgen
 census=[];pairs=[];eye_nulls=0
 if (R/'EYE_ACCESS1036.json').exists():
  parent=read(G/'EYE_INPUT1036.json')['ciphertext']
  for s in(G/'EYE_NULLS1036.jsonl').read_text().splitlines():
   z=json.loads(s);null_checks(parent,z['ciphertext'],z['certificate'],1036900000+4*z['entry']);eye_nulls+=1
  cc=read(R/'CENSUS1036.json');protocol=read(R/'CENSUS_PROTOCOL1036.json')
  from scipy.stats import binomtest
  for s in cc['rules']:
   z=read(s['records']['path']);assert sha(s['records']['path'])==s['records']['sha256'];ns,es=z['counts'];assert len(ns)==len(es)==1534
   for kind,counts in [('null',ns),('eye',es)]:
    o=[json.loads(v)for v in Path(byname['census_'+s['model']+'_'+kind]['output']['path']).read_text().splitlines()];assert [len(v['survivor_ids'])if v['status']=='ROOT_CENSUS'else None for v in o]==counts
    for j,v in enumerate(o):
     for root in v['survivor_ids']:pairs.append(dict(variant=s['model'],kind=kind,entry=j,root=root,keyword=[root//27,root%27,0,0]))
    assert sum(bool(v)for v in counts)==s[kind+'_surviving_entries']
   E=sum(bool(e)and not n for e,n in zip(es,ns));N=sum(bool(n)and not e for e,n in zip(es,ns));p=float(binomtest(E,E+N,.5,alternative='greater').pvalue)if E+N else 1.
   assert p==s['one_sided_exact_p']and E==s['eye_only']and N==s['null_only'];assert s['SIGNAL']==(p<protocol['comparison']['bonferroni_threshold']and not s['LOW_POWER'])
   census.append(dict(variant=s['model'],eye=s['eye_surviving_entries'],null=s['null_surviving_entries'],E=E,N=N,p=p,threshold=s['threshold'],exact_p_numerator=str(sum(math.comb(E+N,k)for k in range(E,E+N+1)))if E+N else'1',exact_p_denominator=str(2**(E+N))if E+N else'1'))
 write(R/'SURVIVING_PAIRS1036.json',dict(count=len(pairs),pairs=pairs,semantics='Necessary root compatibility only; no legal complete-key claim.'))
 write(R/'RECOUNT1036.json',dict(status='PASS',calls=len(calls),packets=packets,root_checks=roots,inner_seconds=inner,call_wall_seconds=wall,truths=truths,truth_characters=truthchars,normal_tiny_sets=sum(r['cases']for r in controls['reduced']),sensitive_faults=len(controls['faults']),pilot_checks=pilotchecks,pilot_nulls_independently_recertified=nulls,generalized_synthetic_nulls=general,Eye_nulls_independently_recertified=eye_nulls,census=census,journal=pin(G/'CALLS1036.jsonl'),naming_calls=0,gate_credit=0))
 clock('recount_complete',calls=len(calls),roots=roots,truth_characters=truthchars,nulls=nulls+eye_nulls)
def tablepath_for(m):return G/f'tables/{m}_N83_A27_normal.actions'
if __name__=='__main__':main()
