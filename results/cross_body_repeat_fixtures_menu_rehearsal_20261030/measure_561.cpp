#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
struct Window {int i,j,a,b,n,s;};
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);cout<<setprecision(17);
 const int o[]={24,24,24,5,9,5,20,20,20}; int z;
 while(cin>>z){vector<vector<int>> b(9);for(auto &v:b){int n;cin>>n;v.resize(n);for(int &x:v)cin>>x;}
 vector<Window>w;long long crossopp=0,sameopp=0;
 for(int i=0;i<9;i++)for(int j=i;j<9;j++)for(int d=(i==j?1:1-(int)b[i].size());d<(int)b[j].size();d++){
 int lo=max(o[i]+1,o[j]+1-d),hi=min((int)b[i].size(),(int)b[j].size()-d);if(hi-lo<24)continue;(i==j?sameopp:crossopp)+=hi-lo;
 int last=-1;for(int a=lo;a<hi;a++){array<int,83> f,g;f.fill(-1);g.fill(-1);int t=a,k=0,e=0;
 while(t<hi){int x=b[i][t],y=b[j][t+d];if((f[x]>=0&&f[x]!=y)||(g[y]>=0&&g[y]!=x))break;if(f[x]<0)k++;f[x]=y;g[y]=x;e+=(x==y);t++;}
 int n=t-a;if(t!=last&&n>=24&&n-k>=3&&e*4<=n)w.push_back({i,j,a,a+d,n,n-k});last=t;
 }}
 vector<int> cs,ss;vector<vector<bool>> mask(6,vector<bool>(1027));int off[9]={0};for(int i=1;i<9;i++)off[i]=off[i-1]+b[i-1].size();
 for(auto h:w){int score=h.n*h.s;if(h.i==h.j){ss.push_back(score);continue;}cs.push_back(score);bool take[]={score>=97,score>=300,h.n>=32&&score>=97,h.n>=40,h.n<32,true};for(int q=0;q<6;q++)if(take[q])for(int x=0;x<h.n;x++){mask[q][off[h.i]+h.a+x]=true;mask[q][off[h.j]+h.b+x]=true;}}
 sort(cs.rbegin(),cs.rend());sort(ss.rbegin(),ss.rend());auto top=[](vector<int>&v,int n){return accumulate(v.begin(),v.begin()+min(n,(int)v.size()),0.0);};int m[6];for(int q=0;q<6;q++)m[q]=count(mask[q].begin(),mask[q].end(),true);
 cout<<m[0]<<' '<<m[1]<<' '<<m[2]<<' '<<top(cs,1)<<' '<<top(cs,8)<<' '<<top(cs,8)-(double)crossopp/sameopp*top(ss,8)<<' '<<(double)m[3]/max(1,m[5])<<' '<<m[3]-.5*m[4]<<' '<<top(ss,8)<<' '<<(double)crossopp/sameopp<<'\n';
 }}
