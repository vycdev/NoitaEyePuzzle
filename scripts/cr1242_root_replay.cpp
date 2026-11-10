// Scalar finite inverse-name consistency replay. Historical atlas tables are
// data; equality partitions come from the two independently recorded sets.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Bits=__uint128_t;
constexpr int G=83;
Bits ALL=(Bits(1)<<G)-1;
int first(Bits x){uint64_t lo=(uint64_t)x;return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(x>>64));}
int pop(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
struct Pair{int g,h;array<Bits,G>allowed;vector<array<int,2>>support;};
bool aug(int g,const array<Bits,G>&dom,array<int,G>&owner,array<bool,G>&seen){
 Bits d=dom[g];while(d){int x=first(d);d&=d-1;if(seen[x])continue;seen[x]=true;
 if(owner[x]<0||aug(owner[x],dom,owner,seen)){owner[x]=g;return true;}}return false;
}
struct Result{bool rejects;string reason;int left=-1,right=-1,g=-1,h=-1,steps=0;};
Result check(const vector<array<int,G>>&letter,const vector<int>&ct,const vector<int>&classes,const array<int,G>&fixed){
 array<Bits,G>dom;dom.fill(ALL);
 for(int g=0;g<G;g++)if(fixed[g]>=0)dom[g]=Bits(1)<<fixed[g];
 int n=ct.size();map<int,int>representative;vector<array<int,2>>edges;
 for(int t=0;t<n;t++){
  Bits allowed=0;for(int x=0;x<G;x++)if(letter[t][x]>=0)allowed|=Bits(1)<<x;
  dom[ct[t]]&=allowed;
  if(!dom[ct[t]])return {true,"EMPTY_IMAGE",t,-1,ct[t]};
  if(representative.count(classes[t]))edges.push_back({representative[classes[t]],t});else representative[classes[t]]=t;
 }
 map<pair<int,int>,Pair>constraints;
 for(auto edge:edges){
  int u=edge[0],v=edge[1],g=ct[u],h=ct[v];
  if(g==h){
   Bits same=0;for(int x=0;x<G;x++)if(letter[u][x]>=0&&letter[u][x]==letter[v][x])same|=Bits(1)<<x;
   dom[g]&=same;if(!dom[g])return {true,"SELF_EQUALITY",u,v,g,g};continue;
  }
  if(g>h){swap(g,h);swap(u,v);}
  auto key=make_pair(g,h);
  if(!constraints.count(key)){Pair p;p.g=g;p.h=h;p.allowed.fill(ALL);constraints.emplace(key,p);}
  auto&p=constraints.at(key);p.support.push_back({u,v});
  for(int x=0;x<G;x++){
   Bits allowed=0;if(letter[u][x]>=0)for(int y=0;y<G;y++)if(x!=y&&letter[u][x]==letter[v][y])allowed|=Bits(1)<<y;
   p.allowed[x]&=allowed;
  }
  bool any=false;for(auto row:p.allowed)any=any||row;
  if(!any)return {true,"PAIR_INTERSECTION",u,v,g,h};
 }
 bool changed=true;int steps=0;
 while(changed){
  changed=false;
  for(auto&item:constraints){
   auto&p=item.second;Bits ng=0,nh=0,d=dom[p.g];
   while(d){int x=first(d);d&=d-1;Bits supported=p.allowed[x]&dom[p.h];if(supported){ng|=Bits(1)<<x;nh|=supported;}}
   ++steps;
   if(!ng||!nh)return {true,"ARC_EMPTY",p.support[0][0],p.support[0][1],p.g,p.h,steps};
   if(ng!=dom[p.g]||nh!=dom[p.h]){dom[p.g]=ng;dom[p.h]=nh;changed=true;}
  }
 }
 array<int,G>owner,order;owner.fill(-1);iota(order.begin(),order.end(),0);
 sort(order.begin(),order.end(),[&](int a,int b){return pop(dom[a])<pop(dom[b]);});
 for(int g:order){array<bool,G>seen{};if(!aug(g,dom,owner,seen))return {true,"HALL",-1,-1,g,-1,steps};}
 return {false,"SURVIVES",-1,-1,-1,-1,steps};
}
int main(int argc,char**argv){
 if(argc!=3)return 2;
 ifstream f(argv[1]);int magic,n,np,ns;f>>magic>>n>>np>>ns;if(magic!=1243||n>2000||ns>4)return 3;
 array<int,G>fixed;for(int&v:fixed)f>>v;
 vector<vector<int>>classes(ns,vector<int>(n)),cts(np,vector<int>(n));
 for(auto&row:classes)for(int&v:row)f>>v;
 vector<array<int,G>>maps(n);for(auto&row:maps)for(int&v:row)f>>v;
 for(auto&row:cts)for(int&v:row)f>>v;
 if(!f)return 4;
 ofstream o(argv[2]);o<<"{\"rows\":[";bool comma=false;
 for(int p=0;p<np;p++)for(int s=0;s<ns;s++){
  auto r=check(maps,cts[p],classes[s],fixed);if(comma)o<<',';comma=true;
  o<<"{\"packet\":"<<p<<",\"skeleton\":"<<s<<",\"rejects\":"<<(r.rejects?"true":"false")<<",\"reason\":\""<<r.reason<<"\",\"left\":"<<r.left<<",\"right\":"<<r.right<<",\"glyphs\":["<<r.g<<','<<r.h<<"],\"steps\":"<<r.steps<<'}';
 }
 o<<"]}\n";
 return 0;
}
