// Certified one-violation coordinate-model rotations; never an UNSAT oracle.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <deque>
#include <iostream>
#include <numeric>
#include <set>
#include <unordered_set>
#include <vector>
using namespace std;
struct Move{int u,v;vector<int>affected;};struct State{vector<uint8_t>p;int bad;};
int main(int argc,char**argv){
 double cap=atof(argv[1]);size_t limit=argc>2?strtoull(argv[2],nullptr,10):200000;int n,A,B,F;cin>>n>>A>>B;vector<bool>D(n);for(int i=0;i<A;i++){int d;cin>>d;D[d]=true;}vector<vector<int>>inv(B,vector<int>(n));for(auto&r:inv)for(int x=0;x<n;x++){int y;cin>>y;r[y]=x;}
 cin>>F;vector<array<int,4>>fs(F);vector<vector<int>>inc(n+1);vector<bool>active(n+1);for(int i=0;i<F;i++){for(int&x:fs[i])cin>>x;int u=fs[i][0],v=fs[i][1];inc[u].push_back(i);if(u!=v)inc[v].push_back(i);active[u]=active[v]=true;}
 auto allowed=[&](const vector<uint8_t>&p,int i){auto f=fs[i];int u=f[0]==n?p[n]:inv[f[2]][p[f[0]]],v=inv[f[3]][p[f[1]]];return (bool)D[(v-u+n)%n];};
 auto hash=[&](const vector<uint8_t>&p){uint64_t h=1469598103934665603ULL;for(int i=0;i<=n;i++)if(active[i]){h^=p[i]+1;h*=1099511628211ULL;}return h;};
 vector<Move>moves;for(int u=0;u<n;u++)if(active[u])for(int v=0;v<n;v++)if(u!=v&&(!active[v]||u<v)){Move m{u,v,inc[u]};m.affected.insert(m.affected.end(),inc[v].begin(),inc[v].end());sort(m.affected.begin(),m.affected.end());m.affected.erase(unique(m.affected.begin(),m.affected.end()),m.affected.end());moves.push_back(m);}if(active[n])for(int v=0;v<n;v++)moves.push_back({n,v,inc[n]});
 vector<vector<int>>witness(F);deque<State>queue;unordered_set<uint64_t>seen;int S;cin>>S;bool fullSAT=false;vector<uint8_t>full;
 for(int s=0;s<S;s++){vector<uint8_t>p(n+1);for(auto&x:p){int a;cin>>a;x=a;}int bad=-1,count=0;for(int i=0;i<F;i++)if(!allowed(p,i)){bad=i;count++;}if(count==0){fullSAT=true;full=p;}if(count!=1)continue;witness[bad]=vector<int>(p.begin(),p.end());if(seen.insert(hash(p)).second)queue.push_back({p,bad});}
 vector<vector<pair<int,int>>>repairs(F);for(int i=0;i<F;i++)for(int x=0;x<n;x++)for(int y=0;y<n;y++){if(fs[i][0]==fs[i][1]&&x!=y)continue;if(fs[i][0]!=fs[i][1]&&fs[i][0]!=n&&x==y)continue;int u=fs[i][0]==n?x:inv[fs[i][2]][x],v=inv[fs[i][3]][y];if(D[(v-u+n)%n])repairs[i].push_back({x,y});}
 auto start=chrono::steady_clock::now();uint64_t proposals=0,states=0;bool capped=false;vector<uint8_t>twoModel;vector<int>twoBad;
 while(!queue.empty()&&!fullSAT){State state=std::move(queue.front());queue.pop_front();states++;
  for(auto xy:repairs[state.bad]){for(int order=0;order<2;order++){
   if((proposals++&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;break;}
   auto&p=state.p;auto original=p;vector<int>owner(n);for(int g=0;g<n;g++)owner[p[g]]=g;
   auto place=[&](int g,int x){if(g==n){p[n]=x;return;}int h=owner[x];swap(p[g],p[h]);owner[p[g]]=g;owner[p[h]]=h;};
   auto f=fs[state.bad];if(order==0){place(f[0],xy.first);place(f[1],xy.second);}else{place(f[1],xy.second);place(f[0],xy.first);}
   vector<int>bad;for(int i=0;i<F;i++)if(!allowed(p,i)){bad.push_back(i);if(bad.size()>2)break;}
   if(bad.empty()){fullSAT=true;full=p;}
   if(bad.size()==1){int b=bad[0];bool fresh=witness[b].empty();if(fresh)witness[b]=vector<int>(p.begin(),p.end());if(seen.size()<limit&&seen.insert(hash(p)).second){if(fresh)queue.push_front({p,b});else queue.push_back({p,b});}}
   if(bad.size()==2&&twoModel.empty()){twoModel=p;twoBad=bad;}
   p=std::move(original);if(fullSAT)break;
  }if(capped||fullSAT)break;}
  if(capped||fullSAT)break;
  for(int phase=0;phase<2&&!fullSAT;phase++)for(const auto&m:moves){bool before=binary_search(m.affected.begin(),m.affected.end(),state.bad);if(before!=(phase==0))continue;
   if((proposals++&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;break;}
   auto&p=state.p;int old=p[n];if(m.u==n)p[n]=m.v;else swap(p[m.u],p[m.v]);int after=0,bad=state.bad;for(int i:m.affected)if(!allowed(p,i)){after++;bad=i;if(after>(int)before)break;}
   if(before&&after==0){fullSAT=true;full=p;}
   if(after==(int)before){bool fresh=witness[bad].empty();if(fresh)witness[bad]=vector<int>(p.begin(),p.end());if(seen.size()<limit&&seen.insert(hash(p)).second){if(fresh)queue.push_front({p,bad});else queue.push_back({p,bad});}}
   if(m.u==n)p[n]=old;else swap(p[m.u],p[m.v]);if(fullSAT)break;
  }
  if(capped)break;bool all=true;for(auto&w:witness)all&=!w.empty();if(all)break;
 }
 cout<<"{\"status\":\""<<(fullSAT?"FULL_SAT":capped?"CAPPED":"FINISHED")<<"\",\"states\":"<<states<<",\"visited\":"<<seen.size()<<",\"proposals\":"<<proposals<<",\"witnesses\":[";bool first=true;
 for(int i=0;i<F;i++)if(!witness[i].empty()){if(!first)cout<<',';first=false;cout<<"{\"deleted_index\":"<<i<<",\"assignment\":[";for(int g=0;g<=n;g++){if(g)cout<<',';cout<<'['<<g<<','<<witness[i][g]<<']';}cout<<"]}";}cout<<"],\"two_defect_model\":[";for(int g=0;g<(int)twoModel.size();g++){if(g)cout<<',';cout<<'['<<g<<','<<int(twoModel[g])<<']';}cout<<"],\"two_defect_indices\":[";for(int i=0;i<(int)twoBad.size();i++){if(i)cout<<',';cout<<twoBad[i];}cout<<"]}\n";
}
