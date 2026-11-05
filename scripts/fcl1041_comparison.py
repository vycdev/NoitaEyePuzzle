import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
from collections import Counter

def build():
 s=(ROOT/'scripts/fcl1041_roots.cpp').read_text()
 s=s.replace('uint8_t pull[30][30][NN];','uint8_t pull[30][30][NN],a4pull[30][30][30][NN];')
 s=s.replace('auto P=pull[a][w[a%4]];','auto P=a4pull[w[0]][w[1]][a];')
 mark=' if(fault==3)for(int a=0;'
 at=s.index(mark)
 s=s[:at]+r'''
 for(int x=0;x<A;x++)for(int k=0;k<A;k++)for(int a=0;a<A;a++){
  int H[NN],inv[NN],P[NN];fill(H,H+N,-1);bool occupied[NN]{};
  for(int c=0;c<A;c++){H[readers[c]]=2*((c+k)%A);occupied[H[readers[c]]]=true;}
  int next=0;for(int p=0;p<N;p++)if(H[p]<0){while(occupied[next])next++;H[p]=next++;}
  for(int p=0;p<N;p++)inv[H[p]]=p;iota(P,P+N,0);int b=(a+k)%A;
  if(b)for(bool bank:{true,false}){vector<int>v;for(int p=0;p<N;p++)if((p%2==0&&p/2<A)==bank)v.push_back(p);int shift=bank?b+x:3*b+x;for(int j=0;j<(int)v.size();j++)P[v[j]]=v[(j+shift)%v.size()];}
  for(int p=0;p<N;p++)a4pull[x][k][a][p]=inv[P[(H[p]+1)%N]];
 }
''' + s[at:]
 p=ROOT/'scripts/fcl1041_a4.cpp';p.write_text(s);subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'a4')],check=True)
 # Four supplied-key physical truths, with the same independently993law.
 checks=[]
 for i in range(4):
  rng=random.Random(1041160000+i);w=[rng.randrange(30),rng.randrange(30),0,0];q=list(range(83));rng.shuffle(q);text=[[rng.randrange(30)for _ in range(n)]for n in LENGTHS];ct=phys['encrypt']('M61_A4',w,q,text,30);p=default(ct,text);p['dom']=[list(range(30)),list(range(30)),[0],[0]];p['q']=q
  rows,r=call(f'control_a4_truth{i}',p,'a4',2);ident=((w[0]*30+w[1])*30)*30;assert r['summary']['survivor_ids']==[ident];checks.append(r)
 write(R/'COMPARISON_BUILD1041.json',dict(source=pin(ROOT/'scripts/fcl1041_a4.cpp'),binary=pin(G/'a4'),controls=checks,status='PASS',law='993/1019M61_A4 chart-conjugated physical update; same1030body-major first-contradiction order as CL; no naming'))

def aggregate(rows):
 hist=Counter()
 for x in rows:
  for b,t,n in x:hist[(b,t)]+=n
 total=sum(hist.values());pos=Counter();body=Counter()
 for (b,t),n in hist.items():body[b+1]+=n;pos[t+1]+=n
 cumulative=0;median=None
 for t,n in sorted(pos.items()):
  cumulative+=n
  if median is None and 2*cumulative>=total:median=t
 modal=max(hist,key=hist.get)if hist else None
 return dict(keyword_deaths=total,body_histogram=dict(sorted(body.items())),position_histogram=dict(sorted(pos.items())),body_position_histogram=[[b+1,t+1,n]for(b,t),n in sorted(hist.items())],positions_are_one_based=True,median_position_within_body=median,modal_body_position=[modal[0]+1,modal[1]+1]if modal else None,first_body_fraction=body[1]/total if total else None)

def run():
 clock('stage2_death_comparison_start');rows=[json.loads(x)for x in (G/'CENSUS_ENTRIES_FULL1041.jsonl').read_text().splitlines()];a4=[];checks=[]
 for i,r in enumerate(x for x in rows if x['kind']=='Eye'):
  p=parse(G/f'inputs/census_Eye_{r["entry"]}.in');p['dom']=[list(range(30)),list(range(30)),[0],[0]];p['cap']=60
  _,rec=call(f'comparison_a4_{r["entry"]}',p,'a4',2);s=rec['summary'];assert s['status']=='ROOT_CENSUS'and s['words']==900 and s['hits']==s['language_evaluations']==0;a4.append(s['death_histogram']);checks.append(dict(entry=r['entry'],survivor_ids=s['survivor_ids'],output=rec['output']))
  if (i+1)%100==0:clock('stage2_A4_comparison_progress',entries=i+1)
 (G/'A4_comparison_entries.jsonl').write_text(''.join(json.dumps(x)+'\n'for x in checks))
 a27=[]
 for kind in ('null0','parent'):
  a27.extend(read(G/f'outputs/replay_A27_{kind}_{j}.jsonl')['death_histogram']for j in range(10))
 paired_null={r['entry']:r for r in rows if r['kind']=='null'}
 report=dict(status='COMPLETE',paired_identical_death_histograms=sum(r['death_histogram']==paired_null[r['entry']]['death_histogram']for r in rows if r['kind']=='Eye'),CL_A30_Eye=aggregate([r['death_histogram']for r in rows if r['kind']=='Eye']),CL_A30_null=aggregate([r['death_histogram']for r in rows if r['kind']=='null']),CL_A27_frozen20=aggregate(a27),A4_A30_Eye=aggregate(a4),A4_survivor_entries=sum(bool(x['survivor_ids'])for x in checks),A4_calls=len(checks),A4_outputs=pin(G/'A4_comparison_entries.jsonl'),caveat='Keyword-weighted deterministic search-order deaths; CL810000vsA4900per entry; A27comparison20frozen calls only, not a fresh whole-menu census. Menus and keyword dependencies prevent treating histogram counts as independent evidence.')
 write(R/'DEATH_COMPARISON1041.json',report);clock('stage2_death_comparison_complete')
if __name__=='__main__':{'build':build,'run':run}[sys.argv[1]]()
