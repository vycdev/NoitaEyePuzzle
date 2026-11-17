// Self-contained physical evaluator for the synthetic L1249 card puzzle.
// Search priority uses the frozen S table in mc1383_refill.cpp.
#pragma once
#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <vector>
#ifdef __APPLE__
#include <pthread/qos.h>
#endif
using namespace std;
static int n,a,m;
static vector<int> rs,lookup;
static vector<vector<int>> ct,crib;
static vector<double> lp;
struct Key{vector<int>q;vector<vector<int>>t;};
struct Eval{double score=0,lm=0;int valid=0,known=0;vector<vector<int>>text;};
static double letterlp(const vector<int>& body,int x){
 int order=min(4,int(body.size())+1),off=0,z=27,code=0;
 for(int k=1;k<order;++k){off+=z;z*=27;}
 for(int k=int(body.size())-order+1;k<int(body.size());++k)code=code*27+body[k];
 return lp[off+code*27+x];
}
static vector<vector<int>> direct(const vector<vector<int>>& text,const Key& k){
 vector<vector<int>> out;
 for(const auto& body:text){auto deck=k.q;vector<int> row;
  for(int x:body){row.push_back(deck[rs[x]]);vector<int> next(n);
   for(int r=0;r<n;++r)next[r]=deck[(k.t[x][r]+1)%n];deck.swap(next);}
  out.push_back(row);
 }return out;
}
static Eval evaluate(const Key& k,bool){
 Eval e;
 for(size_t b=0;b<ct.size();++b){auto deck=k.q;vector<int> body;
  for(size_t t=0;t<ct[b].size();++t){auto it=find(deck.begin(),deck.end(),ct[b][t]);int pos=it-deck.begin();int x=pos<n?lookup[pos]:-1;
   if(x<0)return e;
   ++e.valid;e.known+=crib[b][t]>=0&&crib[b][t]==x;
   if(crib[b][t]<0)e.lm+=letterlp(body,x);
   body.push_back(x);vector<int> next(n);for(int r=0;r<n;++r)next[r]=deck[(k.t[x][r]+1)%n];deck.swap(next);
  }e.text.push_back(body);
 }e.score=e.lm;return e;
}
