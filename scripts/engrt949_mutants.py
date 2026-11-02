from engrt949_native import *
from engrt949_domains import *

def make_pilot():
 ind=Independent();rows=[]
 for A in [27,30]:
  for ri,rule in enumerate(RULES):
   for ci,w in enumerate([[0]*6,[1]*6,[1,0,1,0,1,0],[0,1,0,1,0,1],[14]*6]):
    seed=949010000+A*100+ri*10+ci;rng=random.Random(seed);pt=[[rng.randrange(A)for _ in range(n)]for n in L];k=w+[7,11];ct=ind.encrypt(A,rule,pt,k);labels=[[routeof(w),7,11]];fixed=w if ci==4 else [-1]*6;domain=A if ci==4 else 3;keys=domainkeys(domain,labels,fixed)
    for kind in ['PLANT','FIRST_BAD','LAST_BAD']if ci in [0,4]else ['PLANT']:
     cipher=[b[:]for b in ct]
     if kind!='PLANT':
      b=0 if kind=='FIRST_BAD'else 8;t=L[b]-1
      # Choose the first face provably illegal under the planted key at this exact site.
      for face in range(83):
       cipher[b][t]=face;_,depth=ind.decode(A,rule,cipher,k)
       if depth[b]==t:break
      else:raise AssertionError('NO_BAD_FACE')
     row=dict(id=f'A{A}_{rule}_{ci}_{kind}',A=A,rule=rule,seed=seed,ciphertext=cipher,labels=labels,fixed=fixed,domain=domain,lo=0,hi=len(keys),keys=keys)
     expected=ind.search(A,rule,cipher,keys);row['expected_hits']=expected['hits'];rows.append(row)
 write(G/'mutant_packets.json',rows);write(R/'MUTANT_FREEZE.json',dict(packets=len(rows),path='generated/mutant_packets.json',sha256=sha(G/'mutant_packets.json'),required_caught=10,total_mutants=12,frozen_before_mutant_builds=True))

def mutants():
 source=(ROOT/'scripts/a30_speed942_engine.cpp').read_text();mutations=[
 ('lazy_unknown_prunes','if((bound&need)!=need){blocked=true;break;}','if((bound&need)!=need){return 0;}','UNKNOWN mistaken for illegal reader'),
 ('rank_lo_plus_one','if(selected932==2){search_signature942','lo++;if(selected932==2){search_signature942','half-open interval loses first key'),
 ('rank_hi_minus_one','if(selected932==2){search_signature942','if(hi>lo)hi--;if(selected932==2){search_signature942','half-open interval loses last key'),
 ('h3_signature_collision','possible[(d+1)*1728+prefix]=1;','possible[(d+1)*1728+(prefix%864)]=1;','signature prefix truncated to 864 slots'),
 ('crossbody_accept_first','if(blocked){if(!allbodies)return -1;unknown=true;}','if(blocked){if(!allbodies)return -1;unknown=true;}else return 1;','complete one body mistaken for conjunction'),
 ('drop_h3_alias','emit(word,mul,aff,signature_plain[c].data(),1);','if(word[0]<3)emit(word,mul,aff,signature_plain[c].data(),1);','only canonical first-coordinate aliases emitted'),
 ('skip_last_body','for(int b:bodyorder936){','for(int b:bodyorder936){if(b==8)continue;','ninth body omitted'),
 ('strict_keyword_ties','lower=low+(depth>0&&col[r][depth-1]>j);','lower=low+(depth>0);','ties rejected at ascending column transitions'),
 ('drop_upper_completion','for(int x=lower;x<=upper&&!capped;x++)','for(int x=lower;x<upper&&!capped;x++)','last lazy-binding value omitted'),
 ('b3_alias_period','((a+word[a%6])%13)','((a+word[a%6])%12)','domino action uses wrong alias period'),
 ('missing_b2_dependency','if(selected932==0||selected932==5)mask|=','if(selected932==0)mask|=','reflection start keyword coordinate not required'),
 ('stale_fixed_count_cache','bool changed=countdomain942!=domain||!equal(fixed,fixed+6,countfixed942);','bool changed=countdomain942!=domain;','fixed-key changes fail to invalidate count cache')]
 manifest=[]
 for name,old,new,meaning in mutations:
  assert old in source,name
  text=source.replace(old,new);p=ROOT/f'scripts/engrt949_mutants/{name}.cpp';p.write_text(text)
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/f'mutant_{name}.dylib')],check=True)
  manifest.append(dict(name=name,fault=meaning,source=str(p.relative_to(ROOT)),source_sha256=sha(p),binary_sha256=sha(G/f'mutant_{name}.dylib'),replacement_occurrences=source.count(old)))
 write(R/'MUTANT_BUILDS.json',manifest)

def power():
 packets=read(G/'mutant_packets.json');rows=[]
 baseline=Engine(G/'engine30.dylib');baseline_rows=[]
 for p in packets:
  s=baseline.search(p['A'],p['rule'],p['ciphertext'],p['labels'],p['fixed'],p['domain'],0,p['hi'])
  assert s['stats'][0]==p['hi'] and signature(s['hits'])==signature(p['expected_hits']),('BASELINE_MISMATCH',p['id'])
  baseline_rows.append(dict(packet=p['id'],keys=p['hi'],accepted=len(s['hits'])))
 write(R/'MUTANT_BASELINE.json',dict(label='PASS',rows=baseline_rows))
 for meta in read(R/'MUTANT_BUILDS.json'):
  name=meta['name'];e=Engine(G/f'mutant_{name}.dylib');caught=[];completed=0
  for p in packets:
   try:
    # Same domain as pilot plus paired fixed-coordinate mutation tests to exercise cache invalidation.
    fixed=p['fixed'];domain=p['domain'];labels=p['labels'];keys=domainkeys(domain,labels,fixed)
    result=e.search(p['A'],p['rule'],p['ciphertext'],labels,fixed,domain,0,len(keys));assert result['stats'][0]==len(keys),'COUNT_MISMATCH'
    assert signature(result['hits'])==signature(p['expected_hits']),'SET_MISMATCH'
    if name=='stale_fixed_count_cache'and fixed==[-1]*6:
     second=[0,-1,-1,-1,-1,-1];subkeys=domainkeys(domain,labels,second);expected=[h for h in p['expected_hits']if h[0][0]==0]
     sub=e.search(p['A'],p['rule'],p['ciphertext'],labels,second,domain,0,len(subkeys));assert sub['stats'][0]==len(subkeys),'CACHE_COUNT_MISMATCH';assert signature(sub['hits'])==signature(expected),'CACHE_SET_MISMATCH'
    completed+=1
   except AssertionError as err:
    caught.append(dict(packet=p['id'],reason=str(err)));break
  row=dict(**meta,caught=bool(caught),first_detection=caught,packets_completed_before_detection=completed);rows.append(row);write(R/'MUTANTS.json',dict(label='RUNNING',rows=rows));print(name,'CAUGHT'if caught else'SLIPPED',flush=True)
 n=sum(x['caught']for x in rows);write(R/'MUTANTS.json',dict(label='POWER_PASS'if n>=10 else'HARNESS_TOO_WEAK',caught=n,total=len(rows),rows=rows,freeze_sha256=sha(R/'MUTANT_FREEZE.json')))
 assert n>=10,'HARNESS_TOO_WEAK'

if __name__=='__main__':stage('stage2_'+sys.argv[1],{'freeze':make_pilot,'build':mutants,'power':power}[sys.argv[1]])
