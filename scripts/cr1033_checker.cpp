// Physical-position root checker and tiny complete-key oracle. No P1 includes.
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
int N,A,B;string rule;vector<int>rs,chart;vector<vector<int>>mv,ct,cr;vector<unsigned char>fault;
void geometry(int x,int k){
 int u=rule=="READLACE"?(A==30?7:2):1;rs.clear();chart.assign(N,-1);
 for(int z=0;z<A;z++){rs.push_back(2*((u*z+k)%A));chart[A<=27?3*z:N*z/A]=rs.back();}
 vector<int>remaining;for(int p=0;p<N;p++)if(find(rs.begin(),rs.end(),p)==rs.end())remaining.push_back(p);
 int cursor=0;for(int&p:chart)if(p<0)p=remaining[cursor++];
 vector<int>bank,rest;for(int p=0;p<N;p++)((p%2==0&&p<2*A)?bank:rest).push_back(p);
 if(rule=="RESERVEWEAVE"){vector<int>r;for(int parity=0;parity<2;parity++)for(int i=parity;i<(int)rest.size();i+=2)r.push_back(rest[i]);rest=r;}
 mv.assign(A,vector<int>(N));
 for(int z=0;z<A;z++){
  if(!fault.empty()){
   rs.clear();chart.clear();for(int j=0;j<A;j++)rs.push_back(A<=27?3*j:N*j/A);for(int p=0;p<N;p++)chart.push_back(p);
   for(int p=0;p<N;p++)mv[z][fault[((x*A+k)*A+z)*N+p]]=p;continue;
  }
  vector<int>inv(N);iota(inv.begin(),inv.end(),0);int b=(z+k)%A;
  if(b&&!(rule=="SPACECAST"&&z==A-1)){
   for(int i=0;i<(int)rest.size();i++)inv[rest[i]]=rest[((i-3*b-x)%(int)rest.size()+(int)rest.size()*10)%(int)rest.size()];
   if(rule=="HINGESELECT"){int h=2+(b+x)%(A-1);for(int i=0;i<h;i++)inv[bank[i]]=bank[h-1-i];}
   else for(int i=0;i<A;i++)inv[bank[i]]=bank[(i-b-x+A*3)%A];
  }
  for(int p=0;p<N;p++)mv[z][p]=rule=="PRETURN"?inv[(p+N-1)%N]:(inv[p]+N-1)%N;
 }
}
bool root(const vector<int>&given){
 vector<int>q(N,-1),owner(N,-1);for(int g=0;g<N;g++)if(given[g]>=0){q[g]=chart[given[g]];if(owner[q[g]]>=0)return false;owner[q[g]]=g;}
 vector<vector<int>>pos(B,vector<int>(N));for(auto&r:pos)iota(r.begin(),r.end(),0);vector<int>t(B);bool change=true;
 while(change){change=false;for(int j=B-1;j>=0;j--)while(t[j]<(int)ct[j].size()){
  int g=ct[j][t[j]],z=-1;
  if(t[j]<(int)cr[j].size()){
   z=cr[j][t[j]];int origin=find(pos[j].begin(),pos[j].end(),rs[z])-pos[j].begin();
   if((q[g]>=0&&q[g]!=origin)||(owner[origin]>=0&&owner[origin]!=g))return false;q[g]=origin;owner[origin]=g;
  }else if(q[g]>=0){z=find(rs.begin(),rs.end(),pos[j][q[g]])-rs.begin();if(z>=A)return false;}else break;
  for(int&p:pos[j])p=mv[z][p];t[j]++;change=true;
 }}return true;
}
bool full(const vector<int>&q,const vector<int>&given){
 for(int g=0;g<N;g++)if(given[g]>=0&&q[g]!=given[g])return false;
 for(int j=0;j<B;j++){
  vector<int>pos;for(int v:q)pos.push_back(chart[v]);
  for(int t=0;t<(int)ct[j].size();t++){
   int z=find(rs.begin(),rs.end(),pos[ct[j][t]])-rs.begin();if(z>=A||(t<(int)cr[j].size()&&cr[j][t]!=z))return false;
   for(int&p:pos)p=mv[z][p];
  }
 }return true;
}
int main(int argc,char**argv){
 if(argc!=4)return 1;rule=argv[1];bool brute=string(argv[2])=="brute";if(string(argv[3])!="-"){ifstream f(argv[3],ios::binary);fault=vector<unsigned char>(istreambuf_iterator<char>(f),{});}
 ios::sync_with_stdio(false);cin.tie(nullptr);double cap;int limit,en,arm,seed,profile;
 while(cin>>N>>A>>B>>cap>>limit>>en>>arm>>seed>>profile){
  vector<int>dom[4];for(auto&d:dom){int count;cin>>count;d.resize(count);for(int&v:d)cin>>v;}
  vector<int>given(N);for(int&v:given)cin>>v;ct.assign(B,{});cr.assign(B,{});
  for(int j=0;j<B;j++){int n,c;cin>>n>>c;ct[j].resize(n);cr[j].resize(c);for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;}
  if(!cin)return 2;auto start=chrono::steady_clock::now();vector<int>live;uint64_t keys=0,words=0;bool stop=false;
  for(int x:dom[0])for(int k:dom[1]){
   if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stop=true;goto done;}
   geometry(x,k);bool ok=false;
   if(brute){vector<int>q(N);iota(q.begin(),q.end(),0);do{if(full(q,given)){ok=true;keys++;}}while(next_permutation(q.begin(),q.end()));}
   else ok=root(given);
   if(ok)live.push_back(x*A+k);words++;
  }
 done:
  cout<<"{\"status\":\""<<(stop?"UNRESOLVED":"ROOT_CENSUS")<<"\",\"words\":"<<words<<",\"complete_keys\":"<<keys<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"survivor_ids\":[";
  for(size_t i=0;i<live.size();i++)cout<<(i?",":"")<<live[i];cout<<"]}"<<endl;
 }
}
