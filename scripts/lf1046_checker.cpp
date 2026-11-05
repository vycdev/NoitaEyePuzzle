// Independent physical-position leader checker; no P1 include or pull tables.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
int N,A,B,h,mode;vector<int>rs,chart;vector<vector<int>>mv,ct,cr;
void geometry(int x,int k){
 rs.clear();chart.assign(N,-1);for(int a=0;a<A;a++){rs.push_back(2*((a+k)%A));chart[A<=27?3*a:N*a/A]=rs.back();}
 int cursor=0;for(int&p:chart)if(p<0){while(find(rs.begin(),rs.end(),cursor)!=rs.end())cursor++;p=cursor++;}
 vector<int>bank,rest;for(int p=0;p<N;p++)((p%2==0&&p<2*A)?bank:rest).push_back(p);
 mv.assign(A,vector<int>(N));for(int a=0;a<A;a++){
  vector<int>back(N);iota(back.begin(),back.end(),0);int b=(a+k)%A;
  if(b)for(auto group:{bank,rest}){int shift=(group==bank?b+x:3*b+x),sz=group.size();for(int j=0;j<sz;j++)back[group[j]]=group[(j-shift%sz+sz)%sz];}
  for(int p=0;p<N;p++)mv[a][p]=(back[p]+N-1)%N;
 }
}
bool root(const vector<int>&given,int a0,int a1){
 vector<int>names(N,-1),used(N,-1);for(int y=0;y<N;y++)if(given[y]>=0){int p=chart[given[y]];if(used[p]>=0)return false;names[y]=p;used[p]=y;}
 vector<vector<int>>positions(B,vector<int>(N));for(auto&r:positions)iota(r.begin(),r.end(),0);vector<int>t(B,mode?h:0);
 bool changed=true;while(changed){changed=false;for(int b=0;b<B;b++)while(t[b]<(int)ct[b].size()){
  int at=t[b],y=ct[b][at],a=-1;auto&pos=positions[b];
  if(!mode&&at<h)a=at==0?a0:a1;
  else {int j=at-h;if(j<(int)cr[b].size())a=cr[b][j];}
  if(a<0){if(names[y]<0)break;a=find(rs.begin(),rs.end(),pos[names[y]])-rs.begin();if(a>=A)return false;}
  int origin=find(pos.begin(),pos.end(),rs[a])-pos.begin();
  if((names[y]>=0&&names[y]!=origin)||(used[origin]>=0&&used[origin]!=y))return false;
  names[y]=origin;used[origin]=y;for(int&p:pos)p=mv[a][p];t[b]++;changed=true;
 }}return true;
}
// Enumerate all complete card namings. Unknown leading letters are decoded,
// then mapped to their proved first-letter class, independently of root().
int full(const vector<int>&q,const vector<int>&given,int x,int k){
 for(int y=0;y<N;y++)if(given[y]>=0&&given[y]!=q[y])return -1;
 int lead0=-1,lead1=-1;for(int b=0;b<B;b++){
  vector<int>pos;for(int v:q)pos.push_back(chart[v]);
  for(int t=mode?h:0;t<(int)ct[b].size();t++){
   int a=find(rs.begin(),rs.end(),pos[ct[b][t]])-rs.begin();if(a>=A)return -1;
   if(t>=h&&t-h<(int)cr[b].size()&&a!=cr[b][t-h])return -1;
   if(!mode&&t<h){int&v=t?lead1:lead0;if(b&&v!=a)return -1;v=a;}
   for(int&p:pos)p=mv[a][p];
  }
 }
 if(mode||!h)return x*A+k;
 int cls=x==0||lead0==(A-k)%A?0:1;
 return ((x*A+k)*2+cls)*(h==2?A:1)+(h==2?lead1:0);
}
int main(int argc,char**argv){
 bool brute=argc>1&&string(argv[1])=="brute";ios::sync_with_stdio(false);cin.tie(nullptr);
 double cap;int limit,en,arm,seed;
 while(cin>>N>>A>>B>>cap>>limit>>en>>arm>>seed>>h){
  mode=arm==0;vector<int>dom[4];for(auto&d:dom){int n;cin>>n;d.resize(n);for(int&v:d)cin>>v;}
  vector<int>given(N);for(int&v:given)cin>>v;ct.assign(B,{});cr.assign(B,{});
  for(int b=0;b<B;b++){int n,c;cin>>n>>c;ct[b].resize(n);cr[b].resize(c);for(int&v:ct[b])cin>>v;for(int&v:cr[b])cin>>v;}
  if(!cin)return 2;auto start=chrono::steady_clock::now();set<int>live;uint64_t words=0,keys=0;bool stop=false;
  for(int x:dom[0])for(int k:dom[1]){
   if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stop=true;goto done;}geometry(x,k);
   if(brute){vector<int>q(N);iota(q.begin(),q.end(),0);do{int id=full(q,given,x,k);if(id>=0){live.insert(id);keys++;}}while(next_permutation(q.begin(),q.end()));}
   vector<int>first=mode||!h?vector<int>{-1}:x==0?vector<int>{0}:vector<int>{(A-k)%A,(A-k)%A==0?1:0};
   for(int cls=0;cls<(int)first.size();cls++)for(int second=0;second<(!mode&&h==2?A:1);second++){
    int id=mode||!h?x*A+k:((x*A+k)*2+cls)*(h==2?A:1)+second;
    if(!brute&&root(given,first[cls],second))live.insert(id);words++;
   }
  }
 done:
  cout<<"{\"status\":\""<<(stop?"UNRESOLVED":"ROOT_CENSUS")<<"\",\"words\":"<<words<<",\"complete_keys\":"<<keys<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"survivor_ids\":[";
  bool comma=false;for(int id:live){cout<<(comma?",":"")<<id;comma=true;}cout<<"]}"<<endl;
 }
}
