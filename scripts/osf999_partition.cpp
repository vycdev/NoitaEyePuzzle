// Enumerate every maximal feasible predecessor class, with explicit caps.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <vector>
using namespace std;
struct Bits{uint64_t lo=0,hi=0;};
static Bits join(Bits a,Bits b){return{a.lo|b.lo,a.hi|b.hi};}
static int sizeb(Bits a){return __builtin_popcountll(a.lo)+__builtin_popcountll(a.hi);}
static bool subset(Bits a,Bits b){return !(a.lo&~b.lo)&&!(a.hi&~b.hi);}
extern "C" int classes999(const uint64_t* data,int A,const char* path,double cap,uint64_t maxgroups,uint64_t* stats){
 auto begin=chrono::steady_clock::now();vector<Bits>S(83);for(int i=0;i<83;i++)S[i]={data[2*i],data[2*i+1]};
 vector<int> nodes;for(int i=0;i<83;i++){if(sizeb(S[i])>A)return -1;if(!sizeb(S[i]))continue;bool dominated=false;for(int j=0;j<83;j++)if(i!=j&&subset(S[i],S[j])&&(!subset(S[j],S[i])||j<i)){dominated=true;break;}if(!dominated)nodes.push_back(i);}
 sort(nodes.begin(),nodes.end(),[&](int a,int b){return sizeb(S[a])>sizeb(S[b]);});FILE*f=fopen(path,"wb");if(!f)return -2;uint64_t visits=0,groups=0;bool stopped=false;
 function<void(int,Bits,Bits)>dfs=[&](int at,Bits labels,Bits members){
  if(stopped)return;visits++;if((visits&16383)==0&&(chrono::duration<double>(chrono::steady_clock::now()-begin).count()>cap||groups>=maxgroups)){stopped=true;return;}
  bool maximal=true;for(int i:nodes)if(!((i<64?members.lo>>(i):members.hi>>(i-64))&1)&&sizeb(join(labels,S[i]))<=A){maximal=false;break;}
  if(maximal){fwrite(&members,sizeof(Bits),1,f);groups++;return;}
  for(int j=at;j<(int)nodes.size();j++){int i=nodes[j];Bits u=join(labels,S[i]);if(sizeb(u)>A)continue;Bits m=members;if(i<64)m.lo|=uint64_t(1)<<i;else m.hi|=uint64_t(1)<<(i-64);dfs(j+1,u,m);}
 };
 dfs(0,{},{});fclose(f);stats[0]=visits;stats[1]=groups;stats[2]=nodes.size();stats[3]=stopped;for(int j=0;j<(int)nodes.size();j++)stats[4+j]=nodes[j];return stopped?0:1;
}
