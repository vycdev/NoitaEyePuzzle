// Complete effective-key search on a single synthetic packet, one worker.
// Input format: n a number-of-bodies, then each length followed by cards.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int n,a,B,mode; vector<vector<int>> ct; vector<int>S,R; vector<array<int,2>> pairs;
vector<vector<vector<int>>> opts; vector<int> picked,flat; long long nodes=0, leaves=0;
ofstream fout; chrono::steady_clock::time_point start; double cap;
struct Limit{};
void emit(){
 ++leaves; for(int x:flat)fout<<x; fout<<' ';
 for(int x:S)fout<<x; fout<<' ';for(int x:R)fout<<x;fout<<' ';
 for(int j=0;j<a;j++)fout<<char('A'+opts[j][picked[j]][n]); fout<<'\n';
}
void search(int b,int t,vector<int> state){
 if((++nodes & 65535)==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap)throw Limit{};
 if(b==B){
  int j=0;while(j<a && picked[j]>=0)++j;
  if(j==a){emit();return;}
  for(int k=0;k<(int)opts[j].size();++k){picked[j]=k; search(b,t,state);}picked[j]=-1;return;
 }
 if(t==(int)ct[b].size()) {vector<int> reset(n);iota(reset.begin(),reset.end(),0);search(b+1,0,reset);return;}
 int site=-1;
 if(mode==0){for(int x=0;x<n;x++)if(state[x]==ct[b][t]){site=x;break;}}
 else site=state[ct[b][t]]; // inverse positions maintained directly
 auto it=find(R.begin(),R.end(),site);if(it==R.end())return;int j=it-R.begin();
 flat.push_back(j);
 auto step=[&](int k){const auto& u=opts[j][k];vector<int> next(n);
  if(mode==0)for(int x=0;x<n;x++)next[x]=state[u[x]];
  else for(int x=0;x<n;x++)next[state[x]]=0; // overwritten below
  if(mode==1){vector<int> inv(n);for(int x=0;x<n;x++)inv[u[x]]=x;for(int card=0;card<n;card++)next[card]=inv[state[card]];}
  search(b,t+1,next);
 };
 if(picked[j]>=0)step(picked[j]);else {for(int k=0;k<(int)opts[j].size();k++){picked[j]=k;step(k);}picked[j]=-1;}
 flat.pop_back();
}
void enumerator(){
 S.resize(n);iota(S.begin(),S.end(),0);R.resize(a);
 do{
  vector<int> select(n);iota(select.begin(),select.end(),0);
  do{
   copy(select.begin(),select.begin()+a,R.begin());
   if(find(R.begin(),R.end(),ct[0][0])==R.end())continue;
   // Iterating permutations of n gives every ordered R (n-a)! times; only
   // admit increasing unused suffix, without sorting or restricting R.
   if(!is_sorted(select.begin()+a,select.end()))continue;
   opts.assign(a,{});vector<vector<int>> opair(a);
   for(int j=0;j<a;j++)for(int k=0;k<(int)pairs.size();k++){
    auto u=S;swap(u[pairs[k][0]],u[pairs[k][1]]);
    bool ok=true;for(int r:R)if(u[r]==R[j])ok=false;
    if(ok){opts[j].push_back(u);opair[j].push_back(k);}
   }
   if(any_of(opts.begin(),opts.end(),[](auto&v){return v.empty();}))continue;
   // translate each local option index to global pair index at output
   picked.assign(a,-1); vector<int> state(n);iota(state.begin(),state.end(),0);
   // output requires global indices: keep explicit mapping alongside options.
   // Instead append indices encoded in each vector after n values.
   for(int j=0;j<a;j++)for(int k=0;k<(int)opts[j].size();k++)opts[j][k].push_back(opair[j][k]);
   search(0,0,state);
  }while(next_permutation(select.begin(),select.end()));
 }while(next_permutation(S.begin(),S.end()));
}
int main(int argc,char**argv){
 if(argc!=5)return 2;mode=atoi(argv[1]);cap=atof(argv[4]); ifstream f(argv[2]);f>>n>>a>>B;ct.resize(B);
 for(auto&b:ct){int len;f>>len;b.resize(len);for(int&x:b)f>>x;}
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)pairs.push_back({i,j});
 fout.open(argv[3]);start=chrono::steady_clock::now();bool complete=true;
 try{enumerator();}catch(Limit&){complete=false;}
 fout.close();cerr<<"{\"complete\":"<<(complete?"true":"false")<<",\"nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}"<<endl;
 return complete?0:3;
}
