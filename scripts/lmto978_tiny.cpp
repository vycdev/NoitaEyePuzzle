// Exhaustive reduced-deck independent encryption vs clock-reader DFS.
#include <algorithm>
#include <chrono>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <set>
#include <string>
using namespace std;
vector<int> emit(vector<int>d,const vector<int>&r,const vector<int>&sw,const vector<int>&p){
 vector<int>c;for(int t=0;t<(int)p.size();t++){int s=p[t];for(int u=max(0,t-3);u<t;u++)s+=p[u]+1;c.push_back(d[r[s%r.size()]]);rotate(d.begin(),d.begin()+1,d.end());if(t>=3){auto old=d;for(int q=0;q<(int)d.size();q++)d[q]=old[sw[q]];}}return c;
}
int main(int argc,char**argv){if(argc!=3)return 2;
 vector<vector<float>> lm(6);ifstream model(argv[2],ios::binary);uint32_t maxk;model.read((char*)&maxk,4);if(maxk!=5)return 4;
 int nn=1;for(int k=1;k<=5;k++){nn*=27;lm[k].resize(nn);model.read((char*)lm[k].data(),nn*4);}if(!model)return 5;ofstream out(argv[1]);mt19937 gen(975110001);out<<"{\"cases\":[";
 for(int ci=0;ci<20;ci++){
 int n=5+ci%2,a=2,len=5+ci%2;vector<vector<int>> banks;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(j-i>1&&!(i==0&&j==n-1)){banks.push_back({i,j});banks.push_back({j,i});}
 auto swapof=[&](vector<int>r){vector<int>sw(n),non;iota(sw.begin(),sw.end(),0);swap(sw[r[0]],sw[r[1]]);for(int q=0;q<n;q++)if(q!=r[0]&&q!=r[1])non.push_back(q);swap(sw[non[0]],sw[non[1]]);return sw;};
 vector<int>d(n),p(len),crib(len,-1);iota(d.begin(),d.end(),0);shuffle(d.begin(),d.end(),gen);auto trueR=banks[gen()%banks.size()];auto trueSw=swapof(trueR);for(int&v:p)v=gen()%a;auto c=emit(d,trueR,trueSw,p);
 for(int t=0;t<len;t++)if(t<ci%4)crib[t]=p[t];if(ci%5==4)c[len-1]=(c[len-1]+1)%n;
 uint64_t brute=0,dfs=0,tuples=0;set<string> bruteSet,dfsSet;
 auto keytext=[&](const vector<int>&r,const vector<int>&d,const vector<int>&p){string z;for(auto row:{r,d,p}){for(int v:row)z+=char('A'+v);z+='|';}return z;};
 for(auto r:banks){auto sw=swapof(r);iota(d.begin(),d.end(),0);
  do{for(int mask=0;mask<(1<<len);mask++){bool ok=true;for(int t=0;t<len;t++){p[t]=(mask>>t)&1;if(crib[t]>=0&&crib[t]!=p[t])ok=false;}tuples++;if(ok&&emit(d,r,sw,p)==c){brute++;bruteSet.insert(keytext(r,d,p));}}}while(next_permutation(d.begin(),d.end()));
  // Clock-only physical paths, MRV reader-index DFS, exact window equations,
  // injective card-label binding; unobserved labels completed by matching.
  vector<vector<int>>paths(len,vector<int>(a));iota(d.begin(),d.end(),0);
  for(int t=0;t<len;t++){for(int j=0;j<a;j++)paths[t][j]=d[r[j]];rotate(d.begin(),d.begin()+1,d.end());if(t>=3){auto old=d;for(int q=0;q<n;q++)d[q]=old[sw[q]];}}
  vector<int>at(n,-1),where(n,-1),ss(len,-1),pp(len,-1);vector<int>order;
  function<bool()> consistent=[&](){bool changed=true;while(changed){changed=false;for(int t=0;t<len;t++)if(ss[t]>=0&&pp[t]<0){bool ready=true;int h=min(3,t);for(int u=max(0,t-3);u<t;u++){if(pp[u]<0)ready=false;else h+=pp[u];}if(ready){pp[t]=(ss[t]-h)%a;if(pp[t]<0)pp[t]+=a;changed=true;}}}for(int t=0;t<len;t++)if(crib[t]>=0&&pp[t]>=0&&pp[t]!=crib[t])return false;return true;};
  function<void(int)> search=[&](int depth){if(depth==len){uint64_t ways=1;int free=count(at.begin(),at.end(),-1);for(int k=2;k<=free;k++)ways*=k;dfs+=ways;
 vector<int> freepos,freecards;for(int q=0;q<n;q++)if(at[q]<0)freepos.push_back(q);
 for(int q=0;q<n;q++)if(where[q]<0)freecards.push_back(q);
 do{auto deck=at;for(int q=0;q<(int)freepos.size();q++)deck[freepos[q]]=freecards[q];dfsSet.insert(keytext(r,deck,pp));}while(next_permutation(freecards.begin(),freecards.end()));
 return;}
   int best=-1;vector<int> opts,bestopts;
   for(int t=0;t<len;t++)if(ss[t]<0){opts.clear();for(int j=0;j<a;j++){int q=paths[t][j];if((at[q]<0||at[q]==c[t])&&(where[c[t]]<0||where[c[t]]==q))opts.push_back(j);}if(best<0||opts.size()<bestopts.size()){best=t;bestopts=opts;}}
   // The frozen A27 model orders the reduced reader candidates without deletion.
   auto rankscore=[&](int j){int h=min(3,best);bool ready=true;
    for(int u=max(0,best-3);u<best;u++){if(pp[u]<0)ready=false;else h+=pp[u];}
    int letter=ready?(j-h)%a:j;if(letter<0)letter+=a;double score=0;
    for(int order:{4,5}){vector<int> hist;for(int u=best-1;u>=0&&(int)hist.size()<order-1;u--){if(pp[u]<0)break;hist.push_back(pp[u]);}
     int ix=0;for(auto it=hist.rbegin();it!=hist.rend();it++)ix=27*ix+*it;ix=27*ix+letter;score+=lm[hist.size()+1][ix];}
    return score;
   };
   stable_sort(bestopts.begin(),bestopts.end(),[&](int x,int y){return rankscore(x)>rankscore(y);});
   for(int j:bestopts){int q=paths[best][j],oa=at[q],ow=where[c[best]];auto oldpp=pp;ss[best]=j;at[q]=c[best];where[c[best]]=q;if(consistent())search(depth+1);ss[best]=-1;pp=oldpp;at[q]=oa;where[c[best]]=ow;}
  };search(0);
 }
 if(brute!=dfs||bruteSet!=dfsSet){cerr<<"FAILED "<<ci<<" "<<brute<<" "<<dfs<<"\n";return 3;}
 auto sethash=[&](const set<string>&ss){uint64_t h=1469598103934665603ULL;for(auto z:ss)for(unsigned char c:z){h^=c;h*=1099511628211ULL;}return h;};
 out<<(ci?",":"")<<"{\"case\":"<<ci<<",\"N\":"<<n<<",\"A\":2,\"length\":"<<len<<",\"all_key_text_tuples\":"<<tuples<<",\"brute\":"<<brute<<",\"clock_dfs\":"<<dfs<<",\"brute_set\":"<<bruteSet.size()<<",\"dfs_set\":"<<dfsSet.size()<<",\"brute_set_hash\":\""<<sethash(bruteSet)<<"\",\"dfs_set_hash\":\""<<sethash(dfsSet)<<"\"}";
 }
 out<<"],\"status\":\"PASS\",\"seed\":975110001}\n";
}
