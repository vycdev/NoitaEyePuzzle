// Filter-only host ablations. No plaintext variables or DFA search.
#include "m107_1211_corelib.h"
void load(istream&in,Clock&en,vector<vector<int>>&data){
 double sec;int fd;in>>sec>>fd;readclock(in,en);en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);data=readrows(in);en.crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)en.heldtau=readvec(in);en.deadline=chrono::steady_clock::now()+chrono::milliseconds((long)(sec*1000));
}
long resumeSkip=0;
void solve(istream&in,ostream&out,int mode){
 Clock en;vector<vector<int>>data;load(in,en,data);en.coreMode=mode;for(auto&v:en.skipCells)v=readvec(in);if(!in)throw logic_error("input");
 en.init();en.initFrozen();en.ct=data;Dom initial;initial.fill(ALL83);if(!en.sigma.empty())for(int x=0;x<83;x++)initial[en.sigma[x]]=Bits(1)<<x;
 auto start=chrono::steady_clock::now();long trials=0;bool pass=false,capped=false;Key found;
 try{for(int P:(en.supplied?vector<int>{en.held.P}:en.periods))for(int k:(en.supplied?vector<int>{en.held.k}:en.ks))for(int u:(en.supplied?vector<int>{en.held.u}:en.us))for(int e:(en.supplied?vector<int>{en.held.e}:en.es))for(int c:(en.supplied?vector<int>{en.held.c}:en.cs)){
  ++trials;if(trials<=resumeSkip)continue;if((trials&127)==0)en.check();en.key=Key{};en.key.P=P;en.key.k=k;en.key.u=u;en.key.e=e;en.key.c=c;en.resetmaps();Dom d=initial;if(en.frozenFilter(d)){pass=true;found=en.key;goto done;}
 }}catch(runtime_error&){capped=true;}
 done:out.precision(15);out<<"{\"status\":\""<<(pass?"SURVIVES":capped?"CAPPED":"REJECTS_ALL")<<"\",\"mode\":"<<en.coreMode<<",\"resume_skip\":"<<resumeSkip<<",\"trials\":"<<trials<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"reject\":"<<en.frozenReject<<",\"cache\":"<<en.setCacheHits;
 if(pass)out<<",\"witness_AF\":["<<found.P<<','<<found.k<<','<<found.u<<','<<found.e<<','<<found.c<<']';out<<"}\n";
}
int main(int argc,char**argv){if(argc<4||argc>5)return 2;resumeSkip=argc==5?atol(argv[4]):0;ifstream in(argv[1]);ofstream out(argv[2]);int mode=atoi(argv[3]);if(mode==-1){int n;in>>n;for(int i=0;i<n;i++){int m;in>>m;solve(in,out,m);}}else solve(in,out,mode);return 0;}
