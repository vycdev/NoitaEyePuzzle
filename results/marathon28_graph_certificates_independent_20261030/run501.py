import collections, hashlib, itertools, json, pathlib, statistics, sys, time
import cert501 as C
ROOT=pathlib.Path(__file__).resolve().parent; SRC=ROOT.parent/'marathon28_two_cohort_independent_recount_20261030'; GEN=ROOT/'generated'
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def oracle(S,H):
 e=C.edges_from(S,H); found=set()
 # Exhaust all labelled edge permutations, independently canonicalize each closed walk.
 for n in range(2,min(8,len(S))+1):
  for path in itertools.permutations(e,n):
   if any(path[k][1]!=path[(k+1)%n][0] for k in range(n)):continue
   if len({x[0] for x in path})!=n or any(path[(k+1)%n][6]==(path[k][6]^1) for k in range(n)):continue
   at=min(range(n),key=lambda k:path[k][0]); codes=[x[6] for x in path[at:]+path[:at]]
   reverse=[x^1 for x in reversed(codes)]
   canonical=min(tuple(codes),tuple(reverse))
   ep=[e[c] for c in canonical]; shift=0; low=-100000; high=100000
   for edge in ep:
    low=max(low,edge[2]-shift);high=min(high,edge[3]-shift);shift+=edge[4]
   if shift==0 and low<high:found.add(canonical)
 return found

def passage(i,j,a,b,n,S):
 pairs=sorted(set(zip(S[i][a:a+n],S[j][b:b+n])))
 return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,length=n,offset=b-a,arrows=pairs)
def aggregate(rows,amended):
 by=collections.defaultdict(list)
 for r in rows:by[r['id']].append(r)
 out={}
 for arm,rs in by.items():
  med=lambda k: None if any(r[k] is None for r in rs) else statistics.median(r[k] for r in rs)
  out[arm]=dict(S2=med('S2'),E8=med('E8'),doubles=sum(r['doubles'] for r in rs),joint_count=sum(r['joint'] for r in rs),floor_hits={k:sum(r['hits'][k] for r in rs) for k in C.FLOORS},n=len(rs))
 base=out['K0']['joint_count']
 def cond(x):
  rate=x['joint_count']>=base; a=45<=x['S2']<=95; b=x['E8'] is not None and x['E8']<=.30
  return rate and (a or b),rate and a and b
 for a in ('K0','SUM83','AFF83','HASH8','TAB83','LCG82'):
  o=out[a];n=out[a+'_NULL'];p,f=cond(o);np,nf=cond(n)
  o['verdict']='DOUBLES_KILL' if o['doubles'] else 'NULL_REACHES' if (np if amended else nf) and o['joint_count'] else 'NONE' if not p else 'CANDIDATE' if f else 'PARTIAL'
 return out
def render(a):
 return '\n'.join(f"{k}: S2={v['S2']}, E8={v['E8']}, joint={v['joint_count']}/{v['n']}, floors={','.join(str(v['floor_hits'][x]) for x in C.FLOORS)}, verdict={v.get('verdict','control')}" for k,v in sorted(a.items()))+'\n'
def fixtures():
 S=[list(range(5)) for _ in range(3)]
 H=[passage(0,1,0,0,5,S),passage(0,1,0,0,5,S),passage(1,2,0,0,5,S),passage(0,2,0,0,5,S)]
 g=C.compute(S,H,stop=100000); assert set(map(tuple,g['witnesses']))==oracle(S,H); C.verify(S,H,g)
 # Nonzero offsets, disjoint windows, inverse duplicates, and forced resource exhaustion.
 H2=[passage(0,1,0,1,2,S),passage(1,2,0,1,2,S),passage(0,2,0,0,2,S)]
 g2=C.compute(S,H2,stop=100000);assert set(map(tuple,g2['witnesses']))==oracle(S,H2)
 assert C.compute(S,H,cap=0)['closure_status']=='UNKNOWN'
 many=[passage(0,1,0,0,5,S) for _ in range(18)]
 yes=C.compute(S,many);no=C.compute(S,many[:17]); assert yes['closure_status']=='AT_LEAST' and no['passages']==17
 assert C.hits(yes)['passages'] and not C.hits(no)['passages']
 a={**yes,'triangle_agreements':25,'triangle_failures':1};assert not C.hits(a)['triangle_agreements']
 a={**yes,'closure_status':'UNKNOWN'};assert not C.hits(a)['closures']
 assert C.ae(dict(i=6,j=7,start=67,other_start=70,length=34))
 # Two windows implement noncommuting permutations and a partial map.
 T=[[0,1,2,0,1,2],[1,2,0,0,2,1],[0,1,2,0,1,2]]
 HH=[passage(0,1,0,0,3,T),passage(0,1,3,3,3,T),passage(0,2,0,0,2,T)]
 gg=C.compute(T,HH,stop=100000);assert gg['noncommuting']>0
 assert set(map(tuple,gg['witnesses']))==oracle(T,HH)
 # Undefined compositions don't count and witness tampering is rejected even after rehashing.
 bad=json.loads(json.dumps(yes));bad['witnesses'][0]=[0,1]
 try:C.verify(S,many,bad);raise RuntimeError('false witness accepted')
 except AssertionError:pass
 directory=GEN/'controls';directory.mkdir(exist_ok=True)
 C.write(directory/'contrast.jsonl',[{'trial':i,'good':yes,'loss':no} for i in range(32)])
 reread=C.read(directory/'contrast.jsonl');assert sum(C.hits(x['good'])['passages'] and not C.hits(x['loss'])['passages'] for x in reread)==32
 # Full serialized historical consumer and numerical-report mutation control.
 rows=[]
 for arm in ('K0','SUM83','AFF83','HASH8','TAB83','LCG82'):
  for ctrl in (False,True):
   for i in range(32):
    gg=yes if arm!='HASH8' else no;hh=C.hits(gg)
    rows.append(dict(id=arm+('_NULL' if ctrl else ''),trial=i,S2=60,E8=.2,doubles=0,hits=hh,joint=all(hh.values())))
 C.write(directory/'rows.jsonl',rows);rows=C.read(directory/'rows.jsonl'); report=render(aggregate(rows,True));(directory/'report.txt').write_text(report)
 # Inject other passing floor values to isolate each measured passage loss.
 paired=[]
 for i in range(32):
  for name,cert in [('good',yes),('loss',no)]:
   controlled={**cert,'extras':13,'max_offsets':4,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0}
   hh=C.hits(controlled);paired.append(dict(trial=i,arm=name,hits=hh,joint=all(hh.values())))
 C.write(directory/'paired_route.jsonl',paired);pp=C.read(directory/'paired_route.jsonl')
 assert sum(pp[2*i]['joint'] and not pp[2*i+1]['joint'] for i in range(32))==32
 rebuild=directory/'empty_rebuild';rebuild.mkdir(exist_ok=False)
 C.write(rebuild/'paired_route.jsonl',paired);assert C.digest(rebuild/'paired_route.jsonl')==C.digest(directory/'paired_route.jsonl')
 (rebuild/'report.txt').write_text(render(aggregate(rows,True)));assert (rebuild/'report.txt').read_text()==report
 altered=report.replace('S2=60','S2=61',1);(directory/'false_report.txt').write_text(altered);assert C.digest(directory/'false_report.txt') and altered!=render(aggregate(rows,True))
 dump(ROOT/'PREPARATION.json',dict(pass_=True,oracle_cycles=len(g['witnesses']),contrast_detected=32,forced_unknown=True,rehash_false_witness_rejected=True,rehash_false_report_rejected=True,limitations='Triangle conflict injected into serialized graph consumer; coordinate-valid aligned maps force identity on every triangle.'))

def measure(q):
 g=C.compute(q['S'],q['H']);C.verify(q['S'],q['H'],g)
 return dict(trial=q['trial'],id=q['id'],language=q['language'],control=q['control'],graph=g,hits=C.hits(g),joint=all(C.hits(g).values()))
def producer_compare(own,filename,subset=False):
 import re
 expected={(r['trial'],r['id']):r for r in own};seen=set();differences=[]; contradictions=[]
 with open(filename) as f:
  for line in f:
   m=re.search(r'"trial"\s*:\s*(\d+)',line)
   if subset and int(m.group(1)) not in {k[0] for k in expected}:continue
   p=json.loads(line);key=(p['trial'],p['id']);assert key in expected and key not in seen;seen.add(key);g=expected[key]['graph']
   for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'):
    if g[k]!=p[k]:differences.append([*key,k,g[k],p[k]]);contradictions.append(differences[-1])
   ps=p['closure_status'];ns=g['closure_status'];pc=p['closures'];nc=g['closures']
   conflict=(ps=='EXACT' and ns=='EXACT' and pc!=nc) or (ps=='EXACT' and nc>pc) or (ns=='EXACT' and pc>nc)
   if (ps,pc)!=(ns,nc):differences.append([*key,'closures',ns,nc,ps,pc])
   if conflict:contradictions.append(differences[-1])
 assert seen==set(expected)
 return dict(differences=differences,contradictions=contradictions)
def combine(owned,scalar):
 sm={(r['trial'],r['id']):r for r in scalar};out=[]
 for q in owned:
  r=sm[q['trial'],q['id']].copy();r.update(hits=q['hits'],joint=q['joint']);out.append(r)
 assert len(out)==len(sm)
 return out

def main():
 mode=sys.argv[1];GEN.mkdir(exist_ok=True)
 if mode=='prepare': fixtures();return
 if mode in ('pilot','census','rebuild'):
  for name in ('main','main_v2'):
   qs=C.read(SRC/'generated'/f'{name}_projection.jsonl')
   if mode=='pilot':
    trials={next(q['trial'] for q in qs if q['language']==lang) for lang in ('en','fi')};qs=[q for q in qs if q['trial'] in trials];assert len(qs)==24
   t=time.monotonic();own=[measure(q) for q in qs];p=GEN/f'{mode}_{name}.jsonl';C.write(p,own)
   dump(GEN/f'{mode}_{name}_seal.json',dict(sha256=C.digest(p),rows=len(own),seconds=time.monotonic()-t))
  return
 if mode in ('pilot_compare','compare'):
  for name in ('main','main_v2'):
   phase='pilot' if mode=='pilot_compare' else 'census';own=C.read(GEN/f'{phase}_{name}.jsonl')
   cmp=producer_compare(own,SRC/'generated'/f'{name}_census_shared_graph.jsonl',mode=='pilot_compare');dump(GEN/f'{mode}_{name}.json',cmp)
   assert not cmp['contradictions']
   if mode=='compare':
    rows=combine(own,C.read(SRC/'generated'/f'{name}_census_rows.jsonl'))
    for amended in (False,True):
     out=aggregate(rows,amended);tag='amended' if amended else 'original';dump(GEN/f'{name}_{tag}.json',out);(GEN/f'{name}_{tag}.txt').write_text(render(out))
  return
 if mode=='verify_rebuild':
  for name in ('main','main_v2'):
   assert C.digest(GEN/f'census_{name}.jsonl')==C.digest(GEN/f'rebuild_{name}.jsonl')
   rows=combine(C.read(GEN/f'rebuild_{name}.jsonl'),C.read(SRC/'generated'/f'{name}_census_rows.jsonl'))
   for amended in (False,True):
    tag='amended' if amended else 'original';assert aggregate(rows,amended)==json.loads((GEN/f'{name}_{tag}.json').read_text());assert render(aggregate(rows,amended))==(GEN/f'{name}_{tag}.txt').read_text()
  return
 raise ValueError(mode)
if __name__=='__main__':main()
