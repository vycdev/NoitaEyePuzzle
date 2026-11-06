// Exact puzzle-core CSP with sound root path-consistency filtering.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <random>
#include <set>
#include <vector>
using namespace std;using Bits=__uint128_t;
int count(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
int first(Bits b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
struct Arc{int u,v;vector<Bits>support;};
int main(int argc,char**argv){
 double cap=atof(argv[1]);mt19937_64 rng(strtoull(argv[2],nullptr,10));int n,A,B,F;cin>>n>>A>>B;vector<bool>D(n);for(int i=0;i<A;i++){int d;cin>>d;D[d]=true;}vector<vector<int>>inv(B,vector<int>(n));for(auto&v:inv)for(int x=0;x<n;x++){int y;cin>>y;v[y]=x;}
 cin>>F;vector<array<int,4>>facts(F);set<int>names;for(auto&f:facts){for(int&x:f)cin>>x;names.insert(f[0]);names.insert(f[1]);}vector<int>label(names.begin(),names.end());int M=label.size();map<int,int>idx;for(int i=0;i<M;i++)idx[label[i]]=i;Bits full=(Bits(1)<<n)-1;
 vector<vector<vector<Bits>>>R(M,vector<vector<Bits>>(M,vector<Bits>(n)));vector<Bits>dom(M,full);vector<int>degree(M),pref(M,-1);
 for(int i=0;i<M;i++)for(int j=0;j<M;j++)for(int x=0;x<n;x++)R[i][j][x]=i==j?Bits(1)<<x:(label[i]!=n&&label[j]!=n?full&~(Bits(1)<<x):full);
 for(auto f:facts){int i=idx[f[0]],j=idx[f[1]];degree[i]++;degree[j]++;
  if(i==j){for(int x=0;x<n;x++){int u=f[0]==n?x:inv[f[2]][x],v=inv[f[3]][x];if(!D[(v-u+n)%n])dom[i]&=~(Bits(1)<<x);}continue;}
  for(int x=0;x<n;x++){Bits support=0;for(int y=0;y<n;y++){int u=f[0]==n?x:inv[f[2]][x],v=inv[f[3]][y];if(D[(v-u+n)%n])support|=Bits(1)<<y;}Bits removed=R[i][j][x]&~support;R[i][j][x]&=support;while(removed){int y=first(removed);removed&=removed-1;R[j][i][y]&=~(Bits(1)<<x);}}
 }
 int K=0;cin>>K;while(K--){int g,x;cin>>g>>x;if(idx.count(g))dom[idx[g]]&=Bits(1)<<x;}int H=0;cin>>H;while(H--){int g,x;cin>>g>>x;if(idx.count(g))pref[idx[g]]=x;}
 auto start=chrono::steady_clock::now();auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};bool contradiction=false,pcComplete=false,timed=false,found=false;uint64_t nodes=0,removedTotal=0;int rounds=0;
 auto rootAC=[&](){bool changed=true;while(changed){changed=false;for(int i=0;i<M;i++){Bits good=dom[i];for(Bits z=dom[i];z;z&=z-1){int x=first(z);for(int j=0;j<M;j++)if(i!=j&&!(R[i][j][x]&dom[j])){good&=~(Bits(1)<<x);break;}}if(!good)return false;if(good!=dom[i]){dom[i]=good;changed=true;}}}return true;};
 vector<int>order(M);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int i,int j){return degree[i]>degree[j];});
 bool changed=true;while(changed&&!contradiction){changed=false;rounds++;if(!rootAC()){contradiction=true;break;}
  for(int k:order){if(elapsed()>min(10.,cap*.5))break;for(int i=0;i<M;i++)if(i!=k)for(int j=0;j<M;j++)if(j!=i&&j!=k)for(Bits xx=dom[i];xx;xx&=xx-1){int x=first(xx);Bits old=R[i][j][x],want=old&dom[j],united=0;for(Bits zz=R[i][k][x]&dom[k];zz;zz&=zz-1){united|=R[k][j][first(zz)];if((united&want)==want)break;}Bits now=want&united;if(now!=old){Bits removed=old&~now;removedTotal+=count(removed);R[i][j][x]=now;while(removed){int y=first(removed);removed&=removed-1;R[j][i][y]&=~(Bits(1)<<x);}changed=true;}}
   if(!rootAC()){contradiction=true;break;}
  }
  if(elapsed()>min(10.,cap*.5))break;if(!changed)pcComplete=true;
 }
 vector<Arc>arcs;vector<vector<int>>incoming(M);
 if(!contradiction){for(int i=0;i<M;i++)for(int j=0;j<M;j++)if(i!=j){bool proper=false;for(Bits xx=dom[i];xx;xx&=xx-1){int x=first(xx);Bits base=label[i]!=n&&label[j]!=n?dom[j]&~(Bits(1)<<x):dom[j];if((R[i][j][x]&dom[j])!=base){proper=true;break;}}if(proper){incoming[j].push_back(arcs.size());arcs.push_back({i,j,R[i][j]});}}}
 auto propagate=[&](vector<Bits>&d){queue<int>q;vector<bool>queued(arcs.size(),true);for(int i=0;i<(int)arcs.size();i++)q.push(i);bool singles=true;while(!q.empty()||singles){if(singles){singles=false;Bits used=0;for(int i=0;i<M;i++){if(!d[i])return false;if(label[i]!=n&&count(d[i])==1){if(used&d[i])return false;used|=d[i];}}for(int i=0;i<M;i++)if(label[i]!=n&&count(d[i])>1){Bits next=d[i]&~used;if(!next)return false;if(next!=d[i]){d[i]=next;if(count(next)==1)singles=true;for(int a:incoming[i])if(!queued[a]){queued[a]=true;q.push(a);}}}}if(q.empty())continue;int a=q.front();q.pop();queued[a]=false;auto&ar=arcs[a];Bits next=0;for(Bits z=d[ar.u];z;z&=z-1){int x=first(z);if(ar.support[x]&d[ar.v])next|=Bits(1)<<x;}if(!next)return false;if(next!=d[ar.u]){d[ar.u]=next;if(count(next)==1)singles=true;for(int b:incoming[ar.u])if(!queued[b]){queued[b]=true;q.push(b);}}}return true;};
 auto matching=[&](const vector<Bits>&d){vector<int>owner(n,-1);function<bool(int,vector<bool>&)>augment=[&](int i,vector<bool>&seen){for(Bits z=d[i];z;z&=z-1){int x=first(z);if(seen[x])continue;seen[x]=true;if(owner[x]<0||augment(owner[x],seen)){owner[x]=i;return true;}}return false;};for(int i=0;i<M;i++)if(label[i]!=n){vector<bool>seen(n);if(!augment(i,seen))return false;}return true;};
 vector<int>answer;function<void(vector<Bits>,int)>dfs=[&](vector<Bits>d,int depth){nodes++;if(found)return;if(elapsed()>cap){timed=true;return;}if(!propagate(d)||(depth%4==0&&!matching(d)))return;int v=-1;for(int i=0;i<M;i++)if(count(d[i])>1&&(v<0||count(d[i])<count(d[v])||(count(d[i])==count(d[v])&&degree[i]>degree[v])))v=i;if(v<0){found=true;for(auto b:d)answer.push_back(first(b));return;}vector<int>values;for(Bits z=d[v];z;z&=z-1)values.push_back(first(z));shuffle(values.begin(),values.end(),rng);auto p=find(values.begin(),values.end(),pref[v]);if(p!=values.end())rotate(values.begin(),p,p+1);for(int x:values){if(found||timed)break;auto nd=d;nd[v]=Bits(1)<<x;dfs(nd,depth+1);}};
 if(!contradiction)dfs(dom,0);cout<<"{\"status\":\""<<(found?"SAT":timed?"CAPPED":"UNSAT")<<"\",\"nodes\":"<<nodes<<",\"pc_rounds\":"<<rounds<<",\"pc_removed\":"<<removedTotal<<",\"pc_complete\":"<<(pcComplete?"true":"false")<<",\"root_refuted\":"<<(contradiction?"true":"false")<<",\"assignment\":[";for(int i=0;i<(int)answer.size();i++){if(i)cout<<',';cout<<'['<<label[i]<<','<<answer[i]<<']';}cout<<"]}\n";
}
