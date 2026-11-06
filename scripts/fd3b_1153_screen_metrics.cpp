// Exact pinned1054metrics; no approximate thresholds and one thread.
// Independent copy-pattern detector and partial-word certificates for the puzzle.
#include <algorithm>
#include <array>
#include <functional>
#include <vector>
using namespace std;
extern "C" int detect1065(const int* input,const int* lengths,int* records,int* tables,int cap){
 int offset[9]={0},prefix[9]={0};for(int i=1;i<9;i++)offset[i]=offset[i-1]+lengths[i-1];
 for(int b=0;b<9;b++)for(int a=0;a<b;a++){
  int n=0;while(n<min(lengths[a],lengths[b])&&input[offset[a]+n]==input[offset[b]+n])++n;prefix[b]=max(prefix[b],n);
 }
 int count=0;
 for(int a=0;a<9;a++)for(int b=a+1;b<9;b++)for(int delta=1-lengths[a];delta<lengths[b];delta++){
  int lo=max(prefix[a],prefix[b]-delta),hi=min(lengths[a],lengths[b]-delta);
  for(int start=lo;start+24<=hi;start++){
   array<int,125> f,rev;f.fill(-1);rev.fill(-1);int end=start,unique=0,literal=0;
   while(end<hi){int x=input[offset[a]+end],y=input[offset[b]+end+delta];if((f[x]!=-1&&f[x]!=y)||(rev[y]!=-1&&rev[y]!=x))break;
    if(f[x]==-1)++unique;f[x]=y;rev[y]=x;literal+=x==y;++end;
   }
   int width=end-start;if(width<24||width-unique<3||4*literal>width)continue;
   if(start>lo){int x=input[offset[a]+start-1],y=input[offset[b]+start-1+delta];if((f[x]==-1||f[x]==y)&&(rev[y]==-1||rev[y]==x))continue;}
   if(count>=cap)return -1;
   int r[]={a,b,start,end,start+delta,end+delta,delta,width,width-unique,literal};copy(r,r+10,records+10*count);copy(f.begin(),f.end(),tables+125*count);++count;
  }
 }
 return count;
}
// Result: first obstructing word of length<=4, by increasing depth, in a common
// conjugacy class where nonidentity elements have at most bound active fixed points.
extern "C" int word1065(const int* maps,int m,const int* active,int bound,int* outword,int* output){
 vector<array<int,125>> g(2*m);for(int k=0;k<m;k++){g[2*k+1].fill(-1);for(int x=0;x<125;x++){int y=maps[125*k+x];g[2*k][x]=y;if(y>=0)g[2*k+1][y]=x;}}
 array<int,125> id;for(int x=0;x<125;x++)id[x]=x;vector<int> word;int found=0;
 function<bool(array<int,125>,int)> search=[&](array<int,125> prev,int remain){
  if(!remain){int fixed=0,moved=0;for(int x=0;x<125;x++){fixed+=(prev[x]==x&&active[x]);moved+=prev[x]>=0&&prev[x]!=x;}if(fixed>bound&&moved){copy(word.begin(),word.end(),outword);copy(prev.begin(),prev.end(),output);found=word.size();return true;}return false;}
  for(int k=0;k<2*m;k++){
   if(!word.empty()&&k==(word.back()^1))continue;
   array<int,125> next;int possible=0;for(int x=0;x<125;x++){int y=prev[x];next[x]=y<0?-1:g[k][y];possible+=next[x]>=0&&active[x];}
   if(possible<=bound)continue;word.push_back(k);if(search(next,remain-1))return true;word.pop_back();
  }return false;
 };
 for(int depth=1;depth<=4;depth++)if(search(id,depth))return found;return 0;
}

#include <map>
#include <set>
#include <tuple>
#include <climits>
using Geo=array<int,7>; // i,j,s,t,u,v,d
static int cycles(const vector<Geo>&hs){
 struct E{int to,s,t,d,code;};vector<E>adj[9];
 for(int k=0;k<(int)hs.size();k++){auto h=hs[k];adj[h[0]].push_back({h[1],h[2],h[3],h[6],2*k});adj[h[1]].push_back({h[0],h[4],h[5],-h[6],2*k+1});}
 set<vector<int>>found;vector<int>w;
 auto canonical=[](const vector<int>&z){vector<int>best=z,rev;for(auto it=z.rbegin();it!=z.rend();++it)rev.push_back(*it^1);for(const auto&v:{z,rev})for(int j=0;j<(int)v.size();j++){vector<int>a(v.begin()+j,v.end());a.insert(a.end(),v.begin(),v.begin()+j);best=min(best,a);}return best;};
 function<void(int,int,int,int,int,int)>visit=[&](int root,int v,int seen,int delta,int lo,int hi){
  if(found.size()>=7)return;
  for(auto e:adj[v]){
   if(found.size()>=7)return;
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
 vector<int>records(8192*10),tables(8192*125);int nh=detect1065(ct,lens,records.data(),tables.data(),8192);if(nh<0)return -1;
 int ni=0,defined=0,noncommute=0;vector<Geo>geo;
 for(int h=0;h<nh;h++){
  int*r=records.data()+10*h;geo.push_back({r[0],r[1],r[2],r[3],r[4],r[5],r[6]});bool nonid=false;
  for(int x=0;x<125;x++)if(tables[125*h+x]>=0&&tables[125*h+x]!=x)nonid=true;ni+=nonid;
 }
 for(int a=0;a<nh;a++)for(int b=a+1;b<nh;b++)for(int x=0;x<125;x++){
  int gx=tables[125*b+x],fx=tables[125*a+x];if(gx<0||fx<0)continue;
  int fg=tables[125*a+gx],gf=tables[125*b+fx];if(fg<0||gf<0)continue;defined++;noncommute+=fg!=gf;
 }
 int foundcopies=0;
 for(int k=0;k<nc;k++){const int*c=copies+5*k;bool found=false;for(auto g:geo)if(g[0]==c[0]&&g[1]==c[2]&&g[6]==c[3]-c[1]&&min(g[3],c[1]+c[4])-max(g[2],c[1])>=24)found=true;out[8+k]=found;foundcopies+=found;}
 auto sorted=geo;sort(sorted.begin(),sorted.end(),[](Geo a,Geo b){return tie(a[0],a[1],a[6],a[2])<tie(b[0],b[1],b[6],b[2]);});
 vector<Geo>merged;
 for(auto h:sorted){if(merged.empty()||tie(h[0],h[1],h[6])!=tie(merged.back()[0],merged.back()[1],merged.back()[6])||h[2]>merged.back()[3])merged.push_back(h);else{auto&m=merged.back();m[3]=max(m[3],h[3]);m[5]=m[3]+m[6];}}
 out[0]=nh;out[1]=ni;out[2]=merged.size();out[3]=cycles(merged);out[4]=cycles(geo);out[5]=noncommute;out[6]=defined;out[7]=foundcopies;return 0;
}
