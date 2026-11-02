// Unsubmitted independent replay. This file imports only the sealed 949 model.
// Explicit integer packet input, never a repository Eye/input path.
#include "engrt949_enum.cpp"
#include <iostream>
#include <fstream>
#include <string>
#include <chrono>
using label949=array<int,3>;
static uint64_t choose949(int n,int k){uint64_t z=1;for(int i=1;i<=k;i++)z=z*(n-k+i)/i;return z;}
static uint64_t words949(int A,const array<int,6>&route){int d=0;for(int i=1;i<6;i++)d+=route[i-1]>route[i];return choose949(A-d+5,6);}
static vector<label949> labels949_impl(int A,const int*ct,uint64_t&work){
 vector<label949> labels;array<int,6> q={0,1,2,3,4,5};int r=0;bool reader[83]={};for(int a=0;a<A;a++)reader[83*a/A]=true;work=0;
 do{
  for(int m=1;m<83;m++)for(int o=0;o<83;o++){
   // Literal physical initial positions. No production affine inverses or labels.
   int positions[83],at=0;for(int c:q)for(int p=c;p<83;p+=6)positions[(m*p+o)%83]=at++;
   bool valid=true;for(int b=0;b<9&&valid;b++)for(int t=0;t<4;t++)if(!reader[(positions[ct[offsets[b]+t]]+83-t)%83]){valid=false;break;}
   if(valid){labels.push_back({r,m,o});work+=words949(A,q);}
  }
  r++;
 }while(next_permutation(q.begin(),q.end()));return labels;
}
extern "C" uint64_t labels949(int A,const int*ct,int*out,uint64_t*work){uint64_t count;auto labels=labels949_impl(A,ct,count);*work=count;for(size_t i=0;i<labels.size();i++)copy(labels[i].begin(),labels[i].end(),out+3*i);return labels.size();}
#ifndef ENGRT949_LIBRARY
static int route949(const int*w){int q[6]={0,1,2,3,4,5};sort(q,q+6,[&](int i,int j){return pair<int,int>{w[i],i}<pair<int,int>{w[j],j};});int r=0;const int fact[6]={120,24,6,2,1,1};for(int i=0;i<6;i++){int less=0;for(int j=i+1;j<6;j++)less+=q[j]<q[i];r+=less*fact[i];}return r;}
int main(int argc,char**argv){
 if(argc!=6){cerr<<"usage: engrt949_replay A rule_index explicit_packet_ints output_prefix key_cap(0=complete)\n";return 2;}
 int A=stoi(argv[1]),rule=stoi(argv[2]);if((A!=27&&A!=30)||rule<0||rule>5)return 2;
 int ct[1027];ifstream input(argv[3]);for(int &c:ct)if(!(input>>c)||c<0||c>=83)return 2;int extra;if(input>>extra)return 2;
 string output=argv[4];uint64_t cap=stoull(argv[5]);ofstream hits(output+".hits.jsonl"),profiles(output+".profiles.jsonl");if(!hits||!profiles)return 2;
 uint64_t nominal=0,tested=0,legal=0;auto labels=labels949_impl(A,ct,nominal);vector<pair<int,int>> byroute[720];for(auto l:labels)byroute[l[0]].push_back({l[1],l[2]});bool capped=false;int key[8],plain[1027],depths[9];
 function<array<int,9>(int)> visit=[&](int d){
  array<int,9> longest{};
  if(d<6){for(int x=0;x<A&&!capped;x++){key[d]=x;auto dd=visit(d+1);for(int b=0;b<9;b++)longest[b]=max(longest[b],dd[b]);}}
  else{for(auto mo:byroute[route949(key)]){
   if(cap&&tested==cap){capped=true;break;}key[6]=mo.first;key[7]=mo.second;bool ok=decode949(A,rule,ct,key,plain,depths);tested++;
   for(int b=0;b<9;b++)longest[b]=max(longest[b],depths[b]);
   profiles<<"[8,[";for(int j=0;j<8;j++)profiles<<(j?",":"")<<key[j];profiles<<"],[";for(int b=0;b<9;b++)profiles<<(b?",":"")<<depths[b];profiles<<"]]\n";
   if(ok){legal++;hits<<"{\"key\":[";for(int j=0;j<8;j++)hits<<(j?",":"")<<key[j];hits<<"],\"plaintext\":[";for(int j=0;j<1027;j++)hits<<(j?",":"")<<plain[j];hits<<"]}\n";}
  }}
  profiles<<"["<<d<<",[";for(int j=0;j<d;j++)profiles<<(j?",":"")<<key[j];profiles<<"],[";for(int b=0;b<9;b++)profiles<<(b?",":"")<<longest[b];profiles<<"]]\n";return longest;
 };
 visit(0);cout<<"{\"label\":\""<<(capped?"INCOMPLETE":"COMPLETE")<<"\",\"labels\":"<<labels.size()<<",\"expected_keys\":"<<nominal<<",\"tested_keys\":"<<tested<<",\"legal\":"<<legal<<"}\n";
 return !capped&&tested!=nominal?3:0;
}
#endif
