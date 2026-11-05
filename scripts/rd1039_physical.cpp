// Independent physical-card oracle. No pinned solver, tables or Python imports.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int N,A,B;vector<vector<int>>ct,cr,moves;vector<int>readers,chart,rot;
void geometry(int x,int k,int u,int v){
 vector<int>bank,rest;for(int p=0;p<N;p++)((p%2==0&&p<2*A)?bank:rest).push_back(p);
 readers.clear();chart.assign(N,-1);rot.resize(N);iota(rot.begin(),rot.end(),0);
 for(int z=0;z<A;z++){readers.push_back(bank[(z+k)%A]);chart[3*z]=readers.back();}
 vector<int>remaining;for(int p=0;p<N;p++)if(find(readers.begin(),readers.end(),p)==readers.end())remaining.push_back(p);
 int j=0;for(int&p:chart)if(p<0)p=remaining[j++];
 for(int i=0;i<A;i++)rot[bank[i]]=bank[(i+u)%A];
 for(int i=0;i<N-A;i++)rot[rest[i]]=rest[(i+v)%(N-A)];
 moves.assign(A,vector<int>(N));
 for(int z=0;z<A;z++){
  vector<int>dest(N);iota(dest.begin(),dest.end(),0);int b=(z+k)%A;
  if(b){
   for(int i=0;i<A;i++)dest[bank[i]]=bank[(i-b-x+3*A)%A];
   for(int i=0;i<N-A;i++)dest[rest[i]]=rest[(i-3*b-x+10*(N-A))%(N-A)];
  }
  for(int p=0;p<N;p++)moves[z][p]=(dest[p]+N-1)%N;
 }
}
bool full(const vector<int>&q,const vector<int>&given){
 for(int g=0;g<N;g++)if(given[g]>=0&&given[g]!=q[g])return false;
 for(int j=0;j<B;j++){
  vector<int>pos(N);for(int g=0;g<N;g++)pos[g]=rot[chart[q[g]]];
  for(int t=0;t<(int)ct[j].size();t++){
   int z=find(readers.begin(),readers.end(),pos[ct[j][t]])-readers.begin();
   if(z>=A||(t<(int)cr[j].size()&&cr[j][t]!=z))return false;
   for(int&p:pos)p=moves[z][p];
  }
 }return true;
}
bool root(const vector<int>&given){
 vector<int>q(N,-1),owner(N,-1);for(int g=0;g<N;g++)if(given[g]>=0){q[g]=rot[chart[given[g]]];if(owner[q[g]]>=0)return false;owner[q[g]]=g;}
 vector<vector<int>>pos(B,vector<int>(N));for(auto&r:pos)iota(r.begin(),r.end(),0);
 vector<int>t(B);bool change=true;
 while(change){change=false;for(int j=B-1;j>=0;j--)while(t[j]<(int)ct[j].size()){
  int g=ct[j][t[j]],z=-1;
  if(t[j]<(int)cr[j].size()){
   z=cr[j][t[j]];int origin=find(pos[j].begin(),pos[j].end(),readers[z])-pos[j].begin();
   if((q[g]>=0&&q[g]!=origin)||(owner[origin]>=0&&owner[origin]!=g))return false;
   q[g]=origin;owner[origin]=g;
  }else if(q[g]>=0){z=find(readers.begin(),readers.end(),pos[j][q[g]])-readers.begin();if(z>=A)return false;}
  else break;
  for(int&p:pos[j])p=moves[z][p];t[j]++;change=true;
 }}return true;
}
int main(int argc,char**argv){
 if(argc!=2)return 1;bool brute=string(argv[1])=="brute";
 ios::sync_with_stdio(false);cin.tie(nullptr);double cap;int limit,en,arm,seed,profile;
 while(cin>>N>>A>>B>>cap>>limit>>en>>arm>>seed>>profile){
  vector<int>d[4];for(auto&v:d){int n;cin>>n;v.resize(n);for(int&x:v)cin>>x;}
  vector<int>given(N);for(int&v:given)cin>>v;ct.assign(B,{});cr.assign(B,{});
  for(int j=0;j<B;j++){int n,c;cin>>n>>c;ct[j].resize(n);cr[j].resize(c);for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;}
  if(!cin)return 2;auto start=chrono::steady_clock::now();vector<int>live;uint64_t keys=0,words=0;bool stop=false;
  for(int x:d[0])for(int k:d[1])for(int u:d[2])for(int v:d[3]){
   if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stop=true;goto done;}
   geometry(x,k,u,v);bool ok=false;
   if(brute){vector<int>q(N);iota(q.begin(),q.end(),0);do{if(full(q,given)){ok=true;keys++;}}while(next_permutation(q.begin(),q.end()));}
   else ok=root(given);
   if(ok)live.push_back(((x*A+k)*A+u)*(N-A)+v);words++;
  }
 done:
  cout<<"{\"status\":\""<<(stop?"UNRESOLVED":"ROOT_CENSUS")<<"\",\"words\":"<<words
      <<",\"complete_key_count\":"<<keys<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"survivor_ids\":[";
  for(size_t j=0;j<live.size();j++)cout<<(j?",":"")<<live[j];cout<<"]}"<<endl;
 }
}
