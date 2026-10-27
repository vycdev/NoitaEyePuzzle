// Reuse the exact frozen Euler algorithm without altering its historical source.
#define main frozen_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main
#include <tuple>

struct UnionFind {
 vector<int> p;
 UnionFind(int n):p(n){iota(p.begin(),p.end(),0);}
 int root(int a){return p[a]==a?a:p[a]=root(p[a]);}
 void join(int a,int b){a=root(a);b=root(b);if(a!=b)p[max(a,b)]=min(a,b);}
};
struct Metrics {
 int lag=0,within=0,full=0,merged=0,global=0,blocks=0,groups=0;
 array<int,41> cross{};
};
Metrics measure(const vector<vector<int>>&ct,const vector<int>&cut,int n){
 Metrics z;int m=ct.size();UnionFind uf(m);
 // Recompute this deterministic data-dependent sensitivity for EVERY null.
 for(int a=0;a<m;a++)for(int b=0;b<a;b++){
  int match=0,count=0;
  for(int t=max(cut[a],cut[b]);t<(int)min(ct[a].size(),ct[b].size());t++){
   count++;match+=ct[a][t]==ct[b][t];
  }
  if(count>=40&&match*2>=count)uf.join(a,b);
 }
 set<int> groups;for(int a=0;a<m;a++)groups.insert(uf.root(a));z.groups=groups.size();
 vector<vector<pair<int,int>>> ev(n);
 for(int a=0;a<m;a++)for(int t=0;t<(int)ct[a].size();t++)ev[ct[a][t]].push_back({a,t});
 set<tuple<int,int,int,int,int>> merged;
 set<pair<int,int>> global;
 set<tuple<int,int,int>> runs;
 for(int label=0;label<n;label++){
  auto&v=ev[label];
  for(int i=0;i<(int)v.size();i++)for(int j=0;j<i;j++){
   auto [a,t]=v[i];auto [b,u]=v[j];int d=abs(t-u);
   if(d==83)z.full++;
   if(t<cut[a]||u<cut[b])continue;
   if(a!=b&&d<=40)z.cross[d]++;
   if(d!=83)continue;
   z.lag++;z.within+=a==b;
   if(t>u){swap(a,b);swap(t,u);}
   int g=uf.root(a),h=uf.root(b);
   merged.insert({g,t,h,u,label});global.insert({t,label});runs.insert({g,h,t});
  }
 }
 z.merged=merged.size();z.global=global.size();
 for(auto [g,h,t]:runs)z.blocks+=!runs.count({g,h,t-1});
 return z;
}
void output(ostream&o,const Metrics&v){
 o<<v.lag<<","<<v.within<<","<<v.full<<","<<v.merged<<","<<v.global<<","<<v.blocks<<","<<v.groups;
 for(int x:v.cross)o<<","<<x;
 o<<"\n";
}
int main(int argc,char**argv){try{
 if(argc!=5)throw runtime_error("input output draws seed");Wake wake;double begin=awake();
 ifstream f(argv[1]);int n,m;f>>n>>m;if(n!=83||m<1||m>9)throw runtime_error("header");
 vector<vector<int>>ct;vector<int>cut;vector<Euler>sam;
 for(int j=0;j<m;j++){
  int size,k;f>>size>>k;if(size<3||size>136||k<1||k>=size)throw runtime_error("geometry");
  vector<int>x(size);for(int&v:x){f>>v;if(v<0||v>=n)throw runtime_error("label");}
  ct.push_back(x);cut.push_back(k-1);sam.emplace_back(vector<int>(x.begin()+k-1,x.end()),n);
 }
 if(!f)throw runtime_error("input");int B=stoi(argv[3]);if(B<0||B>20000)throw runtime_error("draws");
 mt19937_64 rng(stoull(argv[4]));ofstream o(argv[2]);
 o<<"lag83,within83,full83,merged83,global83,blocks83,body_groups";
 for(int d=0;d<=40;d++)o<<",d"<<d;o<<"\n";
 output(o,measure(ct,cut,n));
 for(int b=0;b<B;b++){
  auto out=ct;
  // No extra RNG draws: identical mt19937_64 state to the frozen screen.
  for(int j=0;j<m;j++){auto s=sam[j].draw(rng);copy(s.begin(),s.end(),out[j].begin()+cut[j]);}
  output(o,measure(out,cut,n));
  if(awake()-begin>1200)throw runtime_error("20 minute per packet cap");
 }
 return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
