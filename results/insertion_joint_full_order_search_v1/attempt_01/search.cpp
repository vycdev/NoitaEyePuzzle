#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct Case {int n,b,l,m; vector<vector<int>> bodies;};
Case read_case(const string&p){ifstream f(p);Case x;f>>x.n>>x.b>>x.l>>x.m;x.bodies.resize(x.b,vector<int>(x.l));for(auto&v:x.bodies)for(int&z:v)f>>z;return x;}
int support(const Case&x,const vector<int>&deck,int k){int pos[128];for(int i=0;i<x.n;i++)pos[deck[i]]=i;bool seen[128]={};int count=0;for(auto&body:x.bodies){int d[128];for(int i=0;i<x.n;i++)d[i]=deck[i];int p[128];for(int i=0;i<x.n;i++)p[d[i]]=i;for(int c:body){int r=p[c];if(!seen[r])seen[r]=true,count++;int lo=min(r,k),hi=max(r,k);if(r<k){for(int j=r;j<k;j++){d[j]=d[j+1];p[d[j]]=j;}d[k]=c;p[c]=k;}else if(r>k){for(int j=r;j>k;j--){d[j]=d[j-1];p[d[j]]=j;}d[k]=c;p[c]=k;}}}return count;}
bool replay(const Case&x,const vector<int>&deck,int k){for(auto&body:x.bodies){vector<int>d=deck;vector<int>ranks;for(int c:body){int r=find(d.begin(),d.end(),c)-d.begin();if(r>=x.n)return false;ranks.push_back(r);d.erase(d.begin()+r);d.insert(d.begin()+k,c);}vector<int>e=deck;for(size_t i=0;i<body.size();i++){int r=ranks[i];int c=e[r];if(c!=body[i])return false;e.erase(e.begin()+r);e.insert(e.begin()+k,c);}}return true;}
int main(int argc,char**argv){if(argc<4)return 2;auto x=read_case(argv[1]);int seed=stoi(argv[2]),iters=stoi(argv[3]);mt19937 rng(seed);uniform_real_distribution<double>U(0,1);vector<int>cur(x.n);iota(cur.begin(),cur.end(),0);shuffle(cur.begin(),cur.end(),rng);int k=1+rng()%(x.n-2);int val=support(x,cur,k);vector<int>best=cur;int bk=k,bv=val;int accepted=0;
for(int t=0;t<iters;t++){vector<int>cand=cur;int ck=k;if(rng()%5==0)ck=1+rng()%(x.n-2);else{int a=rng()%x.n,b=rng()%x.n;swap(cand[a],cand[b]);}int cv=support(x,cand,ck);double temp=0.35+2.2*(1.0-double(t%2500)/2500.0);if(cv<=val||U(rng)<exp(double(val-cv)/temp)){cur.swap(cand);k=ck;val=cv;accepted++;}if(val<bv){bv=val;best=cur;bk=k;} }
cout<<"{\"best_support\":"<<bv<<",\"m\":"<<x.m<<",\"found_fit\":"<<(bv<=x.m?"true":"false")<<",\"k\":"<<bk<<",\"deck\":[";for(int i=0;i<x.n;i++){if(i)cout<<",";cout<<best[i];}cout<<"],\"literal_replay\":"<<(replay(x,best,bk)?"true":"false")<<",\"iterations\":"<<iters<<",\"accepted\":"<<accepted<<"}\n";}
