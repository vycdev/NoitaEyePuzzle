// Complete finite SD_TRIPLE puzzle recipe: mixed-factoradic initial deck,
// emitted card first, source-letter controlled triple/block actions second.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
static int perms[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
struct State{int card[27][3],order[27],head=0,K;};
State reset(uint64_t rank,int K){State s;s.K=K;
 if(K>=10){for(int j=0;j<K;j++){s.order[j]=j;int digit=rank%6;rank/=6;for(int x=0;x<3;x++)s.card[j][x]=3*j+perms[digit][x];}return s;}
 int digits[27];for(int j=0;j<K;j++){digits[j]=rank%6;rank/=6;}
 vector<int> pool(K);iota(pool.begin(),pool.end(),0);uint64_t fact[28];fact[0]=1;for(int i=1;i<=K;i++)fact[i]=i>20?UINT64_MAX:fact[i-1]*i;
 for(int j=0;j<K;j++){uint64_t f=fact[K-j-1];int d=rank/f;rank%=f;int block=pool[d];pool.erase(pool.begin()+d);s.order[j]=j;for(int x=0;x<3;x++)s.card[j][x]=3*block+perms[digits[j]][x];}return s;}
int readsite(const State&s,int a,int A){if(a>=A-2)return 3*s.K+(a-(A-2));return s.card[s.order[(s.head+a/3)%s.K]][a%3];}
void move(State&s,int a){int *p=s.card[s.order[s.head]];switch(a%4){case 0:{int x=p[0];p[0]=p[1];p[1]=p[2];p[2]=x;break;}case 1:swap(p[0],p[1]);break;case 2:s.head=(s.head+1)%s.K;break;case 3:swap(s.order[s.head],s.order[(s.head+1)%s.K]);}}
int main(int argc,char**argv){int K=argc>1?atoi(argv[1]):27,A=argc>2?atoi(argv[2]):27;uint64_t domain=argc>3?stoull(argv[3]):16777216;int fault=argc>4?atoi(argv[4]):0;uint64_t supplied=argc>5?stoull(argv[5]):UINT64_MAX;
 int B;cin>>B;vector<vector<int>>cipher(B);for(auto&row:cipher){int n;cin>>n;row.resize(n);for(int&x:row)cin>>x;}
 vector<int> flat;for(auto &row:cipher)flat.resize(flat.size()+row.size());
 uint64_t legal=0;bool same=true;vector<vector<int>>first;uint64_t firstkey=0;vector<pair<uint64_t,vector<vector<int>>>>small;
 uint64_t begin=supplied==UINT64_MAX?0:supplied,end=supplied==UINT64_MAX?domain:supplied+1;
 for(uint64_t key=begin;key<end;key++){State initial=reset(key,K),s=initial;vector<vector<int>>plain;bool ok=true;int written=0;
  for(int b=0;b<B&&ok;b++){if(!fault||fault!=2||b==0)s=initial;int n=cipher[b].size()-(fault==3?1:0);
   for(int t=0;t<n;t++){int y=cipher[b][t],a=-1;if(fault==1){for(int x=0;x<A;x++){State z=s;move(z,x);if(readsite(z,x,A)==y){a=x;s=z;break;}}}
    else{for(int x=0;x<A;x++)if(readsite(s,x,A)==y){a=x;break;}if(a>=0)move(s,a);}
    if(a<0){ok=false;break;}flat[written++]=a;
   }
  }
  if(ok){int cursor=0;for(auto &row:cipher){int len=row.size()-(fault==3?1:0);plain.emplace_back(flat.begin()+cursor,flat.begin()+cursor+len);cursor+=len;}if(!legal){first=plain;firstkey=key;}else same&=plain==first;legal++;if(domain<=100000)small.push_back({key,plain});}
 }
 cout<<"{\"status\":\"COMPLETE\",\"visits\":"<<(end-begin)<<",\"legal_keys\":"<<legal<<",\"unique_plaintext\":"<<(same?"true":"false")<<",\"first_key\":"<<firstkey<<",\"text\":";
 auto emit=[](const vector<vector<int>>&p){cout<<"[";for(size_t i=0;i<p.size();i++){if(i)cout<<",";cout<<"[";for(size_t j=0;j<p[i].size();j++){if(j)cout<<",";cout<<p[i][j];}cout<<"]";}cout<<"]";};emit(first);cout<<",\"witnesses\":[";
 for(size_t k=0;k<small.size();k++){if(k)cout<<",";cout<<"{\"key\":"<<small[k].first<<",\"text\":";emit(small[k].second);cout<<"}";}cout<<"]}\n";
}
