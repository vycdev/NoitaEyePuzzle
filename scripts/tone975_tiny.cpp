// Exhaustive reduced-deck independent encryption vs clock-reader DFS.
#include <algorithm>
#include <chrono>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
vector<int> emit(vector<int>d,const vector<int>&r,const vector<int>&sw,const vector<int>&p){
 vector<int>c;for(int t=0;t<(int)p.size();t++){int s=p[t];for(int u=max(0,t-3);u<t;u++)s+=p[u]+1;c.push_back(d[r[s%r.size()]]);rotate(d.begin(),d.begin()+1,d.end());if(t>=3){auto old=d;for(int q=0;q<(int)d.size();q++)d[q]=old[sw[q]];}}return c;
}
int main(int argc,char**argv){if(argc!=2)return 2;ofstream out(argv[1]);mt19937 gen(975110001);out<<"{\"cases\":[";
 for(int ci=0;ci<20;ci++){
 int n=5+ci%2,a=2,len=5+ci%2;vector<vector<int>> banks;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(j-i>1&&!(i==0&&j==n-1)){banks.push_back({i,j});banks.push_back({j,i});}
 auto swapof=[&](vector<int>r){vector<int>sw(n),non;iota(sw.begin(),sw.end(),0);swap(sw[r[0]],sw[r[1]]);for(int q=0;q<n;q++)if(q!=r[0]&&q!=r[1])non.push_back(q);swap(sw[non[0]],sw[non[1]]);return sw;};
 vector<int>d(n),p(len),crib(len,-1);iota(d.begin(),d.end(),0);shuffle(d.begin(),d.end(),gen);auto trueR=banks[gen()%banks.size()];auto trueSw=swapof(trueR);for(int&v:p)v=gen()%a;auto c=emit(d,trueR,trueSw,p);
 for(int t=0;t<len;t++)if(t<ci%4)crib[t]=p[t];if(ci%5==4)c[len-1]=(c[len-1]+1)%n;
 uint64_t brute=0,dfs=0,tuples=0;
 for(auto r:banks){auto sw=swapof(r);iota(d.begin(),d.end(),0);
  do{for(int mask=0;mask<(1<<len);mask++){bool ok=true;for(int t=0;t<len;t++){p[t]=(mask>>t)&1;if(crib[t]>=0&&crib[t]!=p[t])ok=false;}tuples++;if(ok&&emit(d,r,sw,p)==c)brute++;}}while(next_permutation(d.begin(),d.end()));
  // Clock-only physical paths, MRV reader-index DFS, exact window equations,
  // injective card-label binding; unobserved labels completed by matching.
  vector<vector<int>>paths(len,vector<int>(a));iota(d.begin(),d.end(),0);
  for(int t=0;t<len;t++){for(int j=0;j<a;j++)paths[t][j]=d[r[j]];rotate(d.begin(),d.begin()+1,d.end());if(t>=3){auto old=d;for(int q=0;q<n;q++)d[q]=old[sw[q]];}}
  vector<int>at(n,-1),where(n,-1),ss(len,-1),pp(len,-1);vector<int>order;
  function<bool()> consistent=[&](){bool changed=true;while(changed){changed=false;for(int t=0;t<len;t++)if(ss[t]>=0&&pp[t]<0){bool ready=true;int h=min(3,t);for(int u=max(0,t-3);u<t;u++){if(pp[u]<0)ready=false;else h+=pp[u];}if(ready){pp[t]=(ss[t]-h)%a;if(pp[t]<0)pp[t]+=a;changed=true;}}}for(int t=0;t<len;t++)if(crib[t]>=0&&pp[t]>=0&&pp[t]!=crib[t])return false;return true;};
  function<void(int)> search=[&](int depth){if(depth==len){uint64_t ways=1;int free=count(at.begin(),at.end(),-1);for(int k=2;k<=free;k++)ways*=k;dfs+=ways;return;}
   int best=-1;vector<int> opts,bestopts;
   for(int t=0;t<len;t++)if(ss[t]<0){opts.clear();for(int j=0;j<a;j++){int q=paths[t][j];if((at[q]<0||at[q]==c[t])&&(where[c[t]]<0||where[c[t]]==q))opts.push_back(j);}if(best<0||opts.size()<bestopts.size()){best=t;bestopts=opts;}}
   for(int j:bestopts){int q=paths[best][j],oa=at[q],ow=where[c[best]];auto oldpp=pp;ss[best]=j;at[q]=c[best];where[c[best]]=q;if(consistent())search(depth+1);ss[best]=-1;pp=oldpp;at[q]=oa;where[c[best]]=ow;}
  };search(0);
 }
 if(brute!=dfs){cerr<<"FAILED "<<ci<<" "<<brute<<" "<<dfs<<"\n";return 3;}
 out<<(ci?",":"")<<"{\"case\":"<<ci<<",\"N\":"<<n<<",\"A\":2,\"length\":"<<len<<",\"all_key_text_tuples\":"<<tuples<<",\"brute\":"<<brute<<",\"clock_dfs\":"<<dfs<<"}";
 }
 out<<"],\"status\":\"PASS\",\"seed\":975110001}\n";
}
