// Exact text-dependent puzzle clock. One worker, no language scoring.
#define main inherited_main
#include "pw1176_solver.cpp"
#undef main
struct LP:Engine {
 vector<int> stepset;array<int,27> steps;array<int,83> q,owner;vector<vector<int>> text;long visited=0;int A=27,N=83;bool mutant=false;long solutions=0;vector<string> allsolutions;bool enumerate=false;
 array<array<array<array<int,27>,24>,2>,9> maps;
 bool hall(){Dom d;for(int g=0;g<83;g++)d[g]=g<N?(q[g]<0?(Bits(1)<<N)-1:Bits(1)<<q[g]):Bits(1)<<g;array<int,83> qq;return mutant||match(d,qq);}
 void setup(){
  for(int b=0;b<9;b++)for(int post=0;post<2;post++)for(int j=0;j<key.P;j++)for(int a=0;a<A;a++){
   int z=ranks[j+key.P*key.k][key.u*powers[key.e][a]%83];maps[b][post][j][a]=post?charts[b][z]:z;
  }
 }
 bool dfs(int b,int t,int phase){
  if((++visited&4095)==0)check();
  if(b==(int)ct.size()){
   if(!hall())return false;
   solutions++;
   if(enumerate){ostringstream ss;for(int g=0;g<N;g++)ss<<q[g]<<',';ss<<'|';for(int a=0;a<A;a++)ss<<steps[a]<<',';ss<<'|';for(auto& r:text)for(int a:r)ss<<a;allsolutions.push_back(ss.str());return false;}
   return true;
  }
  if(t==(int)ct[b].size()){if(!hall())return false;return dfs(b+1,0,0);}
  if(t==49)phase=mod(49-align[b]+key.o[b],key.P);
  int g=ct[b][t];const auto& T=maps[b][t>=49][phase];int cr=b<(int)crib.size()&&t<(int)crib[b].size()?crib[b][t]:-1;
  for(int a=0;a<A;a++){
   if(cr>=0&&cr!=a)continue;int x=T[a];if(q[g]>=0&&q[g]!=x)continue;if(!mutant&&owner[x]>=0&&owner[x]!=g)continue;
   bool fresh=q[g]<0;if(fresh){q[g]=x;if(!mutant)owner[x]=g;}text[b][t]=a;
   // First use of the previous plaintext letter fixes its reusable phase step.
   // No irrelevant final-cell step needs branching; complete it canonically.
   bool unused=steps[a]<0;bool next=t+1<(int)ct[b].size()&&t+1!=49;
   if(next){
    const auto choices=unused?stepset:vector<int>{steps[a]};
    for(int s:choices){steps[a]=s;if(dfs(b,t+1,(phase+s)%key.P))return true;}
   }else if(dfs(b,t+1,phase))return true;
   if(unused)steps[a]=-1;
   if(fresh){q[g]=-1;if(!mutant)owner[x]=-1;}
  }
  return false;
 }
 Answer run(vector<vector<int>> data,vector<vector<int>> cr){
  ct=data;crib=cr;text=ct;q.fill(-1);owner.fill(-1);steps.fill(-1);visited=0;Answer out;
  if(!sigma.empty())for(int x=0;x<83;x++){q[sigma[x]]=x;owner[x]=sigma[x];}
  key=held;setup();if(supplied)for(int a=0;a<27;a++)steps[a]=heldsteps[a];
  try{if(dfs(0,0,0)){
   out.status=1;out.key=key;out.pt=text;out.q=q;Dom d;for(int g=0;g<83;g++)d[g]=q[g]<0?ALL83:Bits(1)<<q[g];if(!match(d,out.q))throw logic_error("Leaf Hall failed");for(int& s:steps)if(s<0)s=stepset[0];outsteps=steps;
  }}catch(runtime_error&){out.status=2;}out.nodes=visited;return out;
 }
 array<int,27> heldsteps{},outsteps{};
};
void lpw(ostream& o,const Answer& a,const array<int,27>& s){
 o<<"\"key\":{\"period\":"<<a.key.P<<",\"rank\":"<<a.key.k<<",\"multiplier\":"<<a.key.u<<",\"power\":"<<a.key.e<<",\"offsets\":";arrayjson(o,a.key.o);o<<",\"steps\":";arrayjson(o,s);o<<"},\"sigma\":";array<int,83> sig;for(int g=0;g<83;g++)sig[a.q[g]]=g;arrayjson(o,sig);o<<",\"plaintext\":[";bool f=true;for(auto& r:a.pt){if(!f)o<<',';f=false;arrayjson(o,r);}o<<']';
}
#ifndef LP1180_LIBRARY
int main(int argc,char** argv){
 if(argc!=3)return 2;ifstream in(argv[1]);LP en;double seconds;int fd;in>>seconds>>fd>>en.held.P>>en.held.k>>en.held.u>>en.held.e;for(int& v:en.held.o)in>>v;en.stepset=readvec(in);auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied)for(int& v:en.heldsteps)in>>v;if(!in)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));en.init();Answer a=en.run(data,crib),last;auto ss=en.outsteps,laststeps=ss;int n=0;for(auto& r:data)n+=r.size();int lo=0,hi=n;vector<tuple<int,int>> trace;long pnodes=0;
 if(a.status==0&&fd)while(hi-lo>1){int h=(hi+lo)/2;auto r=en.run(cut(data,h),cut(crib,h));pnodes+=r.nodes;trace.emplace_back(h,r.status);if(r.status==1){lo=h;last=r;laststeps=en.outsteps;}else if(r.status==0)hi=h;else break;}
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED")<<"\",\"complete\":"<<(a.status==2?"false":"true")<<",\"seconds\":"<<elapsed<<",\"nodes\":"<<a.nodes<<",\"prefix_nodes\":"<<pnodes<<",\"solved_horizon\":"<<(a.status==1?n:lo);
 if(a.status==1){out<<",\"exact_reencryption\":true,";lpw(out,a,ss);}
 if(a.status==0&&fd){out<<",\"first_death_cell\":";if(hi-lo==1)out<<hi;else out<<"null";out<<",\"first_death_bracket\":["<<lo+1<<','<<hi<<"],\"first_death_trace\":[";bool first=true;for(auto [h,s]:trace){if(!first)out<<',';first=false;out<<"{\"horizon\":"<<h<<",\"status\":\""<<(s==1?"SAT":s==0?"UNSAT":"CAPPED")<<"\"}";}out<<']';if(last.status==1){out<<",\"prefix_witness\":{";lpw(out,last,laststeps);out<<'}';}}
 out<<"}\n";return 0;
}

#endif
