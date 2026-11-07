// Exact pinned1054metrics; no approximate thresholds and one thread.
#include "../generated/m98_1158/pinned/scripts/rt1065_native.cpp"
#include <chrono>
#include <map>
#include <set>
#include <tuple>
#include <climits>
static chrono::steady_clock::time_point sd_deadline;
static unsigned long long sd_ticks;
static void sd_check(){if((++sd_ticks&1023)==0 && chrono::steady_clock::now()>sd_deadline)throw 1151;}
using Geo=array<int,7>; // i,j,s,t,u,v,d
static int cycles(const vector<Geo>&hs){
 struct E{int to,s,t,d,code;};vector<E>adj[9];
 for(int k=0;k<(int)hs.size();k++){auto h=hs[k];adj[h[0]].push_back({h[1],h[2],h[3],h[6],2*k});adj[h[1]].push_back({h[0],h[4],h[5],-h[6],2*k+1});}
 set<vector<int>>found;vector<int>w;
 auto canonical=[](const vector<int>&z){vector<int>best=z,rev;for(auto it=z.rbegin();it!=z.rend();++it)rev.push_back(*it^1);for(const auto&v:{z,rev})for(int j=0;j<(int)v.size();j++){vector<int>a(v.begin()+j,v.end());a.insert(a.end(),v.begin(),v.begin()+j);best=min(best,a);}return best;};
 function<void(int,int,int,int,int,int)>visit=[&](int root,int v,int seen,int delta,int lo,int hi){
  for(auto e:adj[v]){sd_check();
   if(!w.empty()&&e.code==(w.back()^1))continue;int left=max(lo,e.s-delta),right=min(hi,e.t-delta);if(left>=right)continue;
   w.push_back(e.code);
   if(e.to==root&&w.size()>=2&&delta+e.d==0)found.insert(canonical(w));
   else if(!(seen&(1<<e.to))&&w.size()<8)visit(root,e.to,seen|(1<<e.to),delta+e.d,left,right);
   w.pop_back();
  }
 };
 for(int root=0;root<9;root++)visit(root,root,1<<root,0,-100000,100000);
 return found.size();
}
extern "C" int cy_metrics(const int*ct,const int*lens,const int*copies,int nc,int*out){
 sd_deadline=chrono::steady_clock::now()+chrono::milliseconds(1000);sd_ticks=0;try{
 vector<int>records(8192*10),tables(8192*83);int nh=detect1065(ct,lens,records.data(),tables.data(),8192);if(nh<0)return -1;
 int ni=0,defined=0,noncommute=0;vector<Geo>geo;
 for(int h=0;h<nh;h++){
  int*r=records.data()+10*h;geo.push_back({r[0],r[1],r[2],r[3],r[4],r[5],r[6]});bool nonid=false;
  for(int x=0;x<83;x++)if(tables[83*h+x]>=0&&tables[83*h+x]!=x)nonid=true;ni+=nonid;
 }
 for(int a=0;a<nh;a++)for(int b=a+1;b<nh;b++)for(int x=0;x<83;x++){
  sd_check();int gx=tables[83*b+x],fx=tables[83*a+x];if(gx<0||fx<0)continue;
  int fg=tables[83*a+gx],gf=tables[83*b+fx];if(fg<0||gf<0)continue;defined++;noncommute+=fg!=gf;
 }
 int foundcopies=0;
 for(int k=0;k<nc;k++){const int*c=copies+5*k;bool found=false;for(auto g:geo)if(g[0]==c[0]&&g[1]==c[2]&&g[6]==c[3]-c[1]&&min(g[3],c[1]+c[4])-max(g[2],c[1])>=24)found=true;out[8+k]=found;foundcopies+=found;}
 auto sorted=geo;sort(sorted.begin(),sorted.end(),[](Geo a,Geo b){return tie(a[0],a[1],a[6],a[2])<tie(b[0],b[1],b[6],b[2]);});
 vector<Geo>merged;
 for(auto h:sorted){if(merged.empty()||tie(h[0],h[1],h[6])!=tie(merged.back()[0],merged.back()[1],merged.back()[6])||h[2]>merged.back()[3])merged.push_back(h);else{auto&m=merged.back();m[3]=max(m[3],h[3]);m[5]=m[3]+m[6];}}
 out[0]=nh;out[1]=ni;out[2]=merged.size();out[3]=cycles(merged);out[4]=cycles(geo);out[5]=noncommute;out[6]=defined;out[7]=foundcopies;return 0;
}catch(int){return -2;}
}
