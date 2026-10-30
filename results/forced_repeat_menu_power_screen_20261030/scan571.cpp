#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
#include <iomanip>
using namespace std;
int main(){cout<<setprecision(17);int dummy;const int cut[9]={25,25,25,6,10,6,21,21,21};while(cin>>dummy){vector<vector<int>> a(9);int off[9],sum=0;for(int i=0;i<9;i++){int n;cin>>n;off[i]=sum;sum+=n;a[i].resize(n);for(auto &v:a[i])cin>>v;}
vector<int> cross,same;vector<vector<char>> cover(7,vector<char>(sum));long long co=0,so=0;
for(int i=0;i<9;i++)for(int j=i;j<9;j++)for(int shift=(i==j?1:1-(int)a[i].size());shift<(int)a[j].size();shift++){
 int lo=max(cut[i],cut[j]-shift),hi=min((int)a[i].size(),(int)a[j].size()-shift);if(hi-lo<24)continue;(i==j?so:co)+=hi-lo;int last=-1;
 for(int start=lo;start<hi;start++){int forward[83],reverse[83];fill_n(forward,83,-1);fill_n(reverse,83,-1);int end=start,distinct=0,equal=0;for(;end<hi;end++){int x=a[i][end],y=a[j][end+shift];if((forward[x]!=-1&&forward[x]!=y)||(reverse[y]!=-1&&reverse[y]!=x))break;if(forward[x]==-1)distinct++;forward[x]=y;reverse[y]=x;equal+=x==y;}int len=end-start,str=len-distinct;if(end!=last&&len>=24&&str>=3&&equal*4<=len){int score=len*str;if(i==j)same.push_back(score);else {cross.push_back(score);bool flags[7]={score>=97,score>=300,len>=32&&score>=97,len>=40,len<32,true,len>=32};for(int q=0;q<7;q++)if(flags[q])for(int k=0;k<len;k++){cover[q][off[i]+start+k]=1;cover[q][off[j]+start+shift+k]=1;}}}last=end;}}
sort(cross.rbegin(),cross.rend());sort(same.rbegin(),same.rend());auto top=[](const vector<int>&v,int k){return accumulate(v.begin(),v.begin()+min(k,(int)v.size()),0.0);};int m[7];for(int q=0;q<7;q++)m[q]=count(cover[q].begin(),cover[q].end(),1);double ratio=(double)co/so;cout<<m[0]<<' '<<m[1]<<' '<<m[2]<<' '<<top(cross,1)<<' '<<top(cross,8)<<' '<<top(cross,8)-ratio*top(same,8)<<' '<<(double)m[3]/max(1,m[5])<<' '<<m[3]-.5*m[4]<<' '<<top(same,8)<<' '<<ratio<<' '<<m[6]<<'\n';}}
