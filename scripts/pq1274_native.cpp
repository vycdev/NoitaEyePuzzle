// POSTDIVTEXT1274: supplied-key Noita puzzle plants; no Eye input or decoder.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83,A=27,M=136;
const int lens[9]={98,102,117,101,136,123,118,119,113};
struct RNG {uint64_t s;uint64_t next(){uint64_t z=(s+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}uint64_t below(uint64_t n){assert(n);uint64_t t=-n%n,x;do{x=next();}while(x<t);return x%n;}template<class V>void shuffle(V&v){for(size_t i=v.size();i>1;--i)swap(v[i-1],v[below(i)]);}};
using Row=array<int,N>;using Text=array<array<int,M>,9>;using Moves=array<Row,A>;
struct Pair{int i,j,l;bool dedup;};
vector<Pair> pairs;
int opening(int i,int j){if(i<3)return j<3?24:2;if(i>=6)return 20;if((i==4||i>=6)&&(j==4||j>=6))return 9;return 5;}
void init(){for(int i=0;i<9;++i)for(int j=i+1;j<9;++j){int l=opening(i,j);bool du=(i==0&&j==3)||(i==3&&j==4)||(i==4&&j==6)||(i==6&&j==7)||(i==0&&j==1);pairs.push_back({i,j,l,du});}}
struct Node{int d;vector<vector<int>> ch;};
const vector<Node> nodes={{2,{{0,1,2},{3,4,5,6,7,8}}},{5,{{3},{4,6,7,8},{5}}},{9,{{4},{6,7,8}}},{20,{{6},{7},{8}}},{24,{{0},{1},{2}}}};
Text source(const vector<int>&corp,uint64_t seed,int model,int qoverride=-1){RNG r{seed};Text p;auto fresh=[&](){array<int,M>row;int k=r.below(corp.size()-M);copy_n(corp.begin()+k,M,row.begin());return row;};auto first=fresh();for(auto&v:p)v=first;
 for(const auto&node:nodes){auto parent=p[node.ch[0][0]];bool used[A]={};for(size_t ci=0;ci<node.ch.size();++ci){auto row=parent;if(model==0){auto suffix=fresh();copy(suffix.begin()+node.d,suffix.end(),row.begin()+node.d);}else if(ci){for(int t=node.d;t<M;++t){bool mutate=qoverride>=0?r.below(1000)<uint64_t(qoverride):r.below(8)<uint64_t(model);if(mutate){int a=r.below(A-1);row[t]=a+(a>=row[t]);}}}if(used[row[node.d]]){vector<int>avail;for(int a=0;a<A;++a)if(!used[a])avail.push_back(a);row[node.d]=avail[r.below(avail.size())];}used[row[node.d]]=true;for(int b:node.ch[ci])p[b]=row;}}
 return p;}
bool nodouble(const Row&u,int a){for(int b=0;b<A;++b)if(u[3*b]==3*a)return false;return true;}
void key(int law,uint64_t seed,Row&deck,Moves&U){RNG r{seed};uint64_t dp[N][3]={};dp[0][0]=1;for(int j=1;j<N;++j)for(int d=0;d<=2;++d)dp[j][d]=dp[j-1][d]+(d?j*dp[j-1][d-1]:0);
 for(int a=0;a<A;++a){Row t;do{iota(t.begin(),t.end(),0);if(law==0){r.shuffle(t);U[a]=t;}else if(a){if(law==1){int d=r.below(dp[N-1][0]+dp[N-1][2])<dp[N-1][0]?0:2;vector<pair<int,int>>tape;for(int j=N-1;j>0;--j){if(d&&r.below(dp[j][d])<uint64_t(j)*dp[j-1][d-1]){tape.push_back({int(r.below(j)),j});--d;}}assert(d==0);for(auto it=tape.rbegin();it!=tape.rend();++it)swap(t[it->first],t[it->second]);}else{int s=law==2?4:8;vector<int>all(N);iota(all.begin(),all.end(),0);for(int j=0;j<s;++j)swap(all[j],all[j+r.below(N-j)]);vector<int>sites(all.begin(),all.begin()+s);sort(sites.begin(),sites.end());auto image=sites;bool ok;do{r.shuffle(image);ok=true;for(int j=0;j<s;++j)if(sites[j]==image[j])ok=false;}while(!ok);for(int j=0;j<s;++j)t[sites[j]]=image[j];}for(int j=0;j<N;++j)U[a][j]=(t[j]+1)%N;}else for(int j=0;j<N;++j)U[a][j]=(j+1)%N;}while(!nodouble(U[a],a));}
 iota(deck.begin(),deck.end(),0);r.shuffle(deck);}
Text encode(const Text&p,const Row&deck,const Moves&u){Text c{};for(int b=0;b<9;++b){Row d=deck,tmp;for(int t=0;t<lens[b];++t){int a=p[b][t];c[b][t]=d[3*a];for(int s=0;s<N;++s)tmp[s]=d[u[a][s]];d=tmp;}}return c;}
array<uint16_t,6> stats(const Text&c,const Text&p){array<uint16_t,6>s{};for(auto v:pairs)for(int t=v.l;t<v.l+16;++t){bool eq=c[v.i][t]==c[v.j][t],same=p[v.i][t]==p[v.j][t];s[1]+=eq;s[4]+=same;if(v.dedup){s[0]+=eq;s[3]+=same;if(!(v.i==0&&v.j==1)){s[2]+=eq;s[5]+=same;}}}return s;}
template<class V>void vectorjson(ostream&o,const V&v){o<<'[';bool comma=false;for(auto x:v){if(comma)o<<',';comma=true;o<<x;}o<<']';}
void textjson(ostream&o,const Text&p){o<<'[';for(int b=0;b<9;++b){if(b)o<<',';o<<'[';for(int t=0;t<lens[b];++t){if(t)o<<',';o<<p[b][t];}o<<']';}o<<']';}
void sample(const string&name,uint64_t ss,uint64_t ks,int law,const Text&p,const Row&d,const Moves&u,const Text&c){ofstream o(name);o<<"{\"source_seed\":"<<ss<<",\"key_seed\":"<<ks<<",\"law\":"<<law<<",\"plaintext\":";textjson(o,p);o<<",\"deck\":";vectorjson(o,d);o<<",\"moves\":[";for(int a=0;a<A;++a){if(a)o<<',';vectorjson(o,u[a]);}o<<"],\"ciphertext\":";textjson(o,c);o<<",\"statistics\":";vectorjson(o,stats(c,p));o<<"}\n";}
int main(int argc,char**argv){init();if(argc==3&&string(argv[1])=="check"){ifstream f(argv[2]);int n;f>>n;for(int k=0;k<n;++k){Text p{},c{};Row d;Moves u;for(int b=0;b<9;++b)for(int t=0;t<lens[b];++t)f>>p[b][t];for(int&v:d)f>>v;for(auto&row:u)for(int&v:row)f>>v;for(int b=0;b<9;++b)for(int t=0;t<lens[b];++t)f>>c[b][t];assert(encode(p,d,u)==c);}cout<<"{\"passed\":true,\"plants\":"<<n<<"}\n";return 0;}
 if(argc==5&&string(argv[1])=="stateless"){ifstream f(argv[2]);vector<int>corp[2];int v,book=0;while(f>>v){if(v<0)book=1;else corp[book].push_back(v);}ofstream o(argv[3]);int count=stoi(argv[4]);o<<"[";for(int q=0;q<=1000;q+=25){uint64_t sum=0;for(int k=0;k<count;++k){auto p=source(corp[k%2],1274990000000ULL+uint64_t(q)*1000000+k,1,q);sum+=stats(p,p)[0];}if(q)o<<',';o<<"{\"q\":"<<q/1000.0<<",\"mean_primary\":"<<double(sum)/count<<",\"N\":"<<count<<"}";}o<<"]\n";return 0;}
 assert(argc==9);string corpfile=argv[1],prefix=argv[2];int law=stoi(argv[3]),lang=stoi(argv[4]),model=stoi(argv[5]),phase=stoi(argv[6]),count=stoi(argv[7]),start=stoi(argv[8]);ifstream f(corpfile);vector<int>corp[2];int v,book=0;while(f>>v){if(v<0)book=1;else corp[book].push_back(v);}assert(corp[0].size()>M+1&&corp[1].size()>M+1);ofstream binary(prefix+".bin",ios::binary);uint64_t eq[36][M]={},same[36][M]={},letters[36][M]={};array<uint64_t,3>curve[M]={};
 for(int k=start;k<start+count;++k){uint64_t ss=1274000000000ULL+uint64_t(phase)*10000000000ULL+uint64_t(lang)*1000000000ULL+uint64_t(model)*100000000ULL+k,ks=ss+uint64_t(law+1)*1000000000000ULL;Text p=source(corp[k%2],ss,model);Row deck;Moves u;key(law,ks,deck,u);auto c=encode(p,deck,u);auto s=stats(c,p);binary.write(reinterpret_cast<const char*>(s.data()),sizeof(s));
  for(int z=0;z<36;++z){auto a=pairs[z];for(int t=a.l;t<min(lens[a.i],lens[a.j]);++t){bool e=c[a.i][t]==c[a.j][t],h=p[a.i][t]==p[a.j][t];eq[z][t]+=e;same[z][t]+=e&&h;letters[z][t]+=h;if(a.dedup){curve[t-a.l][0]+=e;if(!(a.i==0&&a.j==1))curve[t-a.l][2]+=e;}curve[t-a.l][1]+=e;}}
  if(k==start)sample(prefix+"_sample.json",ss,ks,law,p,deck,u,c);
 }
 ofstream o(prefix+"_aggregate.json");o<<"{\"N\":"<<count<<",\"pairs\":[";for(int z=0;z<36;++z){if(z)o<<',';o<<"{\"agree\":";vectorjson(o,eq[z]);o<<",\"same_agree\":";vectorjson(o,same[z]);o<<",\"letters\":";vectorjson(o,letters[z]);o<<'}';}o<<"],\"curve\":[";for(int d=0;d<M;++d){if(d)o<<',';vectorjson(o,curve[d]);}o<<"]}\n";
}
