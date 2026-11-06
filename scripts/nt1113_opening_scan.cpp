// Exhaustive corpus-window pair scan for the fixed49 opening equality mask.
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
int main(){int nm;cin>>nm;vector<array<array<int,83>,2>> us(nm);for(auto&u:us)for(auto&v:u)for(int&x:v)cin>>x;string s;cin>>s;map<string,vector<int>>groups;for(int p=0;p+136<int(s.size());p++)if(p==0||s[p-1]=='_')groups[s.substr(p,24)].push_back(p);vector<long long>tested(nm);vector<array<int,4>>matches;
for(auto&kv:groups){auto&ps=kv.second;bool next[27]={};for(int p:ps)next[s[p+24]=='_'?26:s[p+24]-'a']=true;if(count(next,next+27,true)<3)continue;
 for(int mi=0;mi<nm;mi++){vector<array<int,49>>cipher(ps.size());for(int j=0;j<int(ps.size());j++){array<int,83>d;for(int z=0;z<83;z++)d[z]=z;for(int t=0;t<49;t++){int r=s[ps[j]+t]=='_'?26:s[ps[j]+t]-'a';cipher[j][t]=d[r];auto old=d;for(int z=0;z<83;z++)d[z]=old[us[mi][r%2][z]];}}
 for(int i=0;i<int(ps.size());i++)for(int j=i+1;j<int(ps.size());j++){if(s[ps[i]+24]==s[ps[j]+24])continue;tested[mi]++;bool good=true;for(int t=24;t<49;t++){bool need=(t>=28&&t<32)||t>=36;if((cipher[i][t]==cipher[j][t])!=need){good=false;break;}}if(good)matches.push_back({mi,ps[i],ps[j],int(ps.size())});}}}
 cout<<"{\"tested\":[";for(int i=0;i<nm;i++){if(i)cout<<',';cout<<tested[i];}cout<<"],\"matches\":[";for(int i=0;i<int(matches.size());i++){if(i)cout<<',';cout<<'['<<matches[i][0]<<','<<matches[i][1]<<','<<matches[i][2]<<','<<matches[i][3]<<']';}cout<<"]}\n";}
