#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
struct P{int n;array<int,83>x,y;};
struct C{vector<int>w;string type;vector<array<int,2>> points;};
array<array<int,83>,36> g; vector<int>w;map<int,C> cert;vector<char> forbid(1<<18);uint64_t nodes=0;int mode,target;bool timed=false;double cap;chrono::steady_clock::time_point start;
void save(int mask,const P&p,string type,vector<int>ww={}){
 if(ww.empty())ww=w;
 C c{ww,type,{}};for(int i=0;i<p.n;i++)c.points.push_back({p.x[i],p.y[i]});
 auto q=cert.find(mask);if(q==cert.end()||ww.size()<q->second.w.size()||(ww.size()==q->second.w.size()&&ww<q->second.w))cert[mask]=c;
}
void dfs(const P&p,int left,int mask,int parity,int prev){
 if(timed)return;
 if((++nodes&65535)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){timed=true;return;}
 if(left==0){
  int f=0,m=0;for(int i=0;i<p.n;i++){f+=p.x[i]==p.y[i];m+=p.x[i]!=p.y[i];}
  if(f>=2&&m)save(mask,p,"affine_fixed2_moved1");
  else if(mode==1&&f&&m)save(mask,p,"translation_fixed1_moved1");
  else if(mode==2&&parity==0&&f&&m)save(mask,p,"dihedral_even_word_translation");
  if(mode==2&&w.size()<=3){
   array<int,83>h;h.fill(-1);for(int i=0;i<p.n;i++)h[p.x[i]]=p.y[i];P s;s.n=0;int ff=0,mm=0;
   for(int i=0;i<p.n;i++)if(h[p.y[i]]>=0){s.x[s.n]=p.x[i];s.y[s.n++]=h[p.y[i]];ff+=p.x[i]==h[p.y[i]];mm+=p.x[i]!=h[p.y[i]];}
   if(ff&&mm){vector<int>v=w;v.insert(v.end(),w.begin(),w.end());save(mask,s,"dihedral_square_translation",v);}
  }return;
 }
 for(int j=0;j<36;j++){
  if(prev>=0&&(prev^1)==j)continue;int mm=mask|(1<<(j/2));if(forbid[mm])continue;
  P q;q.n=0;bool ident=true;
  for(int i=0;i<p.n;i++){int y=g[j][p.y[i]];if(y>=0){q.x[q.n]=p.x[i];q.y[q.n++]=y;if(y!=p.x[i])ident=false;}}
  if(q.n<(mode==0?3:2))continue;
  w.push_back(j);
  // An identity prefix can be deleted without losing a certificate, but still test it as a leaf.
  if(!ident||left==1)dfs(q,left-1,mm,parity^(1<<(j/2)),j);
  w.pop_back();
 }
}
int main(int argc,char**argv){
 mode=argc>1?atoi(argv[1]):0;cap=argc>2?atof(argv[2]):120;int n;cin>>n;if(n!=18)return 2;
 for(auto &a:g)a.fill(-1);for(int j=0;j<18;j++){int k;cin>>k;while(k--){int x,y;cin>>x>>y;g[j*2][x]=y;g[j*2+1][y]=x;}}
 P p;p.n=83;for(int i=0;i<83;i++)p.x[i]=p.y[i]=i;
 start=chrono::steady_clock::now();int completed=0;
 for(target=1;target<=6;target++){
  dfs(p,target,0,0,-1);if(timed)break;completed=target;
  // Propagate every certified forbidden hyperedge upward; later words cannot improve feasibility.
  for(auto &e:cert)if(e.second.w.size()<=(size_t)target)forbid[e.first]=1;
  for(int bit=0;bit<18;bit++)for(int s=0;s<(1<<18);s++)if(s&(1<<bit))forbid[s]|=forbid[s^(1<<bit)];
 }
 cout<<"{\"complete_length\":"<<completed<<",\"timed\":"<<(timed?"true":"false")<<",\"nodes\":"<<nodes<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"certificates\":[";
 bool first=true;for(auto &e:cert){if(!first)cout<<',';first=false;cout<<"{\"mask\":"<<e.first<<",\"type\":\""<<e.second.type<<"\",\"word\":[";bool f=true;for(int a:e.second.w){if(!f)cout<<',';f=false;cout<<a;}cout<<"],\"action\":[";f=true;for(auto a:e.second.points){if(!f)cout<<',';f=false;cout<<'['<<a[0]<<','<<a[1]<<']';}cout<<"]}";}
 cout<<"]}\n";
}
