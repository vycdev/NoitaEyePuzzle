// Independent TC2 puzzle data and literal certificate primitives.
#pragma once
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Action { int u=0,v=0,w=0,z=0; bool id()const{return v==0;} };
struct Problem {int n,a,B;double cap;uint64_t seed;bool disabled,all;vector<int>q;vector<vector<int>>pt,ct;vector<Action>fixed;vector<bool>isfixed;};
Problem load(const char*path){ifstream f(path);Problem p;int d,e;f>>p.n>>p.a>>p.B>>p.cap>>p.seed>>d>>e;p.disabled=d;p.all=e;p.q.resize(p.n);for(int&v:p.q)f>>v;p.pt.resize(p.B);p.ct.resize(p.B);for(int b=0;b<p.B;b++){int l;f>>l;p.pt[b].resize(l);p.ct[b].resize(l);for(int&v:p.pt[b])f>>v;for(int&v:p.ct[b])f>>v;}p.fixed.resize(p.a);p.isfixed.assign(p.a,false);p.isfixed[0]=true;int k;f>>k;for(int i=0;i<k;i++){int x;Action t;f>>x>>t.u>>t.v>>t.w>>t.z;p.fixed[x]=t;p.isfixed[x]=true;}if(!f)throw runtime_error("bad input");return p;}
vector<int> readers(const Problem&p){vector<int>r(p.a);for(int x=0;x<p.a;x++)r[x]=(p.n==83&&p.a==27)?3*x:p.n*x/p.a;return r;}
int image(const Action&t,int i){if(t.id())return i;if(i==t.w)i=t.z;else if(i==t.z)i=t.w;if(i==t.u)i=t.v;else if(i==t.v)i=t.u;return i;}
bool legal(const Problem&p,const Action&t,int x){if(x==0&&!t.id())return false;if(!t.id()&&!(0<=t.u&&t.u<t.v&&t.v<t.z&&0<=t.w&&t.w<t.z&&t.z<p.n))return false;if(p.disabled)return true;int target=(p.n==83&&p.a==27)?3*x:p.n*x/p.a;if(p.n==83&&p.a==27){if(t.id())return true;for(int s:{t.u,t.v,t.w,t.z})if(s%3==0&&s<=78&&(image(t,s)+1)%p.n==target)return false;return true;}for(int y=0;y<p.a;y++){int s=p.n*y/p.a;if((image(t,s)+1)%p.n==target)return false;}return true;}
vector<Action> universe(const Problem&p){vector<Action>v(1);for(int b=1;b<p.n;b++)for(int d=b+1;d<p.n;d++)for(int a=0;a<b;a++)for(int c=0;c<d;c++)v.push_back(Action{a,b,c,d});return v;}
void change(array<int,83>&deck,int h,const Action&t,int n){if(!t.id()){swap(deck[(h+t.u)%n],deck[(h+t.v)%n]);swap(deck[(h+t.w)%n],deck[(h+t.z)%n]);}}
struct Key {vector<Action>T;vector<int>q;vector<vector<int>>pt;};
bool check(const Problem&p,const vector<Action>&T,const vector<int>&q,Key&key){auto r=readers(p);if((int)T.size()!=p.a)return false;for(int x=0;x<p.a;x++)if(!legal(p,T[x],x))return false;vector<int>chk=q;sort(chk.begin(),chk.end());for(int i=0;i<p.n;i++)if(chk[i]!=i)return false;vector<vector<int>>pt(p.B);for(int b=0;b<p.B;b++){array<int,83>deck{};iota(deck.begin(),deck.end(),0);int h=0;for(int j=0;j<(int)p.ct[b].size();j++){int card=q[p.ct[b][j]],x=-1;for(int y=0;y<p.a;y++)if(deck[(h+r[y])%p.n]==card)x=y;if(x<0||(p.pt[b][j]>=0&&p.pt[b][j]!=x))return false;pt[b].push_back(x);h=(h+1)%p.n;change(deck,h,T[x],p.n);}}key={T,q,pt};return true;}
void jsonInts(ostream&o,const vector<int>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';o<<v[i];}o<<']';}
void jsonKey(ostream&o,const Key&k){o<<"{\"tapes\":[";for(size_t x=0;x<k.T.size();x++){if(x)o<<',';auto t=k.T[x];if(t.id())o<<"[]";else o<<"[["<<t.u<<','<<t.v<<"],["<<t.w<<','<<t.z<<"]]";}o<<"],\"q\":";jsonInts(o,k.q);o<<",\"plaintext\":[";for(size_t b=0;b<k.pt.size();b++){if(b)o<<',';jsonInts(o,k.pt[b]);}o<<"]}";}
bool obviousFault(const Problem&p){for(int b=0;b<p.B;b++){if(!p.disabled)for(size_t j=1;j<p.ct[b].size();j++)if(p.ct[b][j]==p.ct[b][j-1])return true;for(int c=0;c<b;c++){if(!p.pt[b].empty()&&!p.pt[c].empty()&&p.pt[b][0]>=0&&p.pt[c][0]>=0&&p.pt[b][0]==p.pt[c][0]&&p.ct[b][0]!=p.ct[c][0])return true;}}return false;}
