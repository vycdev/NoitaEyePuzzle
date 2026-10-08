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
struct Case{int n,b,m,total;vector<vector<int>> bodies;};
Case read_case(const string&p){ifstream f(p);Case x;f>>x.n>>x.b>>x.m;x.bodies.resize(x.b);x.total=0;for(auto&v:x.bodies){int len;f>>len;v.resize(len);x.total+=len;for(int&z:v)f>>z;}return x;}
struct Eval{int overflow=0,support=0;double score=0;vector<int>hist;};
Eval evaluate(const Case&x,const vector<int>&deck,int k){Eval e;e.hist.assign(x.n,0);for(auto&body:x.bodies){int d[128],p[128];for(int i=0;i<x.n;i++){d[i]=deck[i];p[d[i]]=i;}for(int c:body){int r=p[c];e.hist[r]++;if(r<k){for(int j=r;j<k;j++){d[j]=d[j+1];p[d[j]]=j;}d[k]=c;p[c]=k;}else if(r>k){for(int j=r;j>k;j--){d[j]=d[j-1];p[d[j]]=j;}d[k]=c;p[c]=k;}}}vector<int>counts=e.hist;sort(counts.begin(),counts.end(),greater<int>());int top=0;for(int i=0;i<x.m&&i<x.n;i++)top+=counts[i];e.overflow=x.total-top;for(int v:e.hist)e.support+=(v>0);e.score=e.overflow+0.01*e.support;return e;}
bool replay(const Case&x,const vector<int>&deck,int k){for(auto&body:x.bodies){vector<int>d=deck,rs;for(int c:body){auto it=find(d.begin(),d.end(),c);if(it==d.end())return false;int r=int(it-d.begin());rs.push_back(r);d.erase(it);d.insert(d.begin()+k,c);}vector<int>e=deck;for(size_t i=0;i<rs.size();i++){int r=rs[i];if(e[r]!=body[i])return false;int z=e[r];e.erase(e.begin()+r);e.insert(e.begin()+k,z);}}return true;}
int main(int argc,char**argv){if(argc<4)return 2;Case x=read_case(argv[1]);int seed=stoi(argv[2]),iters=stoi(argv[3]);mt19937 rng(seed);uniform_real_distribution<double>U(0,1);vector<int>cur(x.n);iota(cur.begin(),cur.end(),0);shuffle(cur.begin(),cur.end(),rng);int k=rng()%x.n;Eval ev=evaluate(x,cur,k),best=ev;vector<int>bestdeck=cur;int bestk=k,accepted=0;
for(int t=0;t<iters;t++){vector<int>cand=cur;int ck=k;if(rng()%5==0)ck=rng()%x.n;else{int a=rng()%x.n,b=rng()%x.n;swap(cand[a],cand[b]);}Eval ce=evaluate(x,cand,ck);double temp=1.0+18.0*(1.0-double(t%5000)/5000.0);if(ce.score<=ev.score||U(rng)<exp((ev.score-ce.score)/temp)){cur.swap(cand);k=ck;ev=std::move(ce);accepted++;}if(ev.score<best.score){best=ev;bestdeck=cur;bestk=k;}}
cout<<"{\"support\":"<<best.support<<",\"m\":"<<x.m<<",\"fit\":"<<(best.support<=x.m?"true":"false")<<",\"overflow_events\":"<<best.overflow<<",\"objective\":"<<best.score<<",\"k\":"<<bestk<<",\"histogram\":[";for(int i=0;i<x.n;i++){if(i)cout<<",";cout<<best.hist[i];}cout<<"],\"deck\":[";for(int i=0;i<x.n;i++){if(i)cout<<",";cout<<bestdeck[i];}cout<<"],\"literal_replay\":"<<(replay(x,bestdeck,bestk)?"true":"false")<<",\"iterations\":"<<iters<<",\"accepted\":"<<accepted<<"}\n";}

