// Sound short-word affine obstructions, task-local and naming invariant.
#include <array>
#include <vector>
#include <map>
#include <iostream>
#include <chrono>
#include <cstdint>
using namespace std;
struct Partial{int n;array<int,83>x,y;};
struct Cert{vector<int>word;Partial action;};
static vector<array<int,83>>g;static vector<int>w;static map<uint64_t,Cert>certs;
static int P,mode;static uint64_t nodes;static bool capped;static chrono::steady_clock::time_point endtime;
static bool forbidden(uint64_t mask){for(auto&kv:certs)if((kv.first&mask)==kv.first)return true;return false;}
static void dfs(Partial p,int left,uint64_t mask,int prev,uint64_t parity){
 if(capped)return;
 if((++nodes&4095)==0&&chrono::steady_clock::now()>endtime){capped=true;return;}
 if(!left){int fixed=0,moved=0;for(int j=0;j<p.n;j++){fixed+=p.x[j]==p.y[j];moved+=p.x[j]!=p.y[j];}
  if(moved&&(fixed>=2||(mode==1&&fixed)||(mode==2&&parity==0&&fixed)))certs.emplace(mask,Cert{w,p});return;
 }
 for(int k=0;k<(int)g.size();k++){
  if(prev>=0&&(prev^1)==k)continue;uint64_t mm=mask|(1ULL<<(k/2));if(forbidden(mm))continue;
  Partial q;q.n=0;bool identity=true;
  for(int j=0;j<p.n;j++){int y=g[k][p.y[j]];if(y>=0){q.x[q.n]=p.x[j];q.y[q.n++]=y;identity&=y==p.x[j];}}
  if(q.n<(mode?2:3))continue;
  w.push_back(k);if(!identity||left==1)dfs(q,left-1,mm,k,parity^(1ULL<<(k/2)));w.pop_back();
 }
}
int main(int argc,char**argv){
 int nm,depth;double cap;cin>>P>>nm>>depth>>cap>>mode;if(P>83||nm>60)return 2;
 g.resize(nm*2);for(auto&a:g)a.fill(-1);
 for(int i=0;i<nm;i++){int n;cin>>n;while(n--){int x,y;cin>>x>>y;g[2*i][x]=y;g[2*i+1][y]=x;}}
 Partial p;p.n=P;for(int i=0;i<P;i++)p.x[i]=p.y[i]=i;
 endtime=chrono::steady_clock::now()+chrono::duration_cast<chrono::steady_clock::duration>(chrono::duration<double>(cap));
 int complete=0;for(int d=1;d<=depth;d++){dfs(p,d,0,-1,0);if(capped)break;complete=d;}
 cout<<"{\"completed_length\":"<<complete<<",\"capped\":"<<(capped?"true":"false")<<",\"nodes\":"<<nodes<<",\"certificates\":[";bool first=true;
 for(auto&kv:certs){if(!first)cout<<',';first=false;auto&c=kv.second;
  cout<<"{\"core\":[";bool f=true;for(int j=0;j<nm;j++)if(kv.first&(1ULL<<j)){if(!f)cout<<',';f=false;cout<<j;}cout<<"],\"word\":[";
  for(int j=0;j<(int)c.word.size();j++){if(j)cout<<',';cout<<c.word[j];}cout<<"],\"action\":[";
  for(int j=0;j<c.action.n;j++){if(j)cout<<',';cout<<'['<<c.action.x[j]<<','<<c.action.y[j]<<']';}cout<<"]}";
 }cout<<"]}\n";
}
