#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <vector>
using namespace std;
using P=array<uint8_t,13>;
uint64_t witness_nodes=0,search_keys=0,domain_nodes=0,product_nodes=0;const uint64_t SEARCH_CAP=100000000;bool state_capped=false;
uint64_t states(){return witness_nodes+search_keys+domain_nodes+product_nodes;}
int N,M; bool physical=false; mt19937_64 gen; const int A=3;
P I(){P p{};for(int j=0;j<N;j++)p[j]=j;return p;}
P inverse(const P&p){P q{};for(int j=0;j<N;j++)q[p[j]]=j;return q;}
struct Key{array<P,3> u,iv;};
vector<P> products(){set<P> p;for(int i=0;i<N;i++)for(int j=i+1;j<N;j++){product_nodes++;P q=I();swap(q[i],q[j]);if(M==1)p.insert(q);else for(int k=0;k<N;k++)for(int l=k+1;l<N;l++){product_nodes++;P v=q;swap(v[k],v[l]);p.insert(v);}}return vector<P>(p.begin(),p.end());}
array<vector<P>,3> domains(const P&s,const vector<P>&ts){array<vector<P>,3>d;for(int a=0;a<3;a++)for(const auto&t:ts){if(states()>=SEARCH_CAP){state_capped=true;return d;}domain_nodes++;P u{};bool ok=true;for(int j=0;j<N;j++)u[j]=s[t[j]];for(int b=0;b<3;b++)if(u[b]==a)ok=false;if(ok)d[a].push_back(u);}return d;}
P step(const Key&k,const P&d,int a,int b){P z{};for(int j=0;j<N;j++)z[j]=k.iv[a][d[k.u[b][j]]];return z;}
struct Pair{array<int,4>a,b;int target,eqmask;};
int pattern(const Key&k,const Pair&p,bool phy){int bits=0;if(!phy){P d=I();for(int t=0;t<4;t++){bool y=d[p.b[t]]==p.a[t];if(t)bits|=y<<(t-1);d=step(k,d,p.a[t],p.b[t]);}}else{P d=I(),e=I();for(int t=0;t<4;t++){if(t)bits|=(d[p.a[t]]==e[p.b[t]])<<(t-1);P nd{},ne{};for(int j=0;j<N;j++){nd[j]=d[k.u[p.a[t]][j]];ne[j]=e[k.u[p.b[t]][j]];}d=nd;e=ne;}}return bits;}
bool diffrec(const Key&k,const P&d,int t,int target,int eq){if(states()>=SEARCH_CAP){state_capped=true;return false;}witness_nodes++;for(int a=0;a<3;a++)for(int b=0;b<3;b++){if(eq>=0&&((a==b)!=bool((eq>>(t-1))&1)))continue;if((d[b]==a)!=bool((target>>(t-1))&1))continue;if(t==3)return true;if(diffrec(k,step(k,d,a,b),t+1,target,eq))return true;}return false;}
bool physrec(const Key&k,const P&d,const P&e,int t,int target,int eq){if(states()>=SEARCH_CAP){state_capped=true;return false;}witness_nodes++;for(int a=0;a<3;a++)for(int b=0;b<3;b++){if(eq>=0&&((a==b)!=bool((eq>>(t-1))&1)))continue;if((d[a]==e[b])!=bool((target>>(t-1))&1))continue;if(t==3)return true;P nd{},ne{};for(int j=0;j<N;j++){nd[j]=d[k.u[a][j]];ne[j]=e[k.u[b][j]];}if(physrec(k,nd,ne,t+1,target,eq))return true;}return false;}
bool exists(const Key&k,int target,int eq,bool phy){for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(a!=b){if(phy){if(physrec(k,k.u[a],k.u[b],1,target,eq))return true;}else if(diffrec(k,step(k,I(),a,b),1,target,eq))return true;}return false;}
int main(int argc,char**argv){N=stoi(argv[1]);M=stoi(argv[2]);int typ=stoi(argv[3]);uint64_t seed=stoull(argv[4]);double seconds=stod(argv[5]);uint64_t cap=stoull(argv[6]);physical=stoi(argv[7]);string dest=argv[8];gen.seed(seed);auto start=chrono::steady_clock::now();auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};auto ts=products();P s=I();if(typ!=0){do{shuffle(s.begin(),s.begin()+N,gen);}while([&](){auto d=domains(s,ts);return d[0].empty()||d[1].empty()||d[2].empty();}());}auto ds=domains(s,ts);Key truth;for(int a=0;a<3;a++){truth.u[a]=ds[a][gen()%ds[a].size()];truth.iv[a]=inverse(truth.u[a]);}
 vector<Pair>pairs;for(int i=0;i<8;i++){Pair p{};for(int t=0;t<4;t++)p.a[t]=p.b[t]=gen()%3;int edits=1+i%3;p.b[0]=(p.a[0]+1+gen()%2)%3;if(edits>=2)p.b[1]=(p.a[1]+1+gen()%2)%3;if(edits==3)p.b[2]=(p.a[2]+1+gen()%2)%3;for(int t=1;t<4;t++)p.eqmask|=(p.a[t]==p.b[t])<<(t-1);p.target=pattern(truth,p,true);pairs.push_back(p);}
 uint64_t prior=0;auto addprior=[&](const P&q){auto d=domains(q,ts);prior+=(uint64_t)d[0].size()*d[1].size()*d[2].size();};if(typ==2){P q=I();do{addprior(q);}while(next_permutation(q.begin(),q.begin()+N));}else prior=(uint64_t)ds[0].size()*ds[1].size()*ds[2].size();
 uint64_t counts[3][4]{};uint64_t keys=0;bool capped=prior>cap;string status=capped?"UNKNOWN_prior_exceeds_state_cap":"EXACT";
 auto enumerate=[&](const P&q){auto dom=domains(q,ts);Key k;for(const auto&u:dom[0])for(const auto&v:dom[1])for(const auto&w:dom[2]){if(capped||state_capped||states()>=SEARCH_CAP){capped=true;status="UNKNOWN_combined_state_cap";return;}k.u={u,v,w};for(int a=0;a<3;a++)k.iv[a]=inverse(k.u[a]);keys++;search_keys++;if((keys&2047)==0&&elapsed()>seconds){capped=true;status="UNKNOWN_time_cap";return;}for(int mode=0;mode<3;mode++){int8_t cache[72];fill(cache,cache+72,-1);for(int i=0;i<8;i++){const auto&p=pairs[i];bool ok;if(mode==0)ok=pattern(k,p,physical)==p.target;else{int e=mode==1?p.eqmask:-1,ix=(e+1)*8+p.target;if(cache[ix]<0)cache[ix]=exists(k,p.target,e,physical);ok=cache[ix];}if(state_capped){capped=true;status="UNKNOWN_combined_state_cap";return;}if(!ok)break;int col=i==0?0:i==1?1:i==3?2:i==7?3:-1;if(col>=0)counts[mode][col]++;}}}};
 if(!capped){if(typ==2){P q=I();do{enumerate(q);if(capped)break;}while(next_permutation(q.begin(),q.begin()+N));}else enumerate(s);}
 ofstream f(dest);f<<"{\"n\":"<<N<<",\"m\":"<<M<<",\"letters\":3,\"S_type\":"<<typ<<",\"seed\":"<<seed<<",\"physical\":"<<(physical?"true":"false")<<",\"status\":\""<<status<<"\",\"prior\":"<<prior<<",\"enumerated_keys\":"<<keys<<",\"combined_search_states\":"<<states()<<",\"domain_nodes\":"<<domain_nodes<<",\"product_nodes\":"<<product_nodes<<",\"witness_nodes\":"<<witness_nodes<<",\"seconds\":"<<elapsed()<<",\"consistent\":{";for(int mode=0;mode<3;mode++){if(mode)f<<",";f<<"\""<<"KEU"[mode]<<"\":[";for(int j=0;j<4;j++){if(j)f<<",";f<<counts[mode][j];}f<<"]";}f<<"},\"patterns\":[";for(int i=0;i<8;i++){if(i)f<<",";f<<"{\"return_bits\":"<<pairs[i].target<<",\"equality_bits\":"<<pairs[i].eqmask<<"}";}f<<"]}\n";cout<<N<<" "<<M<<" "<<typ<<" "<<status<<" "<<keys<<"/"<<prior<<" "<<elapsed()<<"s\n";
}
