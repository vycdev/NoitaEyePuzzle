// Independent direct Cartesian key enumeration. No producer search or pruning.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
int main(int argc,char **argv){
 if(argc!=3)return 2;
 ifstream in(argv[1]);ofstream out(argv[2]);int n;in>>n;array<array<int,11>,9> ct{};for(auto &b:ct)for(int &v:b)in>>v;
 uint64_t bases=0,tuples=0,leaves=0;
 for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)for(int z=y+1;z<n;z++){
  array<int,3> r{x,y,z};if(find(r.begin(),r.end(),ct[0][0])==r.end())continue;
  vector<pair<int,int>> pairs;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)pairs.emplace_back(i,j);
  vector<int> s(n);iota(s.begin(),s.end(),0);
  do {
   ++bases;array<vector<int>,3> allowed;
   for(int k=0;k<(int)pairs.size();k++){
    auto [i,j]=pairs[k];auto u=s;swap(u[i],u[j]);
    for(int t=0;t<3;t++){bool legal=true;for(int q:r)if(u[q]==r[t])legal=false;if(legal)allowed[t].push_back(k);}
   }
   for(int p:allowed[0])for(int q:allowed[1])for(int h:allowed[2]){
    ++tuples;array<int,3> idx{p,q,h};array<vector<int>,3> u{s,s,s};
    for(int t=0;t<3;t++){auto [i,j]=pairs[idx[t]];swap(u[t][i],u[t][j]);}
    string text;bool valid=true;
    for(auto &body:ct){vector<int>d(n);iota(d.begin(),d.end(),0);
     for(int face:body){int t=0;while(t<3&&d[r[t]]!=face)t++;if(t==3){valid=false;break;}text+=char('0'+t);auto old=d;for(int i=0;i<n;i++)d[i]=old[u[t][i]];}
     if(!valid)break;
    }
    if(!valid)continue;
    int map[3]={-1,-1,-1},next=0;for(char &c:text){int v=c-'0';if(map[v]<0)map[v]=next++;c=char('0'+map[v]);}
    ++leaves;out<<text<<'\t';for(int v:s)out<<v;out<<'\t'<<x<<y<<z<<'\t';for(int t=0;t<3;t++){auto [i,j]=pairs[idx[t]];out<<i<<j;}out<<'\n';
   }
  }while(next_permutation(s.begin(),s.end()));
 }
 cerr<<"{\"bases\":"<<bases<<",\"legal_tuples\":"<<tuples<<",\"leaves\":"<<leaves<<"}\n";
}
