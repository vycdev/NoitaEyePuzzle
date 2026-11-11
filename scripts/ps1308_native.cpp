// PDSHAPE1308: supplied-key Noita puzzle plants; no Eye input or decoder.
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
 for(int a=0;a<A;++a){Row t;do{iota(t.begin(),t.end(),0);if(law==0){r.shuffle(t);U[a]=t;}else if(a){if(law==1){int d=r.below(dp[N-1][0]+dp[N-1][2])<dp[N-1][0]?0:2;vector<pair<int,int>>tape;for(int j=N-1;j>0;--j){if(d&&r.below(dp[j][d])<uint64_t(j)*dp[j-1][d-1]){tape.push_back({int(r.below(j)),j});--d;}}assert(d==0);for(auto it=tape.rbegin();it!=tape.rend();++it)swap(t[it->first],t[it->second]);}else{int s=law==2?4:law==3?8:16;vector<int>all(N);iota(all.begin(),all.end(),0);for(int j=0;j<s;++j)swap(all[j],all[j+r.below(N-j)]);vector<int>sites(all.begin(),all.begin()+s);sort(sites.begin(),sites.end());auto image=sites;bool ok;do{r.shuffle(image);ok=true;for(int j=0;j<s;++j)if(sites[j]==image[j])ok=false;}while(!ok);for(int j=0;j<s;++j)t[sites[j]]=image[j];}for(int j=0;j<N;++j)U[a][j]=(t[j]+1)%N;}else for(int j=0;j<N;++j)U[a][j]=(j+1)%N;}while(!nodouble(U[a],a));}
 iota(deck.begin(),deck.end(),0);r.shuffle(deck);}
Text encode(const Text&p,const Row&deck,const Moves&u){Text c{};for(int b=0;b<9;++b){Row d=deck,tmp;for(int t=0;t<lens[b];++t){int a=p[b][t];c[b][t]=d[3*a];for(int s=0;s<N;++s)tmp[s]=d[u[a][s]];d=tmp;}}return c;}
array<uint16_t,6> stats(const Text&c,const Text&p){array<uint16_t,6>s{};for(auto v:pairs)for(int t=v.l;t<v.l+16;++t){bool eq=c[v.i][t]==c[v.j][t],same=p[v.i][t]==p[v.j][t];s[1]+=eq;s[4]+=same;if(v.dedup){s[0]+=eq;s[3]+=same;if(!(v.i==0&&v.j==1)){s[2]+=eq;s[5]+=same;}}}return s;}
template<class V>void vectorjson(ostream&o,const V&v){o<<'[';bool comma=false;for(auto x:v){if(comma)o<<',';comma=true;o<<x;}o<<']';}
void textjson(ostream&o,const Text&p){o<<'[';for(int b=0;b<9;++b){if(b)o<<',';o<<'[';for(int t=0;t<lens[b];++t){if(t)o<<',';o<<p[b][t];}o<<']';}o<<']';}
void sample(const string&name,uint64_t ss,uint64_t ks,int law,const Text&p,const Row&d,const Moves&u,const Text&c){ofstream o(name);o<<"{\"source_seed\":"<<ss<<",\"key_seed\":"<<ks<<",\"law\":"<<law<<",\"plaintext\":";textjson(o,p);o<<",\"deck\":";vectorjson(o,d);o<<",\"moves\":[";for(int a=0;a<A;++a){if(a)o<<',';vectorjson(o,u[a]);}o<<"],\"ciphertext\":";textjson(o,c);o<<",\"statistics\":";vectorjson(o,stats(c,p));o<<"}\n";}

constexpr int B=16;
vector<vector<int>> projection; vector<int> edits; int cls[9][M],anchor[9][M];
pair<int,int> cell(int k){for(int b=0;b<9;++b){if(k<lens[b])return {b,k};k-=lens[b];}assert(false);return {0,0};}
void geometry(const string&file){ifstream f(file);int ng;f>>ng;for(int g=0;g<ng;++g){int n;f>>n;vector<int>v(n);for(int&x:v)f>>x;projection.push_back(v);}int ne;f>>ne;edits.resize(ne);for(int&x:edits)f>>x;for(int b=0;b<9;++b)for(int t=0;t<lens[b];++t)f>>cls[b][t]>>anchor[b][t];assert(f.good());}

Text block_source(const vector<int>&corp,uint64_t seed,int model){
 RNG r{seed};Text p;auto fresh=[&](){array<int,M>row;int k=r.below(corp.size()-M);copy_n(corp.begin()+k,M,row.begin());return row;};auto first=fresh();for(auto&v:p)v=first;
 bool shift=model>=200;int code=model-(shift?200:100),fi=code/3,ei=code%3;
 for(const auto&node:nodes){auto parent=p[node.ch[0][0]];bool used[A]={};
  for(size_t ci=0;ci<node.ch.size();++ci){auto row=parent;
   if(ci){int f=fi<3?(2<<fi):1;if(fi>=3){int mean=fi==3?4:8;while(f<32&&r.below(mean)!=0)++f;}int delta=shift?1+r.below(3):0;auto field=fresh();auto suffix=fresh();int begin=node.d+f+delta,end=min(M,begin+48);
    for(int t=node.d;t<min(M,begin);++t){int a=field[t];if(a==parent[t]){a=r.below(A-1);a+=a>=parent[t];}row[t]=a;}
    for(int t=begin;t<end;++t){row[t]=parent[t-delta];if(r.below(8)<uint64_t(ei)){int a=r.below(A-1);row[t]=a+(a>=row[t]);}}
    for(int t=end;t<M;++t)row[t]=suffix[t];
   }
   if(used[row[node.d]]){vector<int>avail;for(int a=0;a<A;++a)if(!used[a])avail.push_back(a);row[node.d]=avail[r.below(avail.size())];}used[row[node.d]]=true;for(int b:node.ch[ci])p[b]=row;
  }
 }
 return p;
}
Text packet_source(const vector<int>&corp,uint64_t seed,int model){auto p=model<100?source(corp,seed,model):block_source(corp,seed,model);auto original=p;for(auto&v:projection){auto [i,t]=cell(v[0]);int a=original[i][t];for(int k:v){auto [j,u]=cell(k);p[j][u]=a;}}RNG r{seed+3000000000000ULL};for(int k:edits){auto [b,t]=cell(k);int a=r.below(A-1);p[b][t]=a+(a>=p[b][t]);}return p;}
int runbin(int n){return n==1?0:n==2?1:n<=4?2:3;}
int distbin(int d){return d<=4?0:d<16?1:d<32?2:3;}
int posbin(int t){return t<32?0:t<64?1:2;}
using Counts=array<array<uint16_t,2>,B>;
struct Tot {uint64_t e=0,h=0,ee=0,hh=0,eh=0,nonzero=0;void add(int x,int y){e+=x;h+=y;ee+=x*x;hh+=y*y;eh+=x*y;nonzero+=x>0;}};
Counts measure(const Text&c,const Text&p,uint64_t hist[4][M][2]){Counts out{};for(auto v:pairs){int end=min(lens[v.i],lens[v.j]);for(int t=v.l;t<end;){if(c[v.i][t]!=c[v.j][t]){++t;continue;}int last=t+1;while(last<end&&c[v.i][last]==c[v.j][last])++last;int rn=last-t;for(int u=t;u<last;++u){int h=p[v.i][u]==p[v.j][u];out[14][0]++;out[14][1]+=h;bool tied=cls[v.i][u]==cls[v.j][u];if(tied){assert(h);out[15][0]++;out[15][1]+=h;continue;}int an=anchor[v.i][u]||anchor[v.j][u];int bins[]={0,1+runbin(rn),5+distbin(u-v.l),9+posbin(u),12+an};for(int z:bins){out[z][0]++;out[z][1]+=h;}int values[]={rn,u-v.l,u,an};for(int k=0;k<4;++k)hist[k][values[k]][h]++;}t=last;}}return out;}

array<uint16_t,16> joint(const Text&c){array<uint16_t,16>o{};for(auto v:pairs){int end=min(lens[v.i],lens[v.j]);for(int t=v.l;t<end;){if(c[v.i][t]!=c[v.j][t]){++t;continue;}int last=t+1;while(last<end&&c[v.i][last]==c[v.j][last])++last;for(int u=t;u<last;++u)if(cls[v.i][u]!=cls[v.j][u])o[4*distbin(u-v.l)+runbin(last-t)]++;t=last;}}return o;}
int main(int argc,char**argv){assert(argc==11);init();string corpfile=argv[1],prefix=argv[2];int law=stoi(argv[3]),lang=stoi(argv[4]),model=stoi(argv[5]),phase=stoi(argv[6]),count=stoi(argv[7]),start=stoi(argv[8]);geometry(argv[9]);bool verbose=stoi(argv[10]);ifstream f(corpfile);vector<int>corp[2];int v,book=0;while(f>>v){if(v<0)book=1;else corp[book].push_back(v);}assert(corp[0].size()>M+1&&corp[1].size()>M+1);ofstream binary(prefix+".bin",ios::binary),jb(prefix+".joint",ios::binary);array<Tot,B>tot{};uint64_t hist[4][M][2]={};
 for(int k=start;k<start+count;++k){uint64_t ss=1308000000000ULL+uint64_t(phase)*10000000000ULL+uint64_t(lang)*1000000000ULL+uint64_t(model)*100000000ULL+k,ks=ss+uint64_t(law+1)*1000000000000ULL;auto p=packet_source(corp[k%2],ss,model);Row deck;Moves u;key(law,ks,deck,u);auto c=encode(p,deck,u);for(auto v:pairs){int n=0;while(n<min(lens[v.i],lens[v.j])&&c[v.i][n]==c[v.j][n])++n;assert(n==v.l);}auto row=measure(c,p,hist);for(int b=0;b<B;++b)tot[b].add(row[b][0],row[b][1]);binary.write(reinterpret_cast<const char*>(row.data()),sizeof(row));auto jj=joint(c);jb.write(reinterpret_cast<const char*>(jj.data()),sizeof(jj));if(k<start+2||verbose)sample(prefix+"_sample"+to_string(k)+".json",ss,ks,law,p,deck,u,c);}
 ofstream o(prefix+"_aggregate.json");o<<"{\"N\":"<<count<<",\"bins\":[";for(int b=0;b<B;++b){if(b)o<<',';auto z=tot[b];o<<'['<<z.e<<','<<z.h<<','<<z.ee<<','<<z.hh<<','<<z.eh<<','<<z.nonzero<<']';}o<<"],\"hist\":[";for(int k=0;k<4;++k){if(k)o<<',';o<<'[';for(int x=0;x<M;++x){if(x)o<<',';o<<'['<<hist[k][x][0]<<','<<hist[k][x][1]<<']';}o<<']';}o<<"]}\n";}
