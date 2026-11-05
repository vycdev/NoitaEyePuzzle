import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
from fcl1041_comparison import aggregate
from collections import Counter

def independent_packet(path):
 t=iter(Path(path).read_text().split());n,a,b,mode=int(next(t)),int(next(t)),int(next(t)),int(next(t));cap=float(next(t));seed,fault=int(next(t)),int(next(t));dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  ll,kk=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(ll)]);cr.append([int(next(t))for _ in range(kk)])
 assert not list(t);return dict(n=n,a=a,base=a,mode=mode,cap=cap,dom=dom,q=q,ct=ct,cr=cr,fault=fault)

def cl_adapter(n,a,w,q,ct=None,text=None):
 assert n==83 and sorted(q)==list(range(83))and len(w)==4 and all(type(v)is int and 0<=v<a for v in w)
 pt=decode(ct,w,q,a)if text is None else text
 if pt is None:raise ValueError('outsideCLreaderbank')
 return pt,encrypt(pt,w,q,a)

def recount():
 clock('closeout_recount_start');calls=[json.loads(l)for l in(G/'CALLS1041.jsonl').read_text().splitlines()];emissions=0;chars=0;visits=0;by=Counter();caps=0
 # Old992forward destinations provide a separate tiny-set physical oracle.
 old=load_pure(ROOT/'scripts/clrt992_common.py',{'physical_actions','encrypt','decode'},dict(itertools=itertools))
 checked=[]
 for r in calls:
  for k in ('input','output'):assert sha(r[k]['path'])==r[k]['sha256']
  p=independent_packet(r['input']['path'])if r['engine']=='independent'else parse(r['input']['path']);out=[json.loads(x)for x in Path(r['output']['path']).read_text().splitlines()];s=out[-1];by[r['engine']]+=1;visits+=s.get('words',s.get('keyword_visits',0));caps+=s.get('status')in('UNKNOWN','UNRESOLVED')
  for h in out:
   if 'w'not in h:continue
   w,q,text=h['w'],h['q'],h['text'];assert sorted(q)==list(range(p['n']))and all(v in p['dom'][j]for j,v in enumerate(w))
   if p['n']==83:ct=encrypt(text,w,q,p['a']);decoded=decode(p['ct'],w,q,p['a'])
   else:ct=old['encrypt'](text,w,q,p['n'],p['a']);decoded=old['decode'](p['ct'],w,q,p['n'],p['a'])
   assert ct==p['ct']and decoded==text and all(t[:len(k)]==k for t,k in zip(text,p['cr']));emissions+=1;chars+=sum(map(len,text))
  if r['name'].startswith('census_'):
   assert sum(z[2]for z in s['death_histogram'])+len(s['survivor_ids'])==810000 and s['words']==810000 and s['hits']==0
  checked.append(dict(name=r['name'],output_sha256=r['output']['sha256'],visits=s.get('words',s.get('keyword_visits',0)),emissions=sum('w'in x for x in out)))
 rows=[json.loads(x)for x in(R/'CENSUS_ENTRIES1041.jsonl').read_text().splitlines()];c=read(R/'CENSUS1041.json');counts={k:sum(bool(x['surviving_keyword_count'])for x in rows if x['kind']==k)for k in ('Eye','null')};assert counts['Eye']==c['eye_alive']and counts['null']==c['null_alive']
 from fractions import Fraction
 pairs={k:{x['entry']:bool(x['surviving_keyword_count'])for x in rows if x['kind']==k}for k in ('Eye','null')};ee=sum(v and not pairs['null'][j]for j,v in pairs['Eye'].items());nn=sum(v and not pairs['Eye'][j]for j,v in pairs['null'].items());tail=Fraction(sum(math.comb(ee+nn,k)for k in range(ee,ee+nn+1)),2**(ee+nn))if ee+nn else Fraction(1)
 assert ee==c['Eye_only']and nn==c['null_only']and float(tail)==c['paired_one_sided_p']and (tail<Fraction(1,100))==c['signal']
 # Recheck every null from actual parent/child values, not certificate flags.
 from fcl1041_nulls import lcp
 Eye_parent=read(G/'Eye_census_parent.json')['ciphertext'];off=[sum(LENGTHS[:i])for i in range(9)];null_checks=Counter()
 def pattern(z):
  names={};return [names.setdefault(x,len(names))for x in z]
 def null_cases():
  for r in rows:
   if r['kind']!='null':continue
   saved=read(G/f'null_{r["entry"]}.json');yield 'Eye',Eye_parent,saved['ciphertext'],saved['certificate'],1041900000+4*r['entry']
  if(R/'GATE_INPUT_SEAL1041.json').exists():
   gate_calls=read(R/'GATE_INPUT_SEAL1041.json')['calls'];by_name={x['name']:x for x in gate_calls};protocol=read(R/'GATE_PROTOCOL1041.json')
   for c in gate_calls:
    if c['kind']!='null':continue
    i=int(c['name'].removeprefix('gate_null'));parent=read(by_name['gate_positive'+str(i)]['packet']['path'])['ct'];child=read(c['packet']['path'])['ct'];cert=read(c['certificate']['path']);yield 'gate',parent,child,cert,protocol['null_seeds'][i]
 for kind,parent,child,cert,expected_seed in null_cases():
  flat=sum(parent,[]);cf=sum(child,[]);mask=[False]*1027;fixed=[False]*1027
  for b,n in enumerate(SHAPE):fixed[off[b]:off[b]+n+1]=[True]*(n+1)
  for h in cert['blocks']:
   i,j,s,t,u,v=h['i'],h['j'],h['s'],h['t'],h['u'],h['v'];assert pattern(child[i][s:t])==pattern(child[j][u:v])and h['n']-len(set(child[i][s:t]))==h['rich']and sum(x==y for x,y in zip(child[i][s:t],child[j][u:v]))==h['literal']
   for b,start in [(i,s),(j,u)]:
    mask[off[b]+start:off[b]+start+h['n']]=[True]*h['n']
    for z in (start-1,start+h['n']):
     if 0<=z<LENGTHS[b]:fixed[off[b]+z]=True
  assert list(map(len,child))==LENGTHS and set(cf)==set(range(83))and all(Counter(x)==Counter(y)for x,y in zip(parent,child))and all(x!=y for b in child for x,y in zip(b,b[1:]))
  assert all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2))and all(not f or x==y for f,x,y in zip(fixed,flat,cf))
  perm=cert['permutation'];assert sorted(perm)==list(range(83))and all(not m or y==perm[x]for m,x,y in zip(mask,flat,cf))and sum(x!=y for x,y in zip(flat,cf))>=30
  free=[i for i in range(1027)if not mask[i]and not fixed[i]];assert sum(flat[i]!=cf[i]for i in free)>=max(1,len(free)//10);assert cert['seed']==expected_seed;null_checks[kind]+=1
 nullseal=read(R/'NULL_CENSUS_SEAL1041.json');eyeseal=read(R/'EYE_CENSUS_SEAL1041.json');assert nullseal['utc']<eyeseal['utc']
 null_order=[j for j,x in enumerate(calls)if x['name'].startswith('census_null_')];eye_order=[j for j,x in enumerate(calls)if x['name'].startswith('census_Eye_')];assert max(null_order)<min(eye_order)and len(null_order)==len(eye_order)==c['selected_entries']
 for sealed in (nullseal,eyeseal):assert sha(sealed['file']['path'])==sealed['file']['sha256']
 # Frozen1023owner grader, with CL physical primitives explicitly substituted.
 grader=load_pure(ROOT/'scripts/rt1023_common.py',{'grade'},dict(physical=cl_adapter))['grade'];grade_checks=[]
 for which in ('PILOT','GATE'):
  file=R/f'{which}1041.json'
  if not file.exists():continue
  seal=read(R/f'{which}_INPUT_SEAL1041.json');calls_by={x['name']:x for x in seal['calls']}
  for row in read(file)['grades']:
   if row['kind']!='positive' or not row['grade']['emissions']:continue
   call=calls_by[row['name']];p=read(call['packet']['path']);ans=read(call['answer']['path']);out=[json.loads(x)for x in Path(row['call']['output']['path']).read_text().splitlines()];h=next(x for x in out if 'w'in x);g=grader(83,30,p['ct'],h['w'],h['q'],ans);assert g['correct']==row['grade']['correct']and g['owner_pass']==row['grade']['owner_pass'];grade_checks.append(dict(name=row['name'],grade=g))
 write(G/'recount_calls.json',checked)
 write(R/'RECOUNT1041.json',dict(status='PASS',native_calls=len(calls),calls_by_engine=dict(by),keyword_visits=visits,emitted_witnesses=emissions,independently_reencrypted_characters=chars,capped_calls=caps,census_eye_alive=counts['Eye'],census_null_alive=counts['null'],census_keywords=c['keywords'],exact_paired_tail=dict(Eye_only=ee,null_only=nn,numerator=tail.numerator,denominator=tail.denominator,p=float(tail)),nulls_before_Eye=True,independently_recertified_Eye_nulls=null_checks['Eye'],independently_recertified_gate_nulls=null_checks['gate'],call_recount=pin(G/'recount_calls.json'),independent1023CLadapter_grades=grade_checks,grader=pin(ROOT/'scripts/rt1023_common.py'),physical_adapter=pin(ROOT/'scripts/fcl1041_recount.py'),no_new_solver_calls=True));clock('closeout_recount_complete',calls=len(calls),emissions=emissions,characters=chars)

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and p!=G/'manifest_files.json':files.append(pin(p))
 write(G/'manifest_files.json',files)
 write(R/'GENERATED_MANIFEST1041.json',dict(files=len(files),bytes=sum(x['bytes']for x in files),inventory=pin(G/'manifest_files.json'),regeneration='SeeREPRODUCE1041.md; frozenRESERVATIONS1041bookIDs override any later source-audit selection. Freshness inventories are ref-dependent. Timed solver streams are preserved by hashes; exact trajectories are not promised on another machine.',input_seed_replay='python -B scripts/fcl1041_regenerate.py; only already-generated/graded plants, no solver calls',dependencies='Python3.12standardlibrary,scipy; clang++C++17; frozen1013A27/A30order5assets; publicGutenbergFinnishbooks; historicalA27inputpackets; all writes newtasklocalgenerated directory',seeds='Protocols1041andRESERVATIONS1041; never redraw',historical_outputs_preserved=True,manifest_scope='Only1041generated subtree; inventory excludes itself to avoid a circular hash; no other-task traversal'))

if __name__=='__main__':{'recount':recount,'manifest':manifest}[sys.argv[1]]()
