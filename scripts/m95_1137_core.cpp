// Independent forward-only partial-source puzzle checker. No Eye file IO.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <tuple>
#include <vector>
using namespace std;
int n,A,model,B,K=4;double cap;vector<vector<int>> obs,word;vector<int> units;
vector<vector<vector<vector<vector<int>>>>> delta;
unsigned long long nodes=0,tested=0;bool capped=false;
chrono::steady_clock::time_point began;
int mod(int x,int m){x%=m;return x<0?x+m:x;}
int unit(int k){return units[k%units.size()];}
vector<int> ordering(int k,int b,int c){
  int M=n-1;vector<int>w(M);iota(w.begin(),w.end(),0);
  if(model==0)sort(w.begin(),w.end(),[&](int x,int y){
    return make_pair(mod((x+1)*(x+1)+(b+1)*(x+1)+(c+1)*(x%3)+k,n),x)<make_pair(mod((y+1)*(y+1)+(b+1)*(y+1)+(c+1)*(y%3)+k,n),y);
  });
  if(model==1){vector<int>pool=w;w.clear();int at=mod(c+1,M),step=2+mod(b+1+k,max(1,M-1));
    while(!pool.empty()){at=(at+step-1)%pool.size();w.push_back(pool[at]);pool.erase(pool.begin()+at);}
  }
  if(model==2){int width=2+mod(b+1,max(1,min(11,M-1)));sort(w.begin(),w.end(),[&](int x,int y){return make_pair(x%width,x/width)<make_pair(y%width,y/width);});int s=mod(c+1+k,M);rotate(w.begin(),w.begin()+s,w.end());}
  return w;
}
void tables(){
  int M=n-1;for(int u=1;u<M;u++)if(gcd(u,M)==1)units.push_back(u);
  delta.resize(4,vector<vector<vector<vector<int>>>>(A+1,vector<vector<vector<int>>>(A+1,vector<vector<int>>(5,vector<int>(A)))));
  for(int k=0;k<4;k++)for(int b=-1;b<A;b++)for(int c=-1;c<A;c++){
    auto W=ordering(k,b,c);
    for(int run=0;run<=4;run++)for(int a=0;a<A;a++){
      int r=0;
      if(model<3)r=W[mod(unit(k)*a,M)];
      if(model==3)r=mod(unit(mod(b+1+k,4))*a+(b+1)*(c+2),M);
      if(model==4)r=mod(unit(k)*a+(b+1)*(b+1)+k*(b+1),M);
      if(model==5)r=mod(unit(k)*a+(b+1)*(b+2)/2+k*mod(b+1,3),M);
      if(model==6)r=mod(unit(k)*(a+b-c),M);
      if(model==7)r=mod(unit(k)*a+(b+1)*(1+run),M);
      delta[k][b+1][c+1][run][a]=r+1;
    }
  }
}
bool visit(int body,int t,int q,int b,int c,int run,int k,int u,int v){
  nodes++;
  if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-began).count()>cap){capped=true;return false;}
  if(t==(int)obs[body].size()){
    if(body+1==B)return true;
    return visit(body+1,0,n-1,-1,-1,0,k,u,v);
  }
  for(int a=0;a<A;a++){
    int z=(q+delta[k][b+1][c+1][run][a])%n;
    if(obs[body][t]>=0&&mod(u*z+v,n)!=obs[body][t])continue;
    word[body][t]=a;
    if(visit(body,t+1,z,a,b,a==b?min(4,run+1):1,k,u,v))return true;
    if(capped)return false;
  }
  return false;
}
int main(){
  cin>>n>>A>>model>>B>>cap;obs.resize(B);word.resize(B);
  for(int b=0;b<B;b++){int l;cin>>l;obs[b].resize(l);word[b].resize(l);for(int&i:obs[b])cin>>i;}
  tables();began=chrono::steady_clock::now();
  for(int k=0;k<K;k++)for(int u=1;u<n;u++)if(gcd(u,n)==1)for(int v=0;v<n;v++){
    tested++;
    if(visit(0,0,n-1,-1,-1,0,k,u,v)){
      cout<<"{\"status\":\"SAT\",\"key\":["<<k<<","<<u<<","<<v<<"],\"plaintext\":[";
      for(int b=0;b<B;b++){if(b)cout<<",";cout<<"[";for(int t=0;t<(int)word[b].size();t++){if(t)cout<<",";cout<<word[b][t];}cout<<"]";}
      cout<<"],\"tested\":"<<tested<<",\"nodes\":"<<nodes<<"}\n";return 0;
    }
    if(capped){cout<<"{\"status\":\"CAPPED\",\"tested\":"<<tested<<",\"nodes\":"<<nodes<<"}\n";return 0;}
  }
  cout<<"{\"status\":\"UNSAT\",\"tested\":"<<tested<<",\"nodes\":"<<nodes<<"}\n";
}
