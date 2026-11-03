"""Post-pilot planted-answer trace of the frozen ordering, no recovery credit."""
from lmto978_baseline import *
import math

TRACE=r'''
 vector<array<int,3>> clockTrace;
 vector<int> truthR,truthD,truthM,truth;vector<vector<int>> truthP;
 struct TraceRow{int kind,id,value,rank,size,discrepancy;};vector<TraceRow> trace;
 vector<array<int,5>> firstRanks;int traceCost=0;
 void loadtruth(string path){
  ifstream f(path);truthR.resize(27);truthD.resize(83);truthM.resize(83);truthP=pt;
  for(int&v:truthR)f>>v;for(int&v:truthD)f>>v;for(int&v:truthM)f>>v;
  for(auto &r:truthP)for(int&v:r)f>>v;if(!f)throw runtime_error("short diagnostic truth");
 }
 void initialize_truth(){
  truth.assign(totalVars,-1);auto settruth=[&](int id,int v){if(truth[id]>=0&&truth[id]!=v)throw runtime_error("inconsistent diagnostic truth");truth[id]=v;};
  for(int j=0;j<27;j++)settruth(B[j],truthR[j]);
  vector<int> positions(83);for(int p=0;p<83;p++)positions[truthD[p]]=p;
  int maxt=0;for(auto a:clockTrace)maxt=max(maxt,a[2]);
  vector<vector<int>> at(maxt+1);at[0]=positions;
  for(int t=1;t<=maxt;t++){for(int&v:positions){v=(v+82)%83;if(t>=4)v=truthM[v];}at[t]=positions;}
  for(auto a:clockTrace)settruth(a[0],at[a[2]][a[1]]);
  for(int c=0;c<83;c++)settruth(I[c],at[0][c]);
  for(int p=0;p<83;p++)settruth(mid(0,p),truthM[p]);
  auto bank=truthR;sort(bank.begin(),bank.end());int y=0;
  for(int p=0;y<13;p++)if(!binary_search(bank.begin(),bank.end(),p))settruth(YO+y++,p);
  for(auto &g:groups){bool found=false;int m=g.side?13:14;
   for(int c=0;c<(int)g.table.size()&&!found;c++){bool ok=true;
    for(int i=0;i<m;i++)if(truthM[truth[rankid(g.side,i)]]!=truth[rankid(g.side,g.table[c][0][i])])ok=false;
    if(ok){settruth(g.var,c);found=true;}
   }if(!found)throw runtime_error("diagnostic action outside family");
  }
  for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++){
   settruth(pid[b][t],truthP[b][t]);int s=min(3,t);
   for(int u=max(0,t-3);u<=t;u++)s+=truthP[b][u];settruth(sid[b][t],s%27);
  }
 }
 void capture_first_ranks(){
  if(!firstRanks.empty())return;
  int base[]={24,24,24,5,9,5,20,20,20};
  for(int b=0;b<(int)pt.size();b++){
   int t=base[b];while(t<(int)pt[b].size()&&pt[b][t]>=0)t++;
   if(t==(int)pt[b].size())continue;int id=pid[b][t];
   vector<int> order;Mask d=dom[id];while(d){int v=first(d);d&=d-1;order.push_back(v);}
   order=languageorder(id,order);int rank=find(order.begin(),order.end(),truth[id])-order.begin()+1;
   if(rank>(int)order.size())throw runtime_error("truth absent at diagnostic root");
   firstRanks.push_back({b,t,truth[id],rank,(int)order.size()});
  }
 }
 void record_trace(int choice,const vector<int>&order){
  int value=truth[choice];if(value<0)throw runtime_error("unmapped diagnostic variable");
  int rank=find(order.begin(),order.end(),value)-order.begin();
  if(rank==(int)order.size())throw runtime_error("truth absent from diagnostic order");
  int kind=isletter(choice)?1:isreader(choice)?2:0;if(kind)traceCost+=rank;
  trace.push_back({kind,choice,value,rank+1,(int)order.size(),traceCost});
 }
'''

def build_trace():
 s=(ROOT/'scripts/lmto978_solver.cpp').read_text()
 s=s.replace('struct Solver{','struct Solver{\n'+TRACE)
 needle='   for(int j=0;j<27;j++)B[j]=idx[j];'
 assert needle in s
 s=s.replace(needle,'   for(int c=0;c<83;c++)for(int t=0;t<(int)path[c].size();t++)clockTrace.push_back({idx[path[c][t]],c,t});\n'+needle)
 s=s.replace('vector<int> origins(27);iota(origins.begin(),origins.end(),0);mt19937 rng(seed);shuffle(origins.begin(),origins.end(),rng);','vector<int> sortedTruth=truthR;sort(sortedTruth.begin(),sortedTruth.end());origin=find(sortedTruth.begin(),sortedTruth.end(),truthR[0])-sortedTruth.begin();initialize_truth();vector<int> origins={origin};discrepancyBound=100000000;')
 s=s.replace('double slice=.5;', 'double slice=1000000;')
 s=s.replace('   int choice=-1,best=1000000;','   capture_first_ranks();\n   int choice=-1,best=1000000;')
 s=s.replace('order=languageorder(choice,order);int rank=0;','order=languageorder(choice,order);record_trace(choice,order);order={truth[choice]};int rank=0;')
 s=s.replace('if(argc!=3&&argc!=4)return 2;','if(argc!=5)return 2;')
 s=s.replace('if(argc==4)s.loadmodel(argv[3]);','s.loadmodel(argv[3]);s.loadtruth(argv[4]);')
 needle='   if(solved){f<<'
 assert needle in s
 extra='''   f<<",\\"oracle_trace\\":[";for(int i=0;i<(int)trace.size();i++){auto z=trace[i];f<<(i?",[":"[")<<z.kind<<","<<z.id<<","<<z.value<<","<<z.rank<<","<<z.size<<","<<z.discrepancy<<"]";}f<<"],\\"first_unknown_ranks\\":[";
   for(int i=0;i<(int)firstRanks.size();i++){auto z=firstRanks[i];f<<(i?",[":"[")<<z[0]<<","<<z[1]<<","<<z[2]<<","<<z[3]<<","<<z[4]<<"]";}f<<"],\\"truth_discrepancy_cost\\":"<<traceCost;
'''
 s=s.replace(needle,extra+needle)
 path=G/'tmp/truth_trace.cpp';path.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(G/'truth_trace')],check=True)
 return path

def main():
 boundary('stage3_truth_diagnosis_start');tic=time.monotonic();pilot_seconds=read(D/'PILOT_RESULTS.json')['machine_seconds']
 available=4200-pilot_seconds
 if available<3:
  write(D/'TRUTH_TIME_LIMIT.json',dict(reason='70-minute Stage3 budget leaves less than3 seconds for compilation and diagnosis',pilot_seconds=pilot_seconds,remaining_seconds=available));return
 src=build_trace();rows=[];limited=None
 records=read(G/'pilot_records.json')
 for j,r in enumerate(records):
  remaining=4200-pilot_seconds-(time.monotonic()-tic)
  if remaining<.5:
   limited=dict(reason='70-minute Stage3 budget',remaining_traces=len(records)-j);break
  cap=min(15,(remaining-.2)/(len(records)-j))
  a=read(r['answer_path']);key=a['key'];pt=a['source']['pt'];p=crib(r['packet'],pt,1)
  inp=G/'inputs'/f"TRACE_{r['name']}.txt";packet=inp.with_suffix('.json');write(packet,p);native(inp,p,cap,978390000+j)
  truthpath=G/'answers'/f"TRACE_{r['name']}.txt";m=list(range(83))
  for x,y in key['swaps'][0]:m[x],m[y]=m[y],m[x]
  truthpath.write_text('\n'.join(' '.join(map(str,row)) for row in [key['read'],key['D'],m]+pt)+'\n')
  out=G/'outputs'/f"TRACE_{r['name']}.json";assert not out.exists()
  with out.with_suffix('.log').open('w') as f:subprocess.run([str(G/'truth_trace'),str(inp),str(out),str(G/'ordering.bin'),str(truthpath)],check=True,stdout=f,stderr=f,timeout=cap+1)
  x=read(out)
  write(out.with_suffix('.SEAL.json'),dict(input=pin(inp),packet=pin(packet),output=pin(out),binary=pin(G/'truth_trace'),model=pin(G/'ordering.bin'),diagnostic_truth=pin(truthpath),no_recovery_credit=True))
  # This is a truth-following replay, never an unknown puzzle recovery result.
  assert x['status'] in ('SOLVED','UNKNOWN_CAP')
  if x['status']=='SOLVED':assert x['plaintext']==pt
  cost=x['truth_discrepancy_cost'];level=0;bound=0
  while bound<cost:level+=1;bound=1 if bound==0 else 2*bound
  # Uninterrupted slice allocation if preceding rounds cap. Refutations can
  # donate time, so this is a scheduler envelope, not a search-time lower bound.
  prev=sum(.5*4**k for k in range(level))
  tr=x['oracle_trace']
  rows.append(dict(name=r['name'],cohort=r['cohort'],output=pin(out),seconds=x['seconds'],complete=x['status']=='SOLVED',cap_seconds=cap,first_unknown=x['first_unknown_ranks'],truth_language_choices=sum(z[0]!=0 for z in tr),truth_letter_choices=sum(z[0]==1 for z in tr),truth_unbound_context_reader_choices=sum(z[0]==2 for z in tr),truth_letter_rank_cost=sum(z[3]-1 for z in tr if z[0]==1),truth_unbound_reader_rank_cost=sum(z[3]-1 for z in tr if z[0]==2),truth_nonfirst_choices=sum(z[0]!=0 and z[3]>1 for z in tr),truth_physical_choices=sum(z[0]==0 for z in tr),truth_physical_nonfirst_choices=sum(z[0]==0 and z[3]>1 for z in tr),truth_physical_rank_cost=sum(z[3]-1 for z in tr if z[0]==0),observed_path_domain_log2=sum(math.log2(z[4]) for z in tr),truth_discrepancy_cost=cost,cost_is_lower_bound=x['status']!='SOLVED',first_sufficient_bound=bound,round_index=level,one_origin_prior_slice_seconds=prev,all27_prior_slice_seconds=27*prev))
 write(D/'TRUTH_ORDERING.json',dict(status='PASS' if limited is None and all(r['complete'] for r in rows) else 'TIME_LIMIT_PARTIAL',incomplete=limited,rows=rows,method='Post-pilot oracle follows the planted physical key and text through the unchanged propagation and frozen variable/value ordering. First-unknown ranks use the true-origin root domains after exact propagation. Rank costs are summed only for language-ordered choices; key branches are recorded separately. Capped trace costs are lower bounds. This supplied-answer diagnostic earns no recovery credit.',trace_source=pin(src),frozen_solver=pin(ROOT/'scripts/lmto978_solver.cpp'),price_limit='Slice envelopes assume earlier rounds remain capped. Propagation may refute alternatives, and equivalent keys may have cheaper paths; no extrapolated recovery guarantee.'))
 charge('posthoc_truth_trace_build_replay',time.monotonic()-tic);write(D/'TRUTH_STAGE.json',boundary('stage3_truth_diagnosis_complete'))
 print('TRUTH_TRACE_PASS',[(r['name'],r['truth_discrepancy_cost']) for r in rows],flush=True)
if __name__=='__main__':main()
