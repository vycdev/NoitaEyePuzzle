// Exact prefix legality with a49-cell starting probe; caps never prove UNSAT.
#define CD1186_LIBRARY
#include "pm1196_solver.cpp"
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Memory en;double seconds;int fd;in>>seconds>>fd>>en.r;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)for(int&a:en.heldtau)in>>a;if(!in)return 3;
 auto start=chrono::steady_clock::now(),global=start+chrono::milliseconds(long(seconds*1000));en.init();int n=0;for(auto&r:data)n+=r.size();int lo=0,hi=n+1,ceiling=n+1,target=min(49,n);Answer last,full;array<int,27>wt{};struct Probe{int horizon,status;double seconds;long branches,globals;};vector<Probe>trace;
 double quota=min(60.0,seconds/2);int probes=0;
 while(chrono::steady_clock::now()<global&&probes++<128){
  auto tick=chrono::steady_clock::now();en.deadline=min(global,tick+chrono::milliseconds(long(1000*quota)));int best=0;Answer unused;array<int,27>ut{};auto a=en.run(cut(data,target),cut(crib,target),false,best,unused,ut);trace.push_back({target,a.status,chrono::duration<double>(chrono::steady_clock::now()-tick).count(),en.branches,en.globals});
  if(a.status==1){lo=max(lo,target);last=a;wt=en.outtau;if(target==n){full=a;break;}if(ceiling<=lo)ceiling=n+1;}
  else if(a.status==0)hi=min(hi,target);
  else ceiling=min(ceiling,target);
  if(hi-lo==1)break;
  int top=min(hi,ceiling);
  if(top<=lo+1){target=lo+1;quota=max(.001,chrono::duration<double>(global-chrono::steady_clock::now()).count());}
  else if(top<=n){target=(lo+top)/2;quota=min(15.0,max(.01,chrono::duration<double>(global-chrono::steady_clock::now()).count()/3));}
  else {target=min(n,max(lo+1,lo*2));quota=min(30.0,max(.01,chrono::duration<double>(global-chrono::steady_clock::now()).count()/3));}
 }
 ofstream out(argv[2]);out.precision(15);string status=full.status==1?"SAT":hi<=n?"UNSAT":"CAPPED";
 out<<"{\"status\":\""<<status<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"complete\":"<<(full.status==1||hi<=n?"true":"false")<<",\"boundary_complete\":"<<(full.status==1||hi-lo==1?"true":"false")<<",\"solved_horizon\":"<<lo<<",\"first_death_cell\":";if(hi-lo==1)out<<hi;else out<<"null";out<<",\"first_death_bracket\":["<<lo+1<<',';if(hi<=n)out<<hi;else out<<"null";out<<"],\"trace\":[";
 bool comma=false;for(auto&p:trace){if(comma)out<<',';comma=true;out<<"{\"horizon\":"<<p.horizon<<",\"status\":"<<p.status<<",\"seconds\":"<<p.seconds<<",\"branches\":"<<p.branches<<",\"global_settings\":"<<p.globals<<'}';}out<<']';
 if(full.status==1){out<<',';mw(out,full,wt);}else if(last.status==1){out<<",\"prefix_witness\":{";mw(out,last,wt);out<<'}';}out<<"}\n";
}
