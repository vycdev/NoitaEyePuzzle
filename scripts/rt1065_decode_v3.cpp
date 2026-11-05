// Exact SD_TRIPLE puzzle census by disjoint domains of paid reset digits.
// No language score or guessed plaintext. Initial block permutation is identity
// for every full-size rank<2^24<6^27; all within-triple permutations are paid.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
static int perm[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
struct State{int order[27],inside[27][3],head=0;unsigned mask[27];uint64_t minimum=0;};
static int K,A,fault;static uint64_t domain,power6[28],nodes=0,legal=0,classes=0,selected=UINT64_MAX;static vector<int>ct,pt,lens;static vector<bool>beginbody;static vector<vector<int>> first;static bool uniqueText=true;static vector<pair<uint64_t,vector<vector<int>>>>witness;
void resetPositions(State&s){s.head=0;for(int j=0;j<K;j++){s.order[j]=j;for(int x=0;x<3;x++)s.inside[j][x]=x;}}
void turn(State&s,int a){int *p=s.inside[s.order[s.head]];switch(a%4){case 0:{int x=p[0];p[0]=p[1];p[1]=p[2];p[2]=x;break;}case 1:swap(p[0],p[1]);break;case 2:s.head=(s.head+1)%K;break;case 3:swap(s.order[s.head],s.order[(s.head+1)%K]);}}
bool observe(State&s,int a,int y){if(a>=A-2)return y==3*K+a-(A-2);if(y<0||y>=3*K)return false;int b=s.order[(s.head+a/3)%K];if(y/3!=b)return false;int slot=s.inside[b][a%3];unsigned mask=0;for(int d=0;d<6;d++)if((s.mask[b]>>d&1)&&perm[d][slot]==y%3)mask|=1u<<d;if(!mask)return false;
 int old=__builtin_ctz(s.mask[b]),now=__builtin_ctz(mask);s.mask[b]=mask;s.minimum+=uint64_t(now-old)*power6[b];return s.minimum<domain;}
uint64_t countKeys(const State&s){int digit[27];uint64_t r=domain-1;for(int j=0;j<K;j++){digit[j]=r%6;r/=6;}uint64_t tight=1,loose=0;
 for(int j=K-1;j>=0;j--){uint64_t nt=0,nl=0;for(int d=0;d<6;d++)if(s.mask[j]>>d&1){nl+=loose;if(d<digit[j])nl+=tight;else if(d==digit[j])nt+=tight;}tight=nt;loose=nl;}return tight+loose;}
vector<vector<int>> text(){vector<vector<int>>out;int p=0;for(int n:lens){out.emplace_back(pt.begin()+p,pt.begin()+p+n);p+=n;}return out;}
void enumerate(const State&s,int j,uint64_t rank,const vector<vector<int>>&plain){if(j==K){if(rank<domain)witness.push_back({rank,plain});return;}for(int d=0;d<6;d++)if(s.mask[j]>>d&1){if(d&&power6[j]>domain)continue;uint64_t next=rank+d*power6[j];if(next<domain)enumerate(s,j+1,next,plain);}}
void finish(const State&s){uint64_t n=countKeys(s);if(!n)return;auto plain=text();if(legal&&plain!=first)uniqueText=false;if(!legal||s.minimum<selected){selected=s.minimum;first=plain;}legal+=n;classes++;if(domain<=100000)enumerate(s,0,0,plain);}
void search(int t,State s){nodes++;
 while(t<(int)ct.size()){
  if(beginbody[t]&&(fault!=2||t==0))resetPositions(s);
  vector<pair<int,State>>choices;for(int a=0;a<A;a++){State next=s;if(fault==1)turn(next,a);if(observe(next,a,ct[t])){if(fault!=1)turn(next,a);choices.push_back({a,next});}}
  if(choices.empty())return;
  if(choices.size()==1){pt[t]=choices[0].first;s=choices[0].second;t++;continue;}
  for(auto &c:choices){pt[t]=c.first;search(t+1,c.second);}return;
 }finish(s);
}
int main(int argc,char**argv){K=argc>1?atoi(argv[1]):27;A=argc>2?atoi(argv[2]):27;domain=argc>3?stoull(argv[3]):16777216;fault=argc>4?atoi(argv[4]):0;uint64_t supplied=argc>5?stoull(argv[5]):UINT64_MAX;
 int B;cin>>B;for(int b=0;b<B;b++){int n;cin>>n;vector<int>row(n);for(int &x:row)cin>>x;if(fault==3)n--;lens.push_back(n);for(int t=0;t<n;t++){ct.push_back(row[t]);beginbody.push_back(t==0);}}
 pt.resize(ct.size());power6[0]=1;for(int j=1;j<=K;j++)power6[j]=power6[j-1]>UINT64_MAX/6?UINT64_MAX:6*power6[j-1];
 State initial;uint64_t rank=supplied;for(int j=0;j<K;j++){if(supplied!=UINT64_MAX){initial.mask[j]=1u<<(rank%6);rank/=6;}else{initial.mask[j]=0;for(int d=0;d<6;d++)if(!d||(power6[j]<domain&&uint64_t(d)*power6[j]<domain))initial.mask[j]|=1u<<d;}}
 if(supplied!=UINT64_MAX)initial.minimum=supplied;resetPositions(initial);search(0,initial);sort(witness.begin(),witness.end(),[](auto&a,auto&b){return a.first<b.first;});
 cout<<"{\"status\":\"COMPLETE\",\"visits\":"<<(supplied==UINT64_MAX?domain:1)<<",\"nominal_keys_covered\":"<<(supplied==UINT64_MAX?domain:1)<<",\"explicit_key_loop\":false,\"search_nodes\":"<<nodes<<",\"plaintext_classes\":"<<classes<<",\"legal_keys\":"<<legal<<",\"unique_plaintext\":"<<(uniqueText?"true":"false")<<",\"first_key\":"<<(selected==UINT64_MAX?0:selected)<<",\"text\":";
 auto emit=[](const vector<vector<int>>&p){cout<<"[";for(size_t i=0;i<p.size();i++){if(i)cout<<",";cout<<"[";for(size_t j=0;j<p[i].size();j++){if(j)cout<<",";cout<<p[i][j];}cout<<"]";}cout<<"]";};emit(first);cout<<",\"witnesses\":[";for(size_t i=0;i<witness.size();i++){if(i)cout<<",";cout<<"{\"key\":"<<witness[i].first<<",\"text\":";emit(witness[i].second);cout<<"}";}cout<<"]}\n";
}
