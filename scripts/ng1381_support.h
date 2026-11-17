// Self-contained certificate adapter, reconstructed solely from the allowed
// frozen solver interface and validated against its saved and native outputs.
#include <algorithm>
#include <vector>
#include <numeric>
#include <pthread.h>
using namespace std;
int n,a,m;vector<int>rs,lookup;vector<vector<int>>ct,crib;vector<double>lp;
struct Key{vector<int>q;vector<vector<int>>t;};
struct Eval{double score=0,lm=0;int valid=0,known=0;vector<vector<int>>text;};
double letterlp(const vector<int>&body,int x){int order=min(4,int(body.size())+1),off=0,p=27,code=0;for(int k=1;k<order;++k){off+=p;p*=27;}for(int k=int(body.size())-order+1;k<int(body.size());++k)code=code*27+body[k];return lp[off+code*27+x];}
Eval evaluate(const Key&k,bool){Eval e;for(int b=0;b<m;++b){auto deck=k.q;vector<int>body;for(size_t t=0;t<ct[b].size();++t){int pos=int(find(deck.begin(),deck.end(),ct[b][t])-deck.begin());int x=lookup[pos];if(x<0)throw runtime_error("certificate reader miss");++e.valid;if(crib[b][t]==x){++e.known;e.score+=20;}double ll=letterlp(body,x);e.lm+=ll;e.score+=ll;body.push_back(x);auto old=deck;for(int r=0;r<n;++r)deck[r]=old[(k.t[x][r]+1)%n];}e.text.push_back(body);}return e;}
vector<vector<int>>direct(const vector<vector<int>>&text,const Key&k){vector<vector<int>>out;for(const auto&row:text){auto deck=k.q;vector<int>body;for(int x:row){body.push_back(deck[rs[x]]);auto old=deck;for(int r=0;r<n;++r)deck[r]=old[(k.t[x][r]+1)%n];}out.push_back(body);}return out;}
