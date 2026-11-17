// Step 1384 puzzle-only physical leaf adapter. The inherited evaluator source
// is outside this task's read allowlist. Full legal leaves are replayed against
// the saved executable before use; this adapter is never a language selector.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <numeric>
#include <vector>
#include <pthread.h>
using namespace std;
int n,a,m;
vector<int> rs,lookup;
vector<vector<int>> ct,crib;
vector<double> lp;
struct Key{vector<int> q;vector<vector<int>> t;};
struct Eval{double score=0,lm=0;int valid=0,known=0;vector<vector<int>> text;};
vector<vector<int>> direct(const vector<vector<int>>& text,const Key& k){
 vector<vector<int>> out;
 for(const auto& body:text){vector<int> deck=k.q,row;
  for(int x:body){row.push_back(deck[rs[x]]);auto old=deck;
   for(int r=0;r<n;++r)deck[r]=old[(k.t[x][r]+1)%n];}
  out.push_back(row);
 }return out;
}
Eval evaluate(const Key& k,bool){
 Eval e;
 for(size_t b=0;b<ct.size();++b){vector<int> deck=k.q,row;
  for(size_t t=0;t<ct[b].size();++t){
   int p=find(deck.begin(),deck.end(),ct[b][t])-deck.begin();
   int x=p<n?lookup[p]:-1;if(x>=0)++e.valid;else x=0;
   if(crib[b][t]>=0&&crib[b][t]==x)++e.known;
   row.push_back(x);int order=min(4,int(t)+1),off=0,power=27,code=0;
   for(int j=1;j<order;++j){off+=power;power*=27;}
   for(int j=int(t)-order+1;j<=int(t);++j)code=27*code+row[j];
   e.lm+=lp[off+code];auto old=deck;
   for(int r=0;r<n;++r)deck[r]=old[(k.t[x][r]+1)%n];
  }e.text.push_back(row);
 }e.score=e.lm+20*e.known;return e;
}
